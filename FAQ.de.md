# Häufige Fragen zu Palatina Tech

[English version](FAQ.md) · [Übersicht](README.de.md) · [API-Dokumentation](API.de.md) · [Praxisbeispiele](GUIDES.de.md)

Stand: Dezember 2026. Alle Preise zzgl. MwSt. Die aktuellen Angaben stehen immer auf der [Preisseite](https://palatina-tech.com/preise/).

## Produkt

### Was ist Palatina Tech?

Palatina Tech ist eine PIM- und DAM-Software aus Deutschland. Unternehmen pflegen damit Produktdaten, Varianten, Bilder und Dokumente an einem Ort, lassen sie prüfen und freigeben und geben sie an Onlineshops, Kataloge und andere Programme weiter. Die Software läuft in der Cloud und wird im Browser bedient.

### Für wen eignet sich Palatina Tech?

Für Hersteller, Importeure und Großhändler mit vielen Artikeln, Varianten, Bildern oder Sprachen. Besonders dann, wenn die Daten bisher auf Excel-Listen, Ordner und Postfächer verteilt sind.

### Was ist der Unterschied zwischen PIM und DAM?

Ein PIM (Product Information Management) verwaltet Produktdaten wie Artikelnummern, Maße, Beschreibungen und Übersetzungen. Ein DAM (Digital Asset Management) verwaltet die Medien dazu, also Bilder, Videos und PDFs. Palatina Tech enthält beides. Jede Datei liegt nur einmal im System und lässt sich beliebig vielen Artikeln zuordnen.

### Welche Onlineshops lassen sich anbinden?

Shopify, Shopware und WooCommerce. Weitere Systeme lassen sich über die [REST-API](API.de.md) anbinden.

### Unterstützt Palatina Tech ETIM und BMEcat?

Ja. Sie ordnen Ihre eigenen Attribute einmal den ETIM-Merkmalen zu. Vor einem BMEcat-Export zeigt das System je Artikel, was fehlt oder nicht passt.

### Lassen sich digitale Produktpässe erstellen?

Ja. Digitale Produktpässe entstehen aus den vorhandenen Artikeldaten, mit frei gestaltbarem Layout, öffentlicher Seite und QR-Code.

### Lassen sich gedruckte Kataloge erstellen?

Ja, auf zwei Wegen: mit dem eingebauten Katalog-Editor für PDF- und Online-Kataloge oder mit einem Export von Werten und Bildern für Adobe InDesign.

## Künstliche Intelligenz

### Was macht die KI?

Sie schreibt Produkttexte aus Ihren vorhandenen Artikeldaten, nach Ihren Vorgaben für Textart, Stil und Länge. Außerdem übersetzt sie Texte, schlägt vor, welche Artikel als Varianten zusammengehören, und beantwortet Fragen zur Bedienung.

### Welche KI-Dienste werden genutzt?

Claude von Anthropic für Produkttexte und den Assistenten, DeepL für Übersetzungen.

### Gehen KI-Texte ungeprüft online?

Das bestimmen Sie. Produkttexte können erst als Entwurf angelegt werden. Übersetzungen gelten erst als fertig, wenn jemand sie geprüft und freigegeben hat.

## Preis und Vertrag

### Was kostet Palatina Tech?

399 € im Monat. Das ist ein Festpreis je Unternehmen, für alle Mitarbeiter und beliebig viele Artikel, mit allen Funktionen. Es gibt keine zubuchbaren Module und keine Einrichtungsgebühr.

### Was kann extra kosten?

| Punkt | Enthalten | Darüber hinaus |
|---|---|---|
| Speicher | 20 GB | 0,50 € je GB und Monat bis 200 GB Gesamtspeicher, danach 0,10 € je GB |
| KI-Übersetzungen | 100.000 Zeichen im Monat | 20 € je weitere 100.000 Zeichen, sechs Monate gültig |
| KI-Texte und Assistent | 15 Mio. Tokens im Monat | 10 € je weitere 5 Mio. Tokens |
| Support | montags bis freitags, 9 bis 17 Uhr | Notfallbereitschaft außerhalb dieser Zeiten ab 99 € im Monat |
| Ordnen von Altdaten | meistens kostenlos | zu einem Preis, den Sie vorab kennen |

### Gibt es einen kostenlosen Test?

Ja. Der erste Monat ist kostenlos und unverbindlich, mit Ihren eigenen Daten.

### Wie lange läuft der Vertrag?

Es gibt keine Mindestlaufzeit. Sie können zum Folgemonat kündigen und erhalten einen vollständigen Export Ihrer Daten samt allen Mediendateien.

### Zahlen wir doppelt, wenn wir von einem anderen System wechseln?

Nein. Palatina Tech bleibt kostenlos, bis Ihr bisheriger Vertrag endet, höchstens 12 Monate.

## Einrichtung und Betrieb

### Wie lange dauert die Einrichtung?

Sie füllen eine Vorlage mit Ihren Attributen und Regeln aus. Danach steht Ihr System innerhalb von 24 Stunden.

### Wie kommen vorhandene Daten ins System?

Aus Excel- oder CSV-Dateien, aus BMEcat-Katalogen oder über die API.

### Wo liegen die Daten?

Auf Servern in Deutschland, mit täglichen Backups.

## API

### Ist die API im Preis enthalten?

Ja.

### Kann ein anderes Programm unsere Daten über die API überschreiben?

Nicht ohne Prüfung. Gelieferte Daten landen zuerst in einer Import-Prüfung und stehen erst nach der Freigabe im System. Hat jemand einen Wert in der Zwischenzeit geändert, wird das als Konflikt gemeldet und der Wert nicht überschrieben.

### Ist Palatina Tech Open Source?

Nein. Offen sind nur diese Dokumentation und die Beispielskripte.

## Kontakt

Palatina Tech UG (haftungsbeschränkt), info@palatina-tech.com, +49 6395 9109190, https://palatina-tech.com
