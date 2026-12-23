# API-Dokumentation Palatina Tech, Version 2

[English version](API.md)

Diese Seite beschreibt die REST-API von [Palatina Tech](https://palatina-tech.com), der PIM- und DAM-Software für Hersteller, Importeure und Großhändler. Pfade, Felder und Meldungen der API sind englisch, die Erklärungen hier deutsch. Eine maschinenlesbare Fassung steht in [openapi.yaml](openapi.yaml).

**Inhalt:** [Grundlagen](#grundlagen) · [Anmeldung](#anmeldung) · [Endpunkte](#endpunkte) · [Lesen](#lesen) · [Variantengruppen](#variantengruppen) · [Importieren](#importieren) · [Medien importieren](#medien-importieren) · [Stand eines Imports](#stand-eines-imports) · [Grenzen](#grenzen) · [Fehler](#fehler)

## Grundlagen

- **Adresse:** `https://pim.example.com/api/v2`. `pim.example.com` ist ein Platzhalter. Die Adresse Ihres Systems nennt Ihnen Ihr Administrator.
- **Format:** JSON in UTF-8. Nur Mediendateien werden als `multipart/form-data` hochgeladen.
- **Verschlüsselung:** nur HTTPS.
- **Zeitangaben:** ISO 8601 mit Zeitzone, zum Beispiel `2026-12-01T08:01:00+01:00`.
- **Einsatz:** für Programme auf einem Server. Ein Aufruf aus dem Browser einer Website ist nicht vorgesehen, denn dort wäre das Client-Secret sichtbar.
- **Erweiterungen:** Antworten können künftig weitere Felder enthalten. Ihr Programm sollte unbekannte Felder ignorieren.

### Zugang und Bereiche

Den Zugang legt der Administrator in Palatina Tech an. Er gehört zu genau einer Organisation und gilt höchstens 12 Monate, danach lässt er sich verlängern. Das Client-Secret wird nur einmal angezeigt.

| Bereich (Scope) | Name in Palatina Tech | Erlaubt |
|---|---|---|
| `products:read` | Artikel lesen | Artikel lesen |
| `products:write` | Werte liefern | Werte für vorhandene Artikel liefern |
| `products:create` | Neue Artikel liefern | neue Artikel liefern |
| `media:read` | Medien lesen | Medien der Artikel abrufen |
| `media:write` | Medien liefern | Bilder und PDF liefern, zusammen mit `products:write` |

Zusätzlich ist je Zugang festgelegt, welche Attribute er lesen und schreiben darf. Zugänge, die Daten liefern, brauchen mindestens eine erlaubte IP-Adresse.

## Anmeldung

Die API nutzt OAuth 2.0 mit dem Verfahren „Client Credentials“.

```bash
curl -X POST "https://pim.example.com/api/v2/token" \
  -d "grant_type=client_credentials" \
  -d "client_id=IHRE_CLIENT_ID" \
  -d "client_secret=IHR_CLIENT_SECRET"
```

```json
{
  "access_token": "pta_...",
  "token_type": "Bearer",
  "expires_in": 900,
  "scope": "products:read media:read"
}
```

Die Zugangsdaten können auch als JSON oder per HTTP Basic gesendet werden. Das Token gilt 15 Minuten und geht bei jeder Anfrage mit:

```
Authorization: Bearer IHR_TOKEN
```

Falls eine Umgebung diese Kopfzeile nicht durchlässt, geht auch `X-Api-Token: IHR_TOKEN`.

> **Wichtig:** Holen Sie rechtzeitig vor Ablauf ein neues Token. Anfragen mit abgelaufenem Token zählen als Fehlversuch. Nach mehreren Fehlversuchen ist die IP-Adresse vorübergehend gesperrt, auch für die Anmeldung. Die Wartezeit nennt die Kopfzeile `Retry-After`. Bei Status 401 also nicht dieselbe Anfrage wiederholen, sondern zuerst ein neues Token holen.

`POST /token/revoke` macht das verwendete Token sofort ungültig.

## Endpunkte

| Methode und Pfad | Zweck | Bereich |
|---|---|---|
| `POST /token` | Token holen | |
| `POST /token/revoke` | Token ungültig machen | |
| `GET /info` | Zugang, Bereiche und Grenzen | |
| `GET /attributes` | freigegebene Attribute | |
| `GET /products` | Artikel lesen | `products:read` |
| `GET /media/{id}` | Datei über signierte URL abrufen | `media:read` |
| `POST /imports` | Werte und neue Artikel liefern | `products:write` |
| `GET /imports` | die letzten 100 eigenen Importe | `products:write` oder `media:write` |
| `GET /imports/{id}` | Stand eines Imports | |
| `POST /imports/{id}/media` | Datei zu einem Import hochladen | `media:write` |

## Lesen

### Attribute

`GET /attributes` zeigt, welche Felder der Zugang lesen und schreiben darf. Die Schlüssel (`a2`, `a3` und so weiter) verwenden Sie beim Lesen und Importieren.

```json
{
  "attributes": [
    {
      "key": "a3",
      "label": "Gewicht",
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

Attribute legt jede Organisation selbst fest. Die Schlüssel unterscheiden sich deshalb von System zu System.

| Typ | Bedeutung | Ausgabe beim Lesen | Annahme beim Importieren |
|---|---|---|---|
| `text`, `multiline_text` | Text, mehrzeiliger Text | Text, auch mit HTML-Formatierung | Text |
| `integer` | Ganzzahl | Zahl | `12` |
| `decimal` | Dezimalzahl | Zahl | `1.25` |
| `boolean` | Ja/Nein | `true` oder `false` | `true`, `false` |
| `date` | Datum | `"2026-12-31"` | `"2026-12-31"` |
| `datetime` | Datum und Uhrzeit | Text | `"2026-12-31 14:30"` |
| `email`, `url` | E-Mail, Webadresse | Text | gültige Adresse |

Senden Sie Zahlen als JSON-Zahl, nicht als Text. Text wie `"1,234"` wird deutsch gelesen, also mit dem Komma als Dezimalzeichen.

Leere Zahlen, Datumswerte und Ja/Nein-Werte kommen als `null`, leere Texte als `""`. Lässt sich ein gespeicherter Wert nicht in den Typ umwandeln, etwa `12,50 €` in einem Zahlenfeld, kommt er unverändert als Text.

### Artikel

`GET /products` liefert die Artikel der Organisation, sortiert nach Änderungszeit. Artikel im Papierkorb sind nicht enthalten.

| Parameter | Bedeutung |
|---|---|
| `page` | Seitennummer, Vorgabe 1 |
| `per_page` | Artikel je Seite, Vorgabe 100, höchstens 200 |
| `updated_since` | nur Artikel, die ab diesem Zeitpunkt geändert wurden |
| `sku` | nur der Artikel mit dieser Artikelnummer |

```bash
curl "https://pim.example.com/api/v2/products?per_page=200&updated_since=2026-12-01T08:00:00%2B01:00" \
  -H "Authorization: Bearer IHR_TOKEN"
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
      "values": { "a2": "Beispielartikel", "a3": 1.25, "a4": true, "a5": "2026-12-31" },
      "variant": null,
      "media": [
        {
          "id": 1,
          "filename": "schuh.jpg",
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

- `sku` ist die Artikelnummer.
- `variant` zeigt die [Variantengruppe](#variantengruppen) des Artikels, sonst `null`.
- `media` ist nur enthalten, wenn der Zugang den Bereich `media:read` hat.
- Die `url` gilt 10 Minuten und braucht keine eigene Anmeldung. Behandeln Sie sie vertraulich und laden Sie die Datei zeitnah. Abrufe mit abgelaufener URL zählen als Fehlversuch.

### Nur Änderungen abrufen

Merken Sie sich das letzte `updated_at` und verwenden Sie es beim nächsten Abruf als `updated_since`. Der Artikel mit genau diesem Zeitpunkt kommt dann noch einmal. Gleichen Sie deshalb über die `sku` ab.

Ändert jemand Artikel, während Sie Seite für Seite lesen, verschiebt sich die Reihenfolge. So bleibt der Abruf trotzdem vollständig:

1. Seite 1 mit `updated_since` abrufen.
2. Ist das letzte `updated_at` der Antwort neuer als `updated_since`, diesen Wert übernehmen und wieder mit Seite 1 beginnen.
3. Ist es gleich, die nächste Seite abrufen.
4. Fertig, sobald weniger Artikel kommen als `per_page`.

Das Skript [read_products.py](read_products.py) arbeitet so. Gelöschte Artikel sowie reine Änderungen an Medien oder Variantengruppen erscheinen in diesem Abruf nicht zuverlässig. Planen Sie dafür regelmäßig einen vollständigen Abruf ein.

## Variantengruppen

Artikel, die sich nur in Merkmalen wie Größe oder Farbe unterscheiden, bilden eine Variantengruppe. Jede Variante bleibt ein eigener Artikel mit eigener Artikelnummer. Ein Artikel der Gruppe ist die **Vorlage** (`master`), von ihr übernehmen die Varianten gemeinsame Werte.

Beim Lesen steht die Zugehörigkeit unter `variant`:

```json
{
  "sku": "NK-41",
  "variant": {
    "group": "Laufschuh",
    "group_id": 1,
    "role": "variant",
    "master_sku": "NK-40"
  }
}
```

`role` ist `master` (Vorlage) oder `variant` (Variante). `master_sku` enthält immer die Artikelnummer der Vorlage, auch bei der Vorlage selbst. Artikel ohne Gruppe haben `"variant": null`.

Beim Importieren genügt je Variante die Artikelnummer der Vorlage:

```json
{
  "products": [
    { "sku": "NK-41", "master_sku": "NK-40" },
    { "sku": "NK-44", "create": true, "values": { "a2": "Laufschuh" }, "master_sku": "NK-40" }
  ]
}
```

- Gehört die Vorlage schon zu einer Gruppe, kommt der Artikel in diese Gruppe. Sonst entsteht eine neue.
- Die Vorlage kann im selben Import neu angelegt werden.
- Vorhandene Werte der Variante bleiben erhalten. Leere gemeinsame Felder bekommen den Wert der Vorlage.
- Gehört der Artikel schon zu einer anderen Gruppe, wird er nicht verschoben. Der Eintrag ist dann fehlerhaft.
- Auch die Zuordnung geht durch die Import-Prüfung.

## Importieren

Importierte Daten ändern die Artikel nicht sofort. Sie gehen in die Import-Prüfung, werden dort geprüft und stehen nach der Freigabe im System.

```bash
curl -X POST "https://pim.example.com/api/v2/imports" \
  -H "Authorization: Bearer IHR_TOKEN" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: export-2026-12-22-001" \
  -d '{
    "reference": "Export 4711",
    "products": [
      { "sku": "A-0001", "values": { "a2": "Neuer Name", "a3": 1.5 } },
      { "sku": "A-9001", "create": true, "values": { "a2": "Neuer Artikel" } }
    ]
  }'
```

| Feld | Bedeutung |
|---|---|
| `reference` | freie Bezeichnung für Ihre Zuordnung, optional |
| `products[].sku` | Artikelnummer, Pflicht, je Import nur einmal |
| `products[].values` | Attributschlüssel und neuer Wert. Nicht genannte Attribute bleiben unverändert. |
| `products[].create` | `true`, wenn der Artikel neu angelegt werden soll, falls es ihn noch nicht gibt |
| `products[].master_sku` | Artikelnummer der Vorlage, siehe [Variantengruppen](#variantengruppen), optional |

Mit `null` oder `""` schlagen Sie vor, einen Wert zu leeren. Die Artikelnummer selbst, verknüpfte Datensätze und Werte aus Datenverknüpfungen lassen sich über die API nicht ändern. Neue Artikel brauchen alle Pflichtfelder.

Antwort mit Status 202. Die Kopfzeile `Location` enthält die Adresse des Imports.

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

### Was abgewiesen wird

- **Der ganze Import (Status 422):** unbekannte oder nicht freigegebene Attribute, fehlende oder doppelte Artikelnummern, oder kein einziger verwertbarer Artikel. Es wird nichts gespeichert. Die Gründe stehen in `errors`.
- **Einzelne Einträge:** Verstößt ein Wert gegen Datentyp oder Prüfregel, wird der Import angenommen und nur dieser Eintrag als `invalid` gezählt. Die Einzelheiten zeigt der [Stand des Imports](#stand-eines-imports).

### Sicher wiederholen

Senden Sie einen eigenen `Idempotency-Key` je Import mit (8 bis 80 Zeichen: Buchstaben, Ziffern, `_`, `-`, `:`, `.`). Bricht die Verbindung ab, wiederholen Sie die Anfrage mit demselben Schlüssel. Sie bekommen dann mit Status 200 den vorhandenen Import und `"already_accepted": true`. Der neue Inhalt wird dabei nicht verglichen. Für einen geänderten Import brauchen Sie also einen neuen Schlüssel.

## Medien importieren

Bilder und PDF gehören immer zu einem Import. Soll ein vorhandener Artikel nur ein Bild bekommen, legen Sie zuerst einen Import ohne Werte an:

```json
{ "products": [ { "sku": "A-0001" } ] }
```

Danach laden Sie die Datei hoch:

```bash
curl -X POST "https://pim.example.com/api/v2/imports/lf_0123456789abcdef0123/media" \
  -H "Authorization: Bearer IHR_TOKEN" \
  -F "sku=A-0001" \
  -F "is_main=true" \
  -F "file=@schuh.jpg"
```

| Feld | Bedeutung |
|---|---|
| `file` | JPG, PNG, WebP, TIFF oder PDF. Bilder bis 100 Megapixel. |
| `sku` | vorhandener Artikel oder neuer Artikel desselben Imports |
| `is_main` | `true` schlägt die Datei als Hauptbild vor, optional |

Die Antwort hat Status 201. Wurde dieselbe Datei für den Artikel in diesem Import schon hochgeladen, kommt Status 200 mit `"already_exists": true`.

- Dateien nimmt ein Import nur an, solange er den Status `pending_review` hat, und höchstens 24 Stunden nach dem Eingang.
- Aus JPG, PNG und WebP werden Metadaten wie der Aufnahmeort entfernt. Steht die Drehung eines Fotos nur in den Metadaten, drehen Sie es bitte vorher.
- PDF mit aktiven Inhalten, etwa JavaScript oder eingebetteten Dateien, werden abgewiesen.

## Stand eines Imports

`GET /imports/{id}` liefert die Zahlen aus der Antwort oben und dazu `products` mit einem Eintrag je Wert.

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

| `status` des Imports | Bedeutung |
|---|---|
| `pending_review` | in Prüfung |
| `pending_approval` | geprüft, wartet auf Freigabe |
| `processing` | wird übernommen |
| `completed` | Übernahme abgeschlossen |
| `partially_completed` | übernommen, aber mit Konflikten oder Fehlern |
| `rejected` | abgelehnt |
| `expired` | nicht rechtzeitig geprüft, siehe `expires_at` |

| Feld im Eintrag | Mögliche Werte |
|---|---|
| `kind` | `value` (Wert), `new_product` (neuer Artikel), `media` (Datei), `variant` (Variantengruppe), `product` (Artikel nicht verwertbar) |
| `check` | `change` (Änderung), `new` (neu), `warning` (Warnung), `error` (Fehler) |
| `status` | `pending` (offen), `applied` (übernommen), `rejected` (abgelehnt), `conflict` (Konflikt), `failed` (fehlgeschlagen), `skipped` (übersprungen) |

Ein **Konflikt** entsteht, wenn jemand den Wert nach Eingang des Imports im System geändert hat. Er wird dann nicht überschrieben.

Auch bei `completed` können einzelne Einträge abgelehnt worden sein. Maßgeblich ist der `status` je Eintrag. Eine Abfrage alle paar Minuten genügt, denn die Prüfung erledigen Menschen.

## Grenzen

Die Grenzen Ihres Zugangs zeigt `GET /info` unter `limits`. Üblich sind:

| Grenze | Vorgabe |
|---|---|
| Anfragen je Minute | 120 |
| Importe je Stunde | 60 |
| Artikel je Import | 500 |
| Dateigröße | 20 MB |

Fest eingestellt sind 400 Werte je Artikel, 8 MB je JSON-Anfrage, 65.535 Byte je Wert, 30 Dateien je Artikel und 2.000 Dateien je Import.

Bei Status 429 nennt die Kopfzeile `Retry-After` die Wartezeit in Sekunden.

## Fehler

Fehler folgen [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457) und haben den Inhaltstyp `application/problem+json`. Werten Sie im Programm den `code` aus, nicht den Text.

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

Je nach Fehler kommen `field` (Feld), `reason` (Grund) oder `errors` (Liste) dazu. `pointer` zeigt die Stelle in Ihrer Anfrage, gezählt ab 0. Bei Rückfragen hilft uns die `reference`, falls die Antwort eine enthält.

Fehler von `POST /token` haben den Inhaltstyp `application/json` und enthalten zusätzlich `error` und `error_description` nach OAuth 2.0 ([RFC 6749](https://www.rfc-editor.org/rfc/rfc6749#section-5.2)). Gängige OAuth-Bibliotheken verstehen das.

| Code | Status | Bedeutung |
|---|---|---|
| `PT-EXT-101` | 401 | Anmeldung fehlgeschlagen |
| `PT-EXT-102` | 403 | nur über HTTPS erreichbar |
| `PT-EXT-103` | 401 | Token fehlt, ist ungültig oder abgelaufen |
| `PT-EXT-104` | 429 | zu viele Fehlversuche, IP-Adresse vorübergehend gesperrt |
| `PT-EXT-105` | 403 | IP-Adresse nicht erlaubt |
| `PT-EXT-106` | 403 | Zugang gesperrt oder abgelaufen |
| `PT-EXT-107` | 403 | Bereich (Scope) fehlt |
| `PT-EXT-108` | 429 | zu viele Anfragen oder Importe |
| `PT-EXT-109` | 403 | Medien-URL ungültig oder abgelaufen |
| `PT-EXT-201` | 400 | Anfrage unvollständig oder ungültig |
| `PT-EXT-202` | 422 | Import oder Zuordnung abgewiesen |
| `PT-EXT-203` | 413 | Anfrage oder Datei zu groß |
| `PT-EXT-204` | 422 | Datei abgewiesen, Grund in `reason` |
| `PT-EXT-205` | 409 | Import nimmt keine weiteren Dateien an |
| `PT-EXT-206` | 429 | zu viele ungeprüfte Importe, bitte zuerst prüfen |
| `PT-EXT-301` | 500 | Daten konnten nicht gelesen werden |
| `PT-EXT-311` | 500 | Daten konnten nicht gespeichert werden |
| `PT-EXT-404` | 404 | nicht gefunden |
| `PT-EXT-405` | 405 | HTTP-Methode nicht erlaubt, siehe Kopfzeile `Allow` |
| `PT-EXT-503` | 503 | API zurzeit nicht verfügbar |
| `PT-EXT-504` | 503 | API noch nicht eingerichtet |

## Hilfe

Fragen zur API beantworten wir unter info@palatina-tech.com. Senden Sie nie Client-Secret oder Token mit.
