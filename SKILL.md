---
name: good-news
description: Serviert die beste gute Nachricht aus den gängigen Good-News-Portalen (inkl. Link zum Nachlesen), gefiltert nach vorab konfigurierten Themen und Qualitätskriterien. Nutzen bei "/good-news", "gute Nachricht des Tages", "erzähl mir was Positives", "Good News", "was gibt es Gutes".
---

# good-news

Findet die eine beste gute Nachricht der letzten Tage und liefert sie auf Deutsch mit Link.

Dateien dieses Skills (im selben Ordner wie diese SKILL.md):
- `config.yaml` – Quellen, Themengewichte, Kriterien, Ausschlüsse, Zeitraum
- `fetch_feeds.py` – Hilfsskript, das die Feeds einsammelt und als JSON ausgibt
- `seen.json` – Liste bereits gezeigter Links (Array von Objekten `{"url": ..., "date": "YYYY-MM-DD"}`)

Den Ordner findest du über den Pfad, unter dem dieser Skill geladen wurde. Bei Symlink gilt der aufgelöste Pfad.

## Ablauf

### 0. Erstlauf und Konfigurationswünsche
- Fehlt `config.yaml`, oder sagt der Nutzer "good-news einrichten" bzw. "ändere meine good-news Präferenzen": Frage die Einstellungen mit AskUserQuestion ab (Themen und Gewichte 0-3, Ausschlüsse, Zeitraum, Region, Quellen) und schreibe das Ergebnis im Format der Vorlage nach `config.yaml`.
- Existiert die Datei, frage nicht erneut. Änderungen per Chat setzt du direkt in der Datei um und bestätigst sie in einem Satz.

### 1. Sammeln
1. Führe das Hilfsskript aus (nur Standardbibliothek, kein Setup nötig):
   `python3 -I <Skill-Ordner>/fetch_feeds.py <Skill-Ordner>`
   Es liest `config.yaml` und `seen.json`, ruft alle Feeds parallel ab, verträgt auch kaputtes XML und liefert JSON mit:
   - `items`: Artikel der letzten `max_age_days` Tage, pro Quelle die `top_per_source` neuesten, ohne bereits gesehene Links (Felder: source, title, url, date, teaser)
   - `fallback`: Quellen ohne Feed in der Config
   - `failed`: Quellen, deren Feed nicht lieferte
2. Für jede Quelle in `fallback` und `failed`: lies `home` mit WebFetch (oder dem Agenten `web-fetch`, parallel in einer Antwort) und entnimm die aktuellen Artikel. Nimm nur Artikel, deren Alter erkennbar ist oder die klar aktuell wirken. Gelingt das nicht, merke dir den Namen der Quelle für die Zeile "Nicht erreichbar".
3. Liefert das Skript gar nichts (z. B. kein Python), hole die Feeds ersatzweise mit `curl -sL -m 20 -A "Mozilla/5.0" <feed>` und werte sie von Hand aus.

### 2. Filtern
Entferne:
- Links, die in `seen.json` stehen
- alles, was unter `exclude` fällt (Tiervideos, Clickbait, Spendenaufrufe und Werbung, unbelegte "zu gut um wahr"-Meldungen)
- Artikel hinter einer Paywall (beim Abruf erkennbar an abgeschnittenem Text oder Login-Aufforderung)
- Artikel zu Themen mit Gewicht 0
- bei `region: dach` alles ohne Bezug zu Deutschland, Österreich oder der Schweiz

### 3. Bewerten
Ordne jede übrig gebliebene Meldung genau einem Themenfeld aus `topics` zu. Bewerte sie dann von 0 bis 10 nach:
- Themengewicht (je höher, desto mehr Punkte)
- den `criteria` mit ihren Gewichten: belegter Fortschritt, Wirkungsbreite, Dauerhaftigkeit, verlinkte Primärquelle; Wohlfühl-Anekdoten ohne Substanz bringen nur Punkte nach niedrigem Gewicht

Bei Gleichstand gewinnt die neuere Meldung. Öffne bei den Top 3 bis 5 den Artikel selbst, bevor du entscheidest. Prüfe, ob die Aussage wirklich im Text steht und ob sie belegt ist, und lass Teaser nicht allein entscheiden.

### 4. Ausgabe (immer auf Deutsch, auch bei englischer Quelle)

```
🌱 **<Titel>**
<3 Sätze Zusammenfassung>
Quelle: <Portal> · <Datum> · <Link>
Warum diese? <ein Satz>

Weitere gute Nachrichten:
- <Titel> – <Portal> – <Link>
- <Titel> – <Portal> – <Link>
```

- Die Zahl der Alternativen kommt aus `alternatives`.
- Fiel eine Quelle aus, hänge eine Zeile an: "Nicht erreichbar: <Namen>".
- Sagt der Nutzer "zeig die Bewertung", gib zusätzlich die Punktetabelle der Top 5 aus (Titel, Themenfeld, Punkte).
- Übersetze Titel ins Deutsche, den Link lässt du im Original.

### 5. Verlauf speichern
Fehlt `seen.json`, lege sie an. Trage die Links der Hauptmeldung und der Alternativen mit dem heutigen Datum in `seen.json` ein. Entferne Einträge, die älter als 60 Tage sind.

## Grundregeln
- Gib keine Meldung aus, die du nicht selbst geöffnet und gelesen hast.
- Erfinde keine Links, Zahlen oder Zitate. Findest du nichts, das die Filter besteht, sag es offen und biete an, den Zeitraum zu verlängern oder Ausschlüsse zu lockern.
- Der Skill läuft nur auf Abruf. Für eine tägliche Ausführung kann der Nutzer eine Scheduled Task anlegen lassen, die `/good-news` aufruft.
