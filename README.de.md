# Palatina Tech: PIM- und DAM-Software mit REST-API

[English version](README.md)

**Palatina Tech ist eine PIM- und DAM-Software aus Deutschland für Hersteller, Importeure und Großhändler.** Produktdaten, Bilder und Dokumente liegen an einem Ort, werden dort geprüft und freigegeben und gehen von da an Onlineshops, Kataloge und andere Programme.

Dieses Repository enthält die **Dokumentation der API** und lauffähige Beispiele. Die Software selbst ist ein kommerzielles Produkt, ihr Quellcode ist nicht Teil dieses Repositorys.

| | |
|---|---|
| Website | https://palatina-tech.com |
| Preise | https://palatina-tech.com/preise/ |
| Häufige Fragen | [FAQ.de.md](FAQ.de.md) |
| Praxisbeispiele zur API | [GUIDES.de.md](GUIDES.de.md) |
| API-Dokumentation | [API.de.md](API.de.md) |
| OpenAPI-Beschreibung (Englisch) | [openapi.yaml](openapi.yaml) |
| Beispiel: Artikel lesen | [read_products.py](read_products.py) |
| Beispiel: Daten und Bilder liefern | [submit_product.py](submit_product.py) |

## Was die Software kann

- **PIM (Product Information Management):** frei definierbare Attribute, Regeln und Pflichtfelder, Massenbearbeitung, Import und Export
- **DAM (Digital Asset Management):** Bilder und Dokumente verwalten, Artikeln zuordnen und Nutzungsrechte im Blick behalten
- **Varianten:** Artikel in Variantengruppen pflegen, zum Beispiel nach Größe und Farbe
- **Klassifizierung:** ETIM-Zuordnung und BMEcat-Export
- **Digitaler Produktpass:** Produktpässe aus den vorhandenen Produktdaten erstellen
- **KI-Texte und Übersetzungen:** Produkttexte nach eigenen Regeln erzeugen und übersetzen
- **Kataloge:** eingebauter Katalog-Editor und Export für Adobe InDesign
- **Nachvollziehbarkeit:** Änderungsprotokoll, Rechte je Benutzer und Freigabe von API-Importen

## Einblicke

**Alle Produktdaten in einer Übersicht**

