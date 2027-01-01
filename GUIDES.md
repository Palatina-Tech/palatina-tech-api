# Integration guides

[Deutsche Version](GUIDES.de.md) · [Overview](README.md) · [API reference](API.md) · [FAQ](FAQ.md)

Four common ways to connect other software to Palatina Tech. All paths start with `https://pim.example.com/api/v2`, where `pim.example.com` stands for the address of your system. Attribute keys such as `a2` differ from system to system, `GET /attributes` shows yours.

| Goal | Direction | Scopes |
|---|---|---|
| [Supply another system with product data](#1-supply-another-system-with-product-data) | Palatina Tech → your system | `products:read`, optionally `media:read` |
| [Take over new products from an ERP system](#2-take-over-new-products-from-an-erp-system) | ERP → Palatina Tech | `products:write`, `products:create` |
| [Create variants](#3-create-variants) | your system → Palatina Tech | `products:write`, `products:create` |
| [Submit product images](#4-submit-product-images) | your system → Palatina Tech | `products:write`, `media:write` |

## 1. Supply another system with product data

For example a dealer portal, a configurator or a shop system without a ready-made integration.

1. Get a token with `POST /token`.
2. On the first run, read all products with `GET /products?per_page=200` page by page.
3. Remember the last `updated_at`.
4. On later runs, only fetch the changes with `updated_since`.
5. Schedule a regular full fetch as well, because deleted products do not appear in the changes.

[read_products.py](read_products.py) does steps 1 to 4, including pages and token renewal:

```bash
python read_products.py > products.json
python read_products.py 2026-12-01T08:00:00+01:00 > changes.json
```

## 2. Take over new products from an ERP system

The ERP system creates the product, Palatina Tech adds texts, images and translations. Send new products to `POST /imports` with `"create": true`:

```json
{
  "reference": "ERP export 2026-12-22",
  "products": [
    { "sku": "A-9001", "create": true, "values": { "a2": "Garden chair", "a3": 4.2 } }
  ]
}
```

- New products need all required attributes.
- Always send an `Idempotency-Key`. If the connection is lost, you can repeat the request without creating a second import.
- The products appear in the import review. They are in the system once they have been approved.
- `GET /imports/{id}` shows what has been applied. Checking every few minutes is enough.

## 3. Create variants

One product with several sizes or colors is a variant group. For each variant, state the SKU of the master product. The master product can be part of the same import:

```json
{
  "reference": "New chair, three colors",
  "products": [
    { "sku": "GS-10", "create": true, "values": { "a2": "Garden chair" } },
    { "sku": "GS-10-GN", "create": true, "values": { "a2": "Garden chair" }, "master_sku": "GS-10" },
    { "sku": "GS-10-BK", "create": true, "values": { "a2": "Garden chair" }, "master_sku": "GS-10" }
  ]
}
```

Empty shared fields receive the value of the master product, so apart from required attributes, shared information only has to be supplied once.

## 4. Submit product images

Images and PDFs always belong to an import. To add an image to an existing product, create an import without values and then upload the file:

```bash
curl -X POST "https://pim.example.com/api/v2/imports" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{ "products": [ { "sku": "A-0001" } ] }'

curl -X POST "https://pim.example.com/api/v2/imports/IMPORT_ID/media" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "sku=A-0001" -F "is_main=true" -F "file=@chair.jpg"
```

JPG, PNG, WebP, TIFF and PDF are accepted, by default up to 20 MB per file. Upload the files within 24 hours of creating the import and before it has been reviewed.

## Before you go live

- Store the client secret outside your source code, for example in an environment variable.
- Renew the token before it expires after 15 minutes.
- On status 429, wait for the time given in `Retry-After`.
- Evaluate `code` in error messages, not the text.
- Ignore fields your program does not know, so that later extensions do not cause problems.

Questions? Write to info@palatina-tech.com, but never include your client secret or a token.
