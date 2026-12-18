"""Central configuration. Values come from environment variables;
sensitive integration credentials can optionally come from AWS Secrets Manager."""
import json
import os

import boto3
from botocore.exceptions import ClientError

AWS_PROFILE = os.getenv("AWS_PROFILE", "default")
AWS_REGION = os.getenv("AWS_REGION", "ca-central-1")
BEDROCK_REGION = os.getenv("BEDROCK_REGION", "us-east-1")
BEDROCK_MODEL_ID = os.getenv(
    "BEDROCK_MODEL_ID", "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
)
APP_SECRET_NAME = os.getenv("APP_SECRET_NAME", "")
LOG_BUCKET = os.getenv("LOG_BUCKET", "")
LOG_PREFIX = os.getenv("LOG_PREFIX", "logs/")


def session() -> boto3.session.Session:
    return boto3.session.Session(profile_name=AWS_PROFILE, region_name=AWS_REGION)


def _load_secret() -> dict:
    """Fetch the app secret JSON from Secrets Manager ({} if not configured)."""
    if not APP_SECRET_NAME:
        return {}
    sm = session().client("secretsmanager", region_name=AWS_REGION)
    try:
        resp = sm.get_secret_value(SecretId=APP_SECRET_NAME)
    except ClientError as e:
        raise RuntimeError(
            f"Could not read secret '{APP_SECRET_NAME}': {e.response['Error']['Code']}"
        ) from e
    return json.loads(resp["SecretString"])


_SECRET = None


def integration_creds() -> dict:
    """ServiceNow / AutoSys credentials: Secrets Manager first, env fallback."""
    global _SECRET
    if _SECRET is None:
        _SECRET = _load_secret()
    env = {
        "SNOW_INSTANCE": os.getenv("SNOW_INSTANCE", ""),
        "SNOW_USER": os.getenv("SNOW_USER", ""),
        "SNOW_PASSWORD": os.getenv("SNOW_PASSWORD", ""),
        "AUTOSYS_BASE_URL": os.getenv("AUTOSYS_BASE_URL", ""),
        "AUTOSYS_USER": os.getenv("AUTOSYS_USER", ""),
        "AUTOSYS_PASSWORD": os.getenv("AUTOSYS_PASSWORD", ""),
    }
    return {**env, **{k: v for k, v in _SECRET.items() if v}}