![Artikelübersicht in Palatina Tech mit Bildern, Artikelnummern, Marken und Beschreibungen](https://github.com/user-attachments/assets/36814201-7bac-4bad-859d-394304ac0d9f)

**Die KI schreibt Produkttexte aus vorhandenen Daten**

![KI-Produktbeschreibung in Palatina Tech aus den Attributen eines Artikels](https://github.com/user-attachments/assets/c432f72a-795c-45b9-a6c7-60aa218a9323)

**Mediathek (DAM)**

![Mediathek in Palatina Tech mit Produktbildern](https://github.com/user-attachments/assets/c3a42ca0-5caf-4b62-827d-dafa884d16cb)

**Kataloge aus Artikeldaten**

![Katalogseiten aus Artikeldaten in Palatina Tech](https://github.com/user-attachments/assets/daf67180-feca-4ea1-bb08-bd75495daf74)

## Anbindungen

- **Onlineshops:** Shopify, Shopware, WooCommerce
- **Warenwirtschaft und Buchhaltung:** Lexware
- **Anmeldung mit Firmenkonto:** Microsoft und Google
- **Eigene Programme:** REST-API, siehe unten

Mehr dazu: https://palatina-tech.com/anbindungen/

## Die API in Kürze

Über die API lesen ERP-Systeme, Agenturen, Lieferanten und eigene Skripte Artikel und Medien aus Palatina Tech und liefern neue Werte, Artikel und Bilder an.

- REST mit JSON, Anmeldung per OAuth 2.0 Client Credentials
- Zugriff je Zugang auf einzelne Bereiche und Attribute begrenzt
- **Kein ungeprüftes Überschreiben:** Gelieferte Daten landen zuerst in einer Import-Prüfung. Erst nach der Freigabe stehen sie im System.
- Abruf nur der Änderungen seit einem Zeitpunkt
- **Variantengruppen** lesen und liefern, zum Beispiel ein Schuhmodell mit allen Größen
- Wiederholbare Importe dank `Idempotency-Key`
- Fehler nach RFC 9457, Beschreibung in OpenAPI 3.1

```bash
# 1. Token holen
curl -X POST "https://pim.example.com/api/v2/token" \
  -d "grant_type=client_credentials" \
  -d "client_id=IHRE_CLIENT_ID" \
  -d "client_secret=IHR_CLIENT_SECRET"

# 2. Artikel lesen
curl "https://pim.example.com/api/v2/products?per_page=50" \
  -H "Authorization: Bearer IHR_TOKEN"
```

Antwort (gekürzt):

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
      "values": { "a2": "Beispielartikel", "a3": 1.25, "a4": true, "a5": "2026-12-31" },
      "variant": null
    }
  ]
}
```

Pfade, Felder und Meldungen sind englisch, wie international üblich. Alle Endpunkte, Felder und Fehlercodes stehen in [API.de.md](API.de.md).

## Beispiele ausführen

Voraussetzung sind Python 3.9 oder neuer und das Paket `requests`.

```bash
pip install requests

export PALATINA_URL="https://pim.example.com"
export PALATINA_CLIENT_ID="ptc_..."
export PALATINA_CLIENT_SECRET="pts_..."

python read_products.py
python submit_product.py A-0001 a2 "Neuer Name"
```

Zugangsdaten gehören nie in den Quellcode oder in ein Repository.

## Häufige Fragen

**Für wen eignet sich Palatina Tech?**
Für Hersteller, Importeure und Großhändler, die viele Artikel, Varianten, Bilder und Sprachen pflegen und ihre Produktdaten bisher in Excel oder mehreren Systemen verteilt haben.

**Was kostet Palatina Tech?**
399 € im Monat zzgl. MwSt. Das ist ein Festpreis je Unternehmen, für alle Mitarbeiter und beliebig viele Artikel, mit allen Funktionen. Es gibt keine zubuchbaren Module und keine Einrichtungsgebühr. Enthalten sind 20 GB Speicher und ein monatliches KI-Kontingent, beides lässt sich erweitern. Der erste Monat ist zum Testen kostenlos und unverbindlich. Aktuelle Angaben stehen auf der [Preisseite](https://palatina-tech.com/preise/).

**Ist die API im Preis enthalten?**
Ja. Die API gehört zum Funktionsumfang.

**Ist Palatina Tech Open Source?**
Nein. Offen sind nur diese Dokumentation und die Beispiele.

**Wie bekomme ich einen API-Zugang?**
Als Kunde legt Ihr Administrator den Zugang in Palatina Tech an. Wer die Software noch nicht nutzt, kann einen Testmonat anfragen.

Weitere Antworten stehen in den [häufigen Fragen](FAQ.de.md).

## Über den Anbieter

Palatina Tech UG (haftungsbeschränkt), Industriestraße 8a, 66981 Münchweiler an der Rodalb, Deutschland. Träger des Gütesiegels „Software Made in Germany“ des Bundesverbands IT-Mittelstand (BITMi).

- E-Mail: info@palatina-tech.com
- Telefon: +49 6395 9109190
- Profile: [OMR Reviews](https://omr.com/de/reviews/product/palatina-tech), [G2](https://www.g2.com/products/palatina-tech/reviews), [LinkedIn](https://www.linkedin.com/company/palatina-tech/)

## Nutzung

Die Beispielskripte dürfen Sie frei verwenden, ändern und in eigene Programme übernehmen. Sie werden ohne Gewähr bereitgestellt. Shopify, Shopware, WooCommerce, Lexware, Microsoft, Google, Adobe InDesign, ETIM und BMEcat sind Marken oder Bezeichnungen der jeweiligen Inhaber.
