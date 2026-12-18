# LinkedIn post — PARKED 2026-11-21 (Vinodh: "Keep it aside not for now")

Public link to the 3D architecture page:
https://muse.ai/s/agentic-ops-assistant-3d-animated-xoxx6gxnxmrhxbta/wx5a_0yFghesnqrDjBcTtUv8xuKfzNIRTb_EzaeHGEA

---

Built an **Agentic Operations Assistant on Amazon Bedrock** 🤖

One assistant connected to the tools operations teams live in every day:
→ AWS (S3 logs, CloudWatch) via boto3
→ ServiceNow (incidents, CMDB)
→ AutoSys (job status)

Architecture highlights:
• Streamlit UI with a **human approval gate** — write actions never run without a person approving
• Bedrock Claude as the reasoning engine (Converse API tool use)
• Runbooks via Bedrock Knowledge Base
• Secrets in AWS Secrets Manager, least-privilege IAM, full audit trail
• Read-only by design in Phase 1

I built an interactive 3D view of the architecture — drag it around and watch a request flow from source to target 👇
[link above]

#AWS #AmazonBedrock #GenAI #AgenticAI #AIOps #Python #ServiceNow
