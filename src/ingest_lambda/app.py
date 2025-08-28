import os
import json
from datetime import datetime, timezone
import boto3

from common.db import fetch_all
from common.marker import Marker  # Narker class

def handler(event, context):
    # smoke test: prove we can reach DB
    rows = fetch_all("SELECT current_database() AS db, current_user AS usr")
    return {"ok": True, "db_check": rows}

# NEXT STEP:
    # Ingest Lambda

    # Flesh out handler to loop TABLES, push results to S3 (use your upload_s3.py), and return counts.

    # Add basic try/except + print() logs. 