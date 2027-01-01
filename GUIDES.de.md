# Praxisbeispiele zur API

[English version](GUIDES.md) · [Übersicht](README.de.md) · [API-Dokumentation](API.de.md) · [Häufige Fragen](FAQ.de.md)

Vier häufige Wege, andere Programme mit Palatina Tech zu verbinden. Alle Pfade beginnen mit `https://pim.example.com/api/v2`. Dabei steht `pim.example.com` für die Adresse Ihres Systems. Attributschlüssel wie `a2` unterscheiden sich je System, `GET /attributes` zeigt Ihre eigenen.

| Ziel | Richtung | Berechtigungen |
|---|---|---|
| [Anderes System mit Artikeldaten versorgen](#1-anderes-system-mit-artikeldaten-versorgen) | Palatina Tech → Ihr System | `products:read`, auf Wunsch `media:read` |
| [Neue Artikel aus der Warenwirtschaft übernehmen](#2-neue-artikel-aus-der-warenwirtschaft-übernehmen) | Warenwirtschaft → Palatina Tech | `products:write`, `products:create` |
| [Varianten anlegen](#3-varianten-anlegen) | Ihr System → Palatina Tech | `products:write`, `products:create` |
| [Artikelbilder liefern](#4-artikelbilder-liefern) | Ihr System → Palatina Tech | `products:write`, `media:write` |

## 1. Anderes System mit Artikeldaten versorgen

Zum Beispiel ein Händlerportal, einen Konfigurator oder ein Shopsystem ohne fertige Anbindung.

1. Holen Sie mit `POST /token` ein Token.
2. Lesen Sie beim ersten Lauf alle Artikel seitenweise mit `GET /products?per_page=200`.
3. Merken Sie sich das letzte `updated_at`.
4. Rufen Sie bei späteren Läufen mit `updated_since` nur die Änderungen ab.
5. Planen Sie zusätzlich regelmäßig einen vollständigen Abruf ein, denn gelöschte Artikel erscheinen nicht in den Änderungen.

[read_products.py](read_products.py) erledigt die Schritte 1 bis 4, samt Seitenwechsel und Erneuern des Tokens:

```bash
python read_products.py > products.json
python read_products.py 2026-12-01T08:00:00+01:00 > changes.json
```

## 2. Neue Artikel aus der Warenwirtschaft übernehmen

Die Warenwirtschaft legt den Artikel an, in Palatina Tech kommen Texte, Bilder und Übersetzungen dazu. Senden Sie neue Artikel mit `"create": true` an `POST /imports`:

```json
{
  "reference": "ERP-Export 2026-12-22",
  "products": [
    { "sku": "A-9001", "create": true, "values": { "a2": "Gartenstuhl", "a3": 4.2 } }
  ]
}
```

- Neue Artikel brauchen alle Pflichtattribute.
- Senden Sie immer einen `Idempotency-Key`. Bricht die Verbindung ab, können Sie die Anfrage wiederholen, ohne dass ein zweiter Import entsteht.
- Die Artikel erscheinen in der Import-Prüfung. Nach der Freigabe stehen sie im System.
- `GET /imports/{id}` zeigt, was übernommen wurde. Eine Abfrage alle paar Minuten genügt.

## 3. Varianten anlegen

Ein Produkt in mehreren Größen oder Farben ist eine Variantengruppe. Geben Sie bei jeder Variante die Artikelnummer der Hauptvariante an. Die Hauptvariante darf im selben Import stehen:

```json
{
  "reference": "Neuer Stuhl, drei Farben",
  "products": [
    { "sku": "GS-10", "create": true, "values": { "a2": "Gartenstuhl" } },
    { "sku": "GS-10-GN", "create": true, "values": { "a2": "Gartenstuhl" }, "master_sku": "GS-10" },
    { "sku": "GS-10-BK", "create": true, "values": { "a2": "Gartenstuhl" }, "master_sku": "GS-10" }
  ]
}
```

Leere gemeinsame Felder erhalten den Wert der Hauptvariante. Gemeinsame Angaben müssen Sie also, außer bei Pflichtattributen, nur einmal liefern.

## 4. Artikelbilder liefern

Bilder und PDFs gehören immer zu einem Import. Für ein Bild zu einem vorhandenen Artikel legen Sie einen Import ohne Werte an und laden danach die Datei hoch:

```bash
curl -X POST "https://pim.example.com/api/v2/imports" \
  -H "Authorization: Bearer IHR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{ "products": [ { "sku": "A-0001" } ] }'

curl -X POST "https://pim.example.com/api/v2/imports/IMPORT_ID/media" \
  -H "Authorization: Bearer IHR_TOKEN" \
  -F "sku=A-0001" -F "is_main=true" -F "file=@stuhl.jpg"
```

Möglich sind JPG, PNG, WebP, TIFF und PDF, standardmäßig bis 20 MB je Datei. Laden Sie die Dateien innerhalb von 24 Stunden nach dem Anlegen hoch und bevor der Import geprüft wurde.

## Vor dem Start

- Speichern Sie das Client-Secret außerhalb des Quellcodes, zum Beispiel in einer Umgebungsvariable.
- Erneuern Sie das Token, bevor es nach 15 Minuten abläuft.
- Warten Sie bei Status 429 die Zeit aus `Retry-After` ab.
- Werten Sie bei Fehlern `code` aus, nicht den Text.
- Ignorieren Sie Felder, die Ihr Programm nicht kennt. So stören spätere Erweiterungen nicht.

Fragen? Schreiben Sie an info@palatina-tech.com, aber nie mit Client-Secret oder Token.
