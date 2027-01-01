# Palatina Tech: PIM and DAM software with a REST API

[Deutsche Version](README.de.md)

**Palatina Tech is PIM and DAM software from Germany for manufacturers, importers and wholesalers.** Product data, images and documents are kept in one place, reviewed and approved there, and passed on to online shops, catalogs and other systems.

This repository contains the **API documentation** and working examples. The software itself is a commercial product and its source code is not part of this repository.

| | |
|---|---|
| Website (German) | https://palatina-tech.com |
| Prices (German) | https://palatina-tech.com/preise/ |
| Frequently asked questions | [FAQ.md](FAQ.md) |
| Integration guides | [GUIDES.md](GUIDES.md) |
| Full API reference | [API.md](API.md) |
| OpenAPI description | [openapi.yaml](openapi.yaml) |
| Example: read products | [read_products.py](read_products.py) |
| Example: submit data and images | [submit_product.py](submit_product.py) |

## What the software does

- **PIM (Product Information Management):** custom attributes, rules and required fields, bulk editing, import and export
- **DAM (Digital Asset Management):** manage images and documents, link them to products, keep track of usage rights
- **Variants:** maintain products in variant groups, for example by size and color
- **Classification:** ETIM mapping and BMEcat export
- **Digital Product Passport:** create product passports from existing product data
- **AI texts and translations:** generate product texts by your own rules and translate them
- **Catalogs:** built-in catalog editor and export for Adobe InDesign
- **Traceability:** change log, user permissions and approval of API imports

## Screenshots

**All product data in one overview**

![Palatina Tech product overview with images, SKUs, brands and descriptions](https://github.com/user-attachments/assets/9750db5a-6565-413b-b404-fa2f869668aa)

**AI writes product copy from existing data**

![AI-generated product description in Palatina Tech, based on product attributes](https://github.com/user-attachments/assets/6037124d-15cd-40a0-97ed-f2d9bebabcb3)

**Media library (DAM)**

![Palatina Tech media library with product images](https://github.com/user-attachments/assets/649bc17e-cb36-4c57-807e-8056c4fc279e)

**Catalogs from product data**

![Catalog pages created from product data in Palatina Tech](https://github.com/user-attachments/assets/328a5db4-1518-4527-b24d-4ad81327a346)

## Integrations

- **Online shops:** Shopify, Shopware, WooCommerce
- **Accounting and ERP:** Lexware
- **Single sign-on:** Microsoft and Google
- **Your own software:** REST API, see below

## The API at a glance

ERP systems, agencies, suppliers and your own scripts can read products and media from Palatina Tech and submit new values, products and images.

- REST with JSON, authentication with OAuth 2.0 client credentials
- Each client is limited to specific scopes and attributes
- **No unreviewed overwriting:** submitted data goes into an import review first and only enters the system once it has been approved
- Fetch only what changed since a given time
- Read and submit **variant groups**, for example one shoe model in all its sizes
- Safe retries with `Idempotency-Key`
- Errors according to RFC 9457, described in OpenAPI 3.1

```bash
# 1. Get a token
curl -X POST "https://pim.example.com/api/v2/token" \
  -d "grant_type=client_credentials" \
  -d "client_id=YOUR_CLIENT_ID" \
  -d "client_secret=YOUR_CLIENT_SECRET"

# 2. Read products
curl "https://pim.example.com/api/v2/products?per_page=50" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response (shortened):

```json
{
  "page": 1,
  "per_page": 50,
  "total": 250,
  "total_pages": 5,
  "products": [
    {
      "sku": "A-0001",
      "updated_at": "2026-12-01T08:01:00+01:00",
      "values": { "a2": "Sample product", "a3": 1.25, "a4": true, "a5": "2026-12-31" },
      "variant": null
    }
  ]
}
```

Paths, field names and messages are in English. All endpoints, fields and error codes are listed in the [API reference](API.md).

## Running the examples

You need Python 3.9 or later and the package `requests`.

```bash
pip install requests

export PALATINA_URL="https://pim.example.com"
export PALATINA_CLIENT_ID="ptc_..."
export PALATINA_CLIENT_SECRET="pts_..."

python read_products.py
python submit_product.py A-0001 a2 "New name"
```

Never put credentials in source code or in a repository.

## FAQ

**Who is Palatina Tech for?**
Manufacturers, importers and wholesalers who maintain many products, variants, images and languages, and whose product data is currently spread across spreadsheets or several systems.

**How much does it cost?**
€399 per month plus VAT. This is one fixed price per company, for all employees and any number of products, with all features included. There are no paid add-on modules and no setup fee. 20 GB of storage and a monthly AI allowance are included, both can be extended. The first month is a free trial without obligation. See the [price page](https://palatina-tech.com/preise/) for current details.

**Is it open source?**
No. Only this documentation and the examples are open.

**Is the API included in the price?**
Yes. The API is part of the software.

**How do I get API access?**
Customers have their administrator create a client in Palatina Tech. If you do not use the software yet, you can request a trial month.

More answers are in the [FAQ](FAQ.md).

## Provider

Palatina Tech UG (haftungsbeschränkt), Industriestraße 8a, 66981 Münchweiler an der Rodalb, Germany. Holder of the "Software Made in Germany" seal of the German association BITMi.

- Email: info@palatina-tech.com
- Phone: +49 6395 9109190
- Profiles: [OMR Reviews](https://omr.com/de/reviews/product/palatina-tech), [G2](https://www.g2.com/products/palatina-tech/reviews), [LinkedIn](https://www.linkedin.com/company/palatina-tech/)

## Use

You may freely use, change and reuse the example scripts. They are provided without warranty. Shopify, Shopware, WooCommerce, Lexware, Microsoft, Google, Adobe InDesign, ETIM and BMEcat are trademarks or names of their respective owners.
