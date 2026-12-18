"""ServiceNow tools (phase 2 stub - read-only Table API).
Fill SNOW_* in Secrets Manager / env and these work as-is."""
import requests

import config


def _cfg():
    c = config.integration_creds()
    if not c.get("SNOW_INSTANCE") or not c.get("SNOW_USER"):
        return None
    return c


def search_incidents(query: str, limit: int = 10) -> str:
    """Search ServiceNow incidents by short description / number."""
    c = _cfg()
    if not c:
        return "ServiceNow is not configured yet (SNOW_* credentials missing)."
    url = f"{c['SNOW_INSTANCE'].rstrip('/')}/api/now/table/incident"
    params = {
        "sysparm_query": f"short_descriptionLIKE{query}^ORDERBYDESCsys_created_on",
        "sysparm_limit": limit,
        "sysparm_fields": "number,short_description,state,priority,assigned_to,sys_created_on",
    }
    r = requests.get(
        url,
        params=params,
        auth=(c["SNOW_USER"], c["SNOW_PASSWORD"]),
        headers={"Accept": "application/json"},
        timeout=30,
    )
    r.raise_for_status()
    rows = r.json().get("result", [])
    if not rows:
        return f"No incidents matching '{query}'."
    return "\n".join(
        f"{i['number']} | P{i['priority']} | state={i['state']} | {i['short_description']}"
        for i in rows
    )
