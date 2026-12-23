# Palatina Tech API documentation, version 2

[Deutsche Version](API.de.md)

This page describes the REST API of [Palatina Tech](https://palatina-tech.com), the PIM and DAM software for manufacturers, importers and wholesalers. A machine-readable version is available in [openapi.yaml](openapi.yaml).

**Contents:** [Basics](#basics) · [Authentication](#authentication) · [Endpoints](#endpoints) · [Reading](#reading) · [Variant groups](#variant-groups) · [Importing](#importing) · [Importing media](#importing-media) · [Status of an import](#status-of-an-import) · [Limits](#limits) · [Errors](#errors)

## Basics

- **Address:** `https://pim.example.com/api/v2`. `pim.example.com` is a placeholder. Your administrator will give you the address of your system.
- **Format:** JSON in UTF-8. Only media files are uploaded as `multipart/form-data`.
- **Encryption:** HTTPS only.
- **Dates and times:** ISO 8601 with time zone, for example `2026-12-01T08:01:00+01:00`.
- **Intended use:** programs running on a server. Calls from a website in the browser are not supported, because the client secret would be visible there.
- **Extensions:** Responses may contain additional fields in the future. Your program should ignore unknown fields.

### Clients and scopes

An administrator creates the API client in Palatina Tech. Each client belongs to exactly one organization and is valid for up to 12 months, after which it can be renewed. The client secret is shown only once.

| Scope | Name in Palatina Tech | Allows |
|---|---|---|
| `products:read` | Artikel lesen | read products |
| `products:write` | Werte liefern | submit values for existing products |
| `products:create` | Neue Artikel liefern | submit new products |
| `media:read` | Medien lesen | retrieve product media |
| `media:write` | Medien liefern | submit images and PDFs, together with `products:write` |

Each client is also limited to the attributes it may read and write. Clients that submit data need at least one allowed IP address.

## Authentication

The API uses OAuth 2.0 with the client credentials grant.

```bash
curl -X POST "https://pim.example.com/api/v2/token" \
  -d "grant_type=client_credentials" \
  -d "client_id=YOUR_CLIENT_ID" \
  -d "client_secret=YOUR_CLIENT_SECRET"
```

```json
{
  "access_token": "pta_...",
  "token_type": "Bearer",
  "expires_in": 900,
  "scope": "products:read media:read"
}
```

You can also send the credentials as JSON or with HTTP Basic. The token is valid for 15 minutes and goes with every request:

```
Authorization: Bearer YOUR_TOKEN
```

If an environment does not pass this header on, `X-Api-Token: YOUR_TOKEN` works as well.

> **Important:** Get a new token in good time before the old one expires. Requests with an expired token count as failed attempts. After several failed attempts the IP address is blocked temporarily, including for authentication. The `Retry-After` header gives the waiting time. So if you receive status 401, do not repeat the same request. Get a new token first.

`POST /token/revoke` revokes the token used for the request immediately.

## Endpoints

| Method and path | Purpose | Scope |
|---|---|---|
| `POST /token` | get a token | |
| `POST /token/revoke` | revoke the token | |
| `GET /info` | client, scopes and limits | |
| `GET /attributes` | attributes available to the client | |
| `GET /products` | read products | `products:read` |
| `GET /media/{id}` | download a file through a signed URL | `media:read` |
| `POST /imports` | submit values and new products | `products:write` |
| `GET /imports` | your last 100 imports | `products:write` or `media:write` |
| `GET /imports/{id}` | status of an import | |
| `POST /imports/{id}/media` | add a file to an import | `media:write` |

## Reading

### Attributes

`GET /attributes` shows which fields the client may read and write. Use the keys (`a2`, `a3` and so on) when reading and importing.

```json
{
  "attributes": [
    {
      "key": "a3",
      "label": "Weight",
      "type": "decimal",
      "unit": "kg",
      "required": false,
      "allowed_values": null,
      "readable": true,
      "writable": true,
      "is_sku": false
    }
  ]
}
```

Every organization defines its own attributes. The keys therefore differ from system to system.

| Type | Returned when reading | Accepted when importing |
|---|---|---|
| `text`, `multiline_text` | text, possibly with HTML formatting | text |
| `integer` | number | `12` |
| `decimal` | number | `1.25` |
| `boolean` | `true` or `false` | `true`, `false` |
| `date` | `"2026-12-31"` | `"2026-12-31"` |
| `datetime` | text | `"2026-12-31 14:30"` |
| `email`, `url` | text | valid address |

Send numbers as JSON numbers, not as text. Text such as `"1,234"` is read the German way, with the comma as the decimal separator.

Empty numbers, dates and booleans are returned as `null`, empty texts as `""`. If a stored value cannot be converted to its type, such as `12,50 €` in a number field, it is returned unchanged as text.

### Products

`GET /products` returns the products of the organization, sorted by time of change. Products in the recycle bin are not included.

| Parameter | Meaning |
|---|---|
| `page` | page number, default 1 |
| `per_page` | products per page, default 100, maximum 200 |
| `updated_since` | only products changed at or after this time |
| `sku` | only this product |

```bash
curl "https://pim.example.com/api/v2/products?per_page=200&updated_since=2026-12-01T08:00:00%2B01:00" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

```json
{
  "page": 1,
  "per_page": 200,
  "total": 1,
  "total_pages": 1,
  "products": [
    {
      "sku": "A-0001",
      "updated_at": "2026-12-01T08:01:00+01:00",
      "values": { "a2": "Sample product", "a3": 1.25, "a4": true, "a5": "2026-12-31" },
      "variant": null,
      "media": [
        {
          "id": 1,
          "filename": "shoe.jpg",
          "mime_type": "image/jpeg",
          "size_bytes": 184213,
          "width": 1600,
          "height": 1200,
          "is_main": true,
          "url": "https://pim.example.com/api/v2/media/1?client=...&expires=...&signature=..."
        }
      ]
    }
  ]
}
```

- `variant` shows the [variant group](#variant-groups) of the product, otherwise `null`.
- `media` is only included if the client has the scope `media:read`.
- The `url` is valid for 10 minutes and needs no separate authentication. Keep it confidential and download the file promptly. Requests with an expired URL count as failed attempts.

### Fetching only changes

Remember the last `updated_at` and use it as `updated_since` in your next run. The product with exactly this timestamp is then returned once more, so match products by `sku`.

If someone changes products while you are reading page by page, the order shifts. This is how to get a complete result anyway:

1. Fetch page 1 with `updated_since`.
2. If the last `updated_at` in the response is later than `updated_since`, use that value and start again with page 1.
3. If it is the same, fetch the next page.
4. You are done as soon as fewer products are returned than `per_page`.

The script [read_products.py](read_products.py) works this way. Deleted products and changes that only affect media or variant groups do not appear reliably in this request. Schedule a regular full fetch for them.

## Variant groups

Products that differ only in characteristics such as size or color form a variant group. Each variant remains a separate product with its own SKU. One product in the group is the **master product**, from which the variants take shared values.

When reading, `variant` shows the membership:

```json
{
  "sku": "NK-41",
  "variant": {
    "group": "Running shoe",
    "group_id": 1,
    "role": "variant",
    "master_sku": "NK-40"
  }
}
```

`role` is either `master` or `variant`. `master_sku` always contains the SKU of the master product, even for the master product itself. Products without a group have `"variant": null`.

When importing, the SKU of the master product is all you need for each variant:

```json
{
  "products": [
    { "sku": "NK-41", "master_sku": "NK-40" },
    { "sku": "NK-44", "create": true, "values": { "a2": "Running shoe" }, "master_sku": "NK-40" }
  ]
}
```

- If the master product already belongs to a group, the product is added to that group. Otherwise a new group is created.
- The master product can be created in the same import.
- Existing values of the variant are kept. Empty shared fields receive the value of the master product.
- If the product already belongs to another group, it is not moved. The entry is then marked as invalid.
- Assignments to a group also go through the import review.

## Importing

Imported data does not change products immediately. It goes into the import review, is checked there and enters the system once it has been approved.

```bash
curl -X POST "https://pim.example.com/api/v2/imports" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: export-2026-12-22-001" \
  -d '{
    "reference": "Export 4711",
    "products": [
      { "sku": "A-0001", "values": { "a2": "New name", "a3": 1.5 } },
      { "sku": "A-9001", "create": true, "values": { "a2": "New product" } }
    ]
  }'
```

| Field | Meaning |
|---|---|
| `reference` | your own reference, optional |
| `products[].sku` | required, only once per import |
| `products[].values` | attribute key and new value. Attributes you do not list remain unchanged. |
| `products[].create` | `true` if the product should be created when it does not exist yet |
| `products[].master_sku` | SKU of the master product, see [Variant groups](#variant-groups), optional |

Use `null` or `""` to propose clearing a value. The SKU itself, linked records and values that come from data links cannot be changed through the API. New products need all required attributes.

Response with status 202. The `Location` header contains the address of the import.

```json
{
  "id": "lf_0123456789abcdef0123",
  "reference": "Export 4711",
  "status": "pending_review",
  "created_at": "2026-12-22T18:37:21+01:00",
  "expires_at": "2027-01-21T18:37:21+01:00",
  "counts": {
    "products": 2,
    "new": 1,
    "changes": 2,
    "unchanged": 0,
    "invalid": 0,
    "media": 0,
    "applied": 0,
    "conflicts": 0,
    "failed": 0
  }
}
```

### What is rejected

- **The whole import (status 422):** unknown attributes or attributes the client may not write, missing or duplicate SKUs, or not a single usable product. Nothing is saved. The reasons are listed in `errors`.
- **Individual entries:** If a value violates its data type or a validation rule, the import is accepted and only this entry is counted as `invalid`. The [status of the import](#status-of-an-import) shows the details.

### Safe retries

Send your own `Idempotency-Key` with each import (8 to 80 characters: letters, digits, `_`, `-`, `:`, `.`). If the connection is lost, repeat the request with the same key. You then receive the existing import with status 200 and `"already_accepted": true`. The new content is not compared with the original, so a changed import needs a new key.

## Importing media

Images and PDFs always belong to an import. If you only want to add an image to an existing product, first create an import without values:

```json
{ "products": [ { "sku": "A-0001" } ] }
```

Then upload the file:

```bash
curl -X POST "https://pim.example.com/api/v2/imports/lf_0123456789abcdef0123/media" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "sku=A-0001" \
  -F "is_main=true" \
  -F "file=@shoe.jpg"
```

| Field | Meaning |
|---|---|
| `file` | JPG, PNG, WebP, TIFF or PDF. Images up to 100 megapixels. |
| `sku` | existing product or new product in the same import |
| `is_main` | `true` proposes the file as the main image, optional |

The response has status 201. If the same file has already been uploaded for this product in this import, you receive status 200 with `"already_exists": true`.

- An import only accepts files while its status is `pending_review`, and for no longer than 24 hours after it was created.
- Metadata such as the location where a photo was taken is removed from JPG, PNG and WebP files. If the rotation of a photo is stored only in its metadata, please rotate the image beforehand.
- PDFs with active content, such as JavaScript or embedded files, are rejected.

## Status of an import

`GET /imports/{id}` returns the figures from the response above plus `products` with one entry per value.

```json
{
  "id": "lf_0123456789abcdef0123",
  "status": "partially_completed",
  "products": [
    {
      "sku": "A-0001",
      "entries": [
        {
          "kind": "value",
          "attribute": "a3",
          "check": "change",
          "message": null,
          "status": "conflict",
          "result": "The value has been changed in the system since the import was received."
        }
      ]
    }
  ]
}
```

| `status` of the import | Meaning |
|---|---|
| `pending_review` | under review |
| `pending_approval` | reviewed, waiting for approval |
| `processing` | being applied |
| `completed` | finished applying |
| `partially_completed` | applied, but with conflicts or errors |
| `rejected` | rejected |
| `expired` | not reviewed in time, see `expires_at` |

| Field in the entry | Possible values |
|---|---|
| `kind` | `value`, `new_product`, `media`, `variant` (variant group), `product` (product not usable) |
| `check` | `change`, `new`, `warning`, `error` |
| `status` | `pending`, `applied`, `rejected`, `conflict`, `failed`, `skipped` |

A **conflict** occurs when someone has changed the value in the system after the import was received. The value is then not overwritten.

Even with `completed`, individual entries may have been rejected. The `status` of each entry is what counts. Checking every few minutes is enough, because the review is done by people.

## Limits

`GET /info` shows the limits of your client under `limits`. The usual values are:

| Limit | Default |
|---|---|
| requests per minute | 120 |
| imports per hour | 60 |
| products per import | 500 |
| file size | 20 MB |

The following limits are fixed: 400 values per product, 8 MB per JSON request, 65,535 bytes per value, 30 files per product and 2,000 files per import.

With status 429, the `Retry-After` header gives the waiting time in seconds.

## Errors

Errors follow [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457) and have the content type `application/problem+json`. Use `code` in your program, not the text.

```json
{
  "type": "about:blank",
  "title": "Unprocessable Entity",
  "status": 422,
  "detail": "The import was rejected. See \"errors\" for details.",
  "code": "PT-EXT-202",
  "errors": [
    {
      "detail": "Attribute \"a99\" is unknown.",
      "pointer": "#/products/0/values/a99"
    }
  ]
}
```

Depending on the error, `field`, `reason` or `errors` are added. `pointer` shows the position in your request, counted from 0. If you contact us, please quote `reference` if the response contains it.

Errors from `POST /token` have the content type `application/json` and also contain `error` and `error_description` as defined in OAuth 2.0 ([RFC 6749](https://www.rfc-editor.org/rfc/rfc6749#section-5.2)). Common OAuth libraries understand them.

| Code | Status | Meaning |
|---|---|---|
| `PT-EXT-101` | 401 | authentication failed |
| `PT-EXT-102` | 403 | available over HTTPS only |
| `PT-EXT-103` | 401 | token missing, invalid or expired |
| `PT-EXT-104` | 429 | too many failed attempts, IP address blocked temporarily |
| `PT-EXT-105` | 403 | IP address not allowed |
| `PT-EXT-106` | 403 | client blocked or expired |
| `PT-EXT-107` | 403 | scope missing |
| `PT-EXT-108` | 429 | too many requests or imports |
| `PT-EXT-109` | 403 | media URL invalid or expired |
| `PT-EXT-201` | 400 | request incomplete or invalid |
| `PT-EXT-202` | 422 | import or assignment rejected |
| `PT-EXT-203` | 413 | request or file too large |
| `PT-EXT-204` | 422 | file rejected, see `reason` |
| `PT-EXT-205` | 409 | import does not accept any more files |
| `PT-EXT-206` | 429 | too many unreviewed imports, please review them first |
| `PT-EXT-301` | 500 | data could not be read |
| `PT-EXT-311` | 500 | data could not be saved |
| `PT-EXT-404` | 404 | not found |
| `PT-EXT-405` | 405 | HTTP method not allowed, see the `Allow` header |
| `PT-EXT-503` | 503 | API currently unavailable |
| `PT-EXT-504` | 503 | API not set up yet |

## Help

If you have questions about the API, write to info@palatina-tech.com. Never include your client secret or a token.
