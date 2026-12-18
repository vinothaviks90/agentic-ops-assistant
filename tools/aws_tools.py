"""Read-only AWS tools exposed to the agent (phase 1).
Every function returns a small, structured string - never dump raw log
files into the model context."""
import gzip
import time

import aws_clients
import config

MAX_LOG_CHARS = 12_000  # keep tool results small for the model


def list_log_files(prefix: str = "", max_results: int = 20) -> str:
    """List the most recent log files in the S3 log bucket."""
    s3 = aws_clients.s3()
    full_prefix = config.LOG_PREFIX + prefix.lstrip("/")
    paginator = s3.get_paginator("list_objects_v2")
    objs = [
        obj
        for page in paginator.paginate(Bucket=config.LOG_BUCKET, Prefix=full_prefix)
        for obj in page.get("Contents", [])
    ]
    objs.sort(key=lambda o: o["LastModified"], reverse=True)
    if not objs:
        return f"No files found under s3://{config.LOG_BUCKET}/{full_prefix}"
    lines = [
        f"{o['Key']}  ({o['Size']} bytes, modified {o['LastModified']:%Y-%m-%d %H:%M UTC})"
        for o in objs[:max_results]
    ]
    return "\n".join(lines)


def read_log_file(key: str, tail_lines: int = 200) -> str:
    """Read the tail of one log file from S3 (handles .gz)."""
    s3 = aws_clients.s3()
    raw = s3.get_object(Bucket=config.LOG_BUCKET, Key=key)["Body"].read()
    if key.endswith(".gz"):
        raw = gzip.decompress(raw)
    text = raw.decode("utf-8", "replace")
    tail = "\n".join(text.splitlines()[-tail_lines:])
    return tail[-MAX_LOG_CHARS:]


def search_cloudwatch_logs(
    log_group: str, filter_pattern: str = "", hours: int = 1, limit: int = 50
) -> str:
    """Search a CloudWatch log group for events in the last N hours."""
    logs = aws_clients.cloudwatch_logs()
    end = int(time.time() * 1000)
    start = end - hours * 3600 * 1000
    resp = logs.filter_log_events(
        logGroupName=log_group,
        startTime=start,
        endTime=end,
        filterPattern=filter_pattern,
        limit=limit,
    )
    events = resp.get("events", [])
    if not events:
        return f"No events in {log_group} in the last {hours}h matching '{filter_pattern}'."
    return "\n".join(e["message"].strip() for e in events)[-MAX_LOG_CHARS:]
