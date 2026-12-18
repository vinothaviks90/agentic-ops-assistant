"""AutoSys tools (phase 2 stub - read-only via AEWS REST API).
Exact AEWS paths vary by AutoSys version (11.3.6 / 12.x) - confirm against
your installation's AEWS swagger page and adjust _status_path if needed."""
import requests

import config


def _cfg():
    c = config.integration_creds()
    if not c.get("AUTOSYS_BASE_URL") or not c.get("AUTOSYS_USER"):
        return None
    return c


def get_job_status(job_name: str) -> str:
    """Get an AutoSys job's current status and last run details."""
    c = _cfg()
    if not c:
        return "AutoSys is not configured yet (AUTOSYS_* credentials missing)."
    base = c["AUTOSYS_BASE_URL"].rstrip("/")
    r = requests.get(
        f"{base}/job/{job_name}",
        auth=(c["AUTOSYS_USER"], c["AUTOSYS_PASSWORD"]),
        headers={"Accept": "application/json"},
        timeout=30,
        verify=True,
    )
    r.raise_for_status()
    job = r.json()
    keys = ("jobName", "status", "lastStart", "lastEnd", "runMachine", "exitCode")
    return "\n".join(f"{k}: {job.get(k)}" for k in keys if k in job) or str(job)[:2000]
