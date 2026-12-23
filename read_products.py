#!/usr/bin/env python3
"""Read all products (or only the changes) from Palatina Tech.

Usage:
    python read_products.py                                  all products
    python read_products.py 2026-12-01T08:00:00+01:00        changes only

Environment variables:
    PALATINA_URL, PALATINA_CLIENT_ID, PALATINA_CLIENT_SECRET
"""
import json
import os
import sys
import time

import requests

BASE = os.environ["PALATINA_URL"].rstrip("/") + "/api/v2"
PER_PAGE = 200
_token = {"value": "", "expires": 0.0}


def get_token():
    """Get a token and renew it one minute before it expires."""
    if time.time() > _token["expires"] - 60:
        response = requests.post(BASE + "/token", timeout=30, json={
            "grant_type": "client_credentials",
            "client_id": os.environ["PALATINA_CLIENT_ID"],
            "client_secret": os.environ["PALATINA_CLIENT_SECRET"],
        })
        check(response)
        data = response.json()
        _token.update(value=data["access_token"], expires=time.time() + data["expires_in"])
    return _token["value"]


def check(response):
    """Stop with code and message if the API returned an error."""
    if response.ok:
        return
    try:
        error = response.json()
        message = f"{error['code']}: {error['detail']}"
    except (ValueError, KeyError):
        response.raise_for_status()
    sys.exit(message)


def get(path, **params):
    """GET request. Wait and retry once if there were too many requests."""
    for attempt in range(2):
        response = requests.get(BASE + path, params=params, timeout=60,
                                headers={"Authorization": "Bearer " + get_token()})
        wait = int(response.headers.get("Retry-After", 0))
        if response.status_code == 429 and attempt == 0 and wait <= 60:
            time.sleep(wait or 60)
            continue
        break
    check(response)
    return response.json()


def read_products(since=""):
    """All products from a given time on, even if data changes meanwhile."""
    found, page = {}, 1
    while True:
        params = {"per_page": PER_PAGE, "page": page}
        if since:
            params["updated_since"] = since
        products = get("/products", **params)["products"]
        for product in products:
            found[product["sku"]] = product
        if len(products) < PER_PAGE:
            return list(found.values()), (products[-1]["updated_at"] if products else since)
        last = products[-1]["updated_at"]
        if last and last != since:
            since, page = last, 1
        else:
            page += 1


if __name__ == "__main__":
    result, latest = read_products(sys.argv[1] if len(sys.argv) > 1 else "")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"{len(result)} products. For the next run: {latest}", file=sys.stderr)
