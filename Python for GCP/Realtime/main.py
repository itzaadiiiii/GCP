# Real-Time DevOps Example: Alert Triage & Bucket Quarantine

# A common real-time enterprise pattern is event-driven remediation: a monitoring or audit alert lands on Pub/Sub, a Python consumer on Cloud Run (or Cloud Run functions) validates #the payload, checks the affected Cloud Storage bucket, logs an audit record, and optionally notifies Slack/PagerDut

import base64
import json
import os
from fastapi import FastAPI, Request
from google.cloud import logging as cloud_logging
from google.cloud import storage

PROJECT_ID = os.environ["GOOGLE_CLOUD_PROJECT"]
DRY_RUN = os.environ.get("DRY_RUN", "true").lower() == "true"

app = FastAPI()
storage_client = storage.Client(project=PROJECT_ID)
log_client = cloud_logging.Client(project=PROJECT_ID)
logger = log_client.logger("devops-bucket-guard")


@app.post("/pubsub/alert")
async def handle_alert(request: Request):
    envelope = await request.json()
    message = envelope.get("message", {})
    raw_data = message.get("data", "")
    payload = json.loads(base64.b64decode(raw_data).decode("utf-8"))

    bucket_name = payload.get("bucket")
    if not bucket_name:
        return {"status": "ignored", "reason": "missing bucket"}

    bucket = storage_client.bucket(bucket_name)
    iam_policy = bucket.get_iam_policy(requested_policy_version=3)

    public_bindings = [
        b for b in iam_policy.bindings
        if "allUsers" in b.get("members", set()) or "allAuthenticatedUsers" in b.get("members", set())
    ]

    if not public_bindings:
        return {"status": "ok", "bucket": bucket_name, "public": False}

    logger.log_struct(
        {
            "event": "public_bucket_detected",
            "bucket": bucket_name,
            "dry_run": DRY_RUN,
            "bindings_count": len(public_bindings),
        },
        severity="WARNING",
    )

    if not DRY_RUN:
        # Enforce uniform bucket-level access and strip public principals in real rollouts
        bucket.iam_configuration.uniform_bucket_level_access_enabled = True
        bucket.patch()
        iam_policy.bindings = [
            b for b in iam_policy.bindings
            if "allUsers" not in b.get("members", set())
            and "allAuthenticatedUsers" not in b.get("members", set())
        ]
        bucket.set_iam_policy(iam_policy)

    return {"status": "remediated" if not DRY_RUN else "flagged", "bucket": bucket_name}

# Q. What does above code does?
# It runs a FastAPI webhook that receives a **Pub/Sub** alert, checks a **Cloud Storage** bucket's IAM policy for `allUsers` or `allAuthenticatedUsers`, logs a warning to **Cloud Logging**, and removes public bindings only when `DRY_RUN=false`.
