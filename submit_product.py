#!/usr/bin/env python3
"""Submit a new value and optionally an image to Palatina Tech.

Usage:
    python submit_product.py SKU ATTRIBUTE VALUE [IMAGE]
    python submit_product.py A-0001 a2 "New name" shoe.jpg

The data goes into the import review and enters the system after approval.
GET /attributes shows which attributes the client may write.

Environment variables:
    PALATINA_URL, PALATINA_CLIENT_ID, PALATINA_CLIENT_SECRET
"""
import os
import sys
import uuid

import requests

BASE = os.environ["PALATINA_URL"].rstrip("/") + "/api/v2"


def check(response):
    """Return the data or stop with code and message on an error."""
    if response.ok:
        return response.json()
    try:
        error = response.json()
        message = f"{error['code']}: {error['detail']}"
    except (ValueError, KeyError):
        response.raise_for_status()
    details = [error["reason"]] if "reason" in error else []
    details += [e["detail"] for e in error.get("errors", [])]
    sys.exit("\n  ".join([message, *details]))


def send(url, attempts=3, **options):
    """Retry with the same Idempotency-Key if the connection is lost."""
    for attempt in range(1, attempts + 1):
        try:
            return check(requests.post(url, timeout=60, **options))
        except (requests.ConnectionError, requests.Timeout):
            if attempt == attempts:
                raise


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    sku, attribute, value = sys.argv[1:4]

    token = check(requests.post(BASE + "/token", timeout=30, json={
        "grant_type": "client_credentials",
        "client_id": os.environ["PALATINA_CLIENT_ID"],
        "client_secret": os.environ["PALATINA_CLIENT_SECRET"],
    }))["access_token"]
    headers = {"Authorization": "Bearer " + token}

    created = send(
        BASE + "/imports",
        headers={**headers, "Idempotency-Key": str(uuid.uuid4())},
        json={"reference": "Example", "products": [
            {"sku": sku, "values": {attribute: value}},
        ]},
    )
    print("Import:", created["id"], "Status:", created["status"])

    if len(sys.argv) == 5:
        with open(sys.argv[4], "rb") as image:
            media = check(requests.post(
                f"{BASE}/imports/{created['id']}/media",
                headers=headers, timeout=120,
                data={"sku": sku, "is_main": "true"},
                files={"file": (os.path.basename(sys.argv[4]), image)},
            ))
        print("Media file:", media["id"])

    status = check(requests.get(f"{BASE}/imports/{created['id']}",
                                headers=headers, timeout=30))
    for product in status["products"]:
        for entry in product["entries"]:
            print(product["sku"], entry["kind"], entry["attribute"] or "",
                  entry["check"], entry["message"] or "")
