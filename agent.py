"""Agent orchestration: Bedrock Converse API tool-use loop.

Phase 1 is READ-ONLY - only read tools are registered. Write actions
(restart job, create incident) get added in phase 2 behind a human
approval step in the Streamlit UI; never register a write tool here
without that gate."""
import json
import time

import aws_clients
import config
from tools import autosys_tools, aws_tools, servicenow_tools

SYSTEM_PROMPT = """You are an operations assistant for the platform team.
Use the tools to check logs, job status and incidents before answering.
Summarise findings concisely: what you checked, what you found, and the
likely next step. You are read-only: if a user asks you to change
something (restart a job, close a ticket), explain what you WOULD do
and that it needs human approval - do not claim you did it."""

# --- Tool registry: name -> (function, bedrock tool spec) -------------------

TOOL_FUNCS = {
    "list_log_files": aws_tools.list_log_files,
    "read_log_file": aws_tools.read_log_file,
    "search_cloudwatch_logs": aws_tools.search_cloudwatch_logs,
    "search_incidents": servicenow_tools.search_incidents,
    "get_job_status": autosys_tools.get_job_status,
}


def _spec(name, description, properties, required):
    return {
        "toolSpec": {
            "name": name,
            "description": description,
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                }
            },
        }
    }


TOOL_SPECS = [
    _spec(
        "list_log_files",
        "List the most recent log files in the S3 log bucket, optionally under a sub-prefix.",
        {"prefix": {"type": "string"}, "max_results": {"type": "integer"}},
        [],
    ),
    _spec(
        "read_log_file",
        "Read the tail of one log file from S3 by its full key (handles .gz files).",
        {"key": {"type": "string"}, "tail_lines": {"type": "integer"}},
        ["key"],
    ),
    _spec(
        "search_cloudwatch_logs",
        "Search a CloudWatch log group for events in the last N hours, with an optional filter pattern.",
        {
            "log_group": {"type": "string"},
            "filter_pattern": {"type": "string"},
            "hours": {"type": "integer"},
        },
        ["log_group"],
    ),
    _spec(
        "search_incidents",
        "Search ServiceNow incidents by keyword or number.",
        {"query": {"type": "string"}, "limit": {"type": "integer"}},
        ["query"],
    ),
    _spec(
        "get_job_status",
        "Get an AutoSys job's current status and last run details.",
        {"job_name": {"type": "string"}},
        ["job_name"],
    ),
]


def _audit(entry: dict) -> None:
    """Append-only audit of every tool call (swap for S3/DynamoDB in prod)."""
    entry["ts"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open("audit.log", "a") as f:
        f.write(json.dumps(entry) + "\n")


def run_agent(messages: list[dict]) -> str:
    """Run the tool-use loop until the model answers with plain text.
    `messages` is the running Bedrock-format conversation history."""
    bedrock = aws_clients.bedrock()
    while True:
        resp = bedrock.converse(
            modelId=config.BEDROCK_MODEL_ID,
            system=[{"text": SYSTEM_PROMPT}],
            messages=messages,
            toolConfig={"tools": TOOL_SPECS},
            inferenceConfig={"maxTokens": 2000, "temperature": 0.2},
        )
        msg = resp["output"]["message"]
        messages.append(msg)

        tool_uses = [b["toolUse"] for b in msg["content"] if "toolUse" in b]
        if not tool_uses:
            return "".join(b.get("text", "") for b in msg["content"])

        results = []
        for tu in tool_uses:
            name, args = tu["name"], tu.get("input", {})
            try:
                output = str(TOOL_FUNCS[name](**args))
                status = "success"
            except Exception as e:  # tool errors go back to the model, not the user
                output, status = f"Error: {e}", "error"
            _audit({"tool": name, "args": args, "status": status})
            results.append(
                {
                    "toolResult": {
                        "toolUseId": tu["toolUseId"],
                        "content": [{"text": output}],
                        "status": status,
                    }
                }
            )
        messages.append({"role": "user", "content": results})
