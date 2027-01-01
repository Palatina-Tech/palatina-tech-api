# Frequently asked questions about Palatina Tech

[Deutsche Version](FAQ.de.md) · [Overview](README.md) · [API reference](API.md) · [Integration guides](GUIDES.md)

As of December 2026. Prices exclude VAT. The current details are always on the [price page](https://palatina-tech.com/preise/) (in German).

## Product

### What is Palatina Tech?

Palatina Tech is PIM and DAM software from Germany. Companies use it to maintain product data, variants, images and documents in one place, have them reviewed and approved, and pass them on to online shops, catalogs and other systems. It runs in the cloud and is used in the browser.

### Who is it for?

Manufacturers, importers and wholesalers with many products, variants, images or languages, especially when the data is currently spread across spreadsheets, folders and mailboxes.

### What is the difference between PIM and DAM?

A PIM (Product Information Management) manages product data such as SKUs, dimensions, descriptions and translations. A DAM (Digital Asset Management) manages the media, such as images, videos and PDFs. Palatina Tech includes both, so each file is stored once and can be linked to any number of products.

### Which online shops can be connected?

Shopify, Shopware and WooCommerce. Other systems can be connected through the [REST API](API.md).

### Does it support ETIM and BMEcat?

Yes. You map your own attributes to ETIM features once. Before a BMEcat export, the system shows for each product what is missing or does not fit.

### Can it create digital product passports?

Yes. Digital product passports are created from the existing product data, with a freely designed layout, a public page and a QR code.

### Can it create printed catalogs?

Yes, in two ways: with the built-in catalog editor, which produces PDF and online catalogs, or with an export of values and images for Adobe InDesign.

## Artificial intelligence

### What does the AI do?

It writes product texts from your existing product data, following your rules for text type, style and length. It also translates texts, suggests which products belong together as variants, and answers questions about using the software.

### Which AI services are used?

Claude by Anthropic for product texts and the assistant, and DeepL for translations.

### Are AI texts published without a check?

You decide. Product texts can be created as drafts first. Translations only count as finished once someone has reviewed and approved them.

## Price and contract

### How much does Palatina Tech cost?

€399 per month. This is one fixed price per company, for all employees and any number of products, with every feature included. There are no paid add-on modules and no setup fee.

### What can cost extra?

| Item | Included | Beyond that |
|---|---|---|
| Storage | 20 GB | €0.50 per GB and month up to 200 GB in total, then €0.10 per GB |
| AI translations | 100,000 characters per month | €20 per additional 100,000 characters, valid for six months |
| AI texts and assistant | 15 million tokens per month | €10 per additional 5 million tokens |
| Support | Monday to Friday, 9 am to 5 pm (German time) | emergency support outside these hours from €99 per month |
| Cleaning up old data | usually free of charge | a price agreed in advance |

### Is there a free trial?

Yes. The first month is free and without obligation, using your own data.

### How long is the contract?

There is no minimum term. You can cancel from one month to the next and receive a complete export of your data, including all media files.

### Do we pay twice when switching from another system?

No. Palatina Tech stays free until your current contract ends, for up to 12 months.

## Setup and operation

### How long does the setup take?

You fill in a template with your attributes and rules. After that, your system is ready within 24 hours.

### How do existing data get into the system?

From Excel or CSV files, from BMEcat catalogs, or through the API.

### Where is the data stored?

On servers in Germany, with daily backups.

## API

### Is the API included in the price?

Yes.

### Can another program overwrite our product data through the API?

Not without a review. Submitted data goes into an import review first and only enters the system once it has been approved. If someone has changed a value in the meantime, it is reported as a conflict and not overwritten.

### Is Palatina Tech open source?

No. Only this documentation and the example scripts are open.

## Contact

Palatina Tech UG (haftungsbeschränkt), info@palatina-tech.com, +49 6395 9109190, https://palatina-tech.com
