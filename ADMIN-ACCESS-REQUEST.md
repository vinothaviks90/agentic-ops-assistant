# Access requests — Agentic Operations Assistant

Copy-paste ready. Everything below is **read-only for phase 1**; write access
is a separate, later request once the approval workflow is in place.
Ask for a **dev/non-prod environment first** in every system.

---

## 1. AWS — to the Cloud / AWS admin team

- [ ] **IAM identity for the app**: IAM user with programmatic access for local
      development; an IAM role (ECS task role) for the deployed version.
- [ ] **Amazon Bedrock**: enable model access in **us-east-1** for the chosen
      Claude model; permissions on the app identity:
      `bedrock:InvokeModel`, `bedrock:InvokeModelWithResponseStream`
      (Converse API), optionally `bedrock:ListFoundationModels`.
- [ ] **S3 (logs)**: `s3:ListBucket` on the log bucket and `s3:GetObject`
      scoped to the log prefix only (e.g. `arn:aws:s3:::<bucket>/logs/*`).
- [ ] **CloudWatch Logs**: `logs:DescribeLogGroups`, `logs:FilterLogEvents`,
      `logs:GetLogEvents` on the required log groups.
- [ ] **Secrets Manager**: permission to create the app secret and
      `secretsmanager:GetSecretValue` scoped to that secret's ARN only.
- [ ] **Audit storage** (phase 1 local file is fine for dev): permission to
      write audit logs to a dedicated S3 prefix or DynamoDB table.
- [ ] Later (phase 3): **Bedrock Knowledge Base** over the runbook S3 bucket,
      and a **Bedrock Guardrail**.

**Not needed / do not request:** admin access, console access, write access
to any AWS service in phase 1.

## 2. ServiceNow — to the ServiceNow admin team

- [ ] **Dedicated integration (service) account** for the assistant — not a
      personal account — on the **dev instance first**.
- [ ] **Roles on the account**: `rest_service` (or web-service access) plus
      read access via table ACLs to: `incident`, `problem`, `change_request`,
      and `cmdb_ci` (CMDB lookups). The `itil` role covers most reads if they
      prefer role-based over ACL-based grants.
- [ ] **Authentication**: OAuth 2.0 client registration preferred
      (client ID/secret); basic auth only as a dev fallback.
- [ ] Instance URL + confirmation the **REST Table API** is enabled for the
      account (some instances restrict API access by IP — provide the app
      host's egress IP if allow-listing is required).
- [ ] Later (phase 2): a **separate request** for create/update on `incident`
      only, gated by the app's human-approval step.

## 3. AutoSys — to the Scheduling / AutoSys admin team

- [ ] **AEWS (AutoSys Web Service) REST API endpoint URL** for the dev
      scheduler, plus the AutoSys version (AEWS paths differ between
      11.3.6 and 12.x).
- [ ] **CA EEM user account** for the application with a **read-only policy**:
      `as-job` READ access scoped to the required job name patterns / boxes
      only (no wildcard across all jobs unless they approve it).
- [ ] Auth details: EEM vs SSO/LDAP, token/session behaviour, and whether TLS
      requires a client certificate (and if so, the certificate process).
- [ ] Confirmation of which jobs/boxes are **in scope** for the pilot.
- [ ] Later (phase 2): a **separate request** for `sendevent` permissions
      (run / hold / release) on the agreed job set only.

## 4. Network / Security — to the Network & InfoSec teams

- [ ] **Outbound HTTPS from the app host** to AWS endpoints
      (`bedrock-runtime`, `s3`, `logs`, `secretsmanager`) — or VPC endpoints
      if the app is deployed inside the VPC.
- [ ] **Connectivity to ServiceNow** (normally public HTTPS — confirm no
      proxy exception is needed).
- [ ] **Connectivity to the on-prem AutoSys AEWS server** from the app host
      (firewall rule / VPN / Direct Connect path, correct port).
      ⚠️ This usually has the longest lead time — raise it first.
- [ ] Security review slot: secrets handling (Secrets Manager), audit-log
      retention, and confirmation the assistant is **read-only in phase 1**
      (this line usually speeds up approval).

---

### Suggested order to raise the tickets

1. Network path to AutoSys (longest lead time)
2. AWS IAM + Bedrock model access (unblocks the working v1)
3. ServiceNow dev service account
4. AutoSys EEM read-only account
