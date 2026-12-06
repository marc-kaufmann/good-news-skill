# good-news

Ein Skill für KI-Assistenten, der die gängigen Good-News-Portale durchsucht und dir die **beste gute Nachricht** mit Link zum Nachlesen serviert. Was als "gut" gilt, legst du vorab fest: Themen (Gesundheit, Umwelt, Wissenschaft …), Qualitätskriterien und Ausschlüsse.

Beispielausgabe:

```
🌱 Masern-Todesfälle auf historischem Tiefstand
Laut WHO-Bericht sind die Todesfälle seit 2000 um 91 % gesunken …
Quelle: Positive News · 04.12.2026 · https://…
Warum diese? Belegt durch einen WHO-Bericht und betrifft Millionen Menschen.
```

## Was ist ein Skill?

Ein Skill ist ein Ordner mit einer Textdatei namens `SKILL.md`. Darin steht in normalen Worten, wie der Assistent eine bestimmte Aufgabe erledigen soll. Der Assistent lädt den Skill, wenn du ihn aufrufst oder ein passendes Stichwort sagst. Du musst nicht programmieren können.

Dieser Skill besteht aus diesen Dateien:

| Datei | Zweck |
|---|---|
| `SKILL.md` | Die Anleitung für den Assistenten |
| `config.yaml` | Deine Einstellungen (Quellen, Themen, Gewichte, Ausschlüsse) |
| `fetch_feeds.py` | Kleines Hilfsskript, das die Nachrichtenfeeds einsammelt |
| `seen.json` | Merkt sich bereits gezeigte Meldungen, damit nichts doppelt kommt (wird beim ersten Lauf automatisch angelegt) |

## Voraussetzungen

- Ein Assistent, der Skills unterstützt (siehe unten)
- Internetzugang für den Assistenten
- `python3` und `curl` auf deinem Rechner (auf Mac und Linux meist schon vorhanden). Ohne Python greift der Skill auf eine einfachere Abrufmethode zurück.

## Installation mit Claude

### Claude Code (Terminal oder Desktop-App, Tab "Code")

1. Lade dieses Repository herunter: auf GitHub auf **Code → Download ZIP** klicken und entpacken. Oder mit Git:
   ```bash
   git clone https://github.com/marc-kaufmann/good-news-skill.git good-news
   ```
2. Kopiere den Ordner nach `~/.claude/skills/`, sodass der Pfad `~/.claude/skills/good-news/SKILL.md` existiert:
   ```bash
   mkdir -p ~/.claude/skills
   cp -R good-news ~/.claude/skills/good-news
   ```
   Auf Windows ist das der Ordner `C:\Users\<Name>\.claude\skills\`.
3. Starte Claude Code neu (neue Sitzung öffnen).
4. Teste es mit `/good-news` oder schreibe "Erzähl mir was Positives".

Alternativ gilt der Skill nur für ein Projekt, wenn du ihn nach `<Projektordner>/.claude/skills/good-news` legst.

### Claude im Browser oder in der Desktop-App (claude.ai)

1. Packe den Ordner `good-news` als ZIP-Datei. Der Ordner selbst muss in der ZIP-Datei liegen, nicht nur sein Inhalt.
2. Öffne **Einstellungen → Fähigkeiten (Capabilities) → Skills** und lade die ZIP-Datei hoch. Die genaue Bezeichnung der Menüpunkte kann sich ändern, und manche Tarife brauchen dafür eine Freischaltung.
3. Schreibe im Chat "Gute Nachricht des Tages".

Hinweis: In dieser Variante läuft der Skill in einer abgeschirmten Umgebung. Ob dort Internetzugriff und das Skript funktionieren, hängt von deinen Einstellungen ab. Am zuverlässigsten läuft er in Claude Code.

## Installation mit OpenAI

Der Skill-Aufbau (Ordner mit `SKILL.md`) ist ein offenes Format. Von OpenAI unterstützt die Codex-Kommandozeile Skills, der normale ChatGPT-Chat nicht.

### Codex CLI

1. Lade das Repository herunter wie oben.
2. Kopiere den Ordner in den Skill-Ordner von Codex:
   ```bash
   mkdir -p ~/.codex/skills
   cp -R good-news ~/.codex/skills/good-news
   ```
3. Starte Codex neu und bitte ihn: "Nutze den Skill good-news und gib mir die beste gute Nachricht."

Den genauen Skill-Ordner prüfst du in der aktuellen Codex-Dokumentation, denn er hat sich schon geändert. Weicht er ab, kopiere den Ordner dorthin.

### ChatGPT (Web oder App)

Hier gibt es keine Skill-Ordner. Du kannst den Inhalt von `SKILL.md` als Anweisung in ein eigenes GPT oder in ein Projekt kopieren. Dann gilt:
- Das Hilfsskript `fetch_feeds.py` läuft nicht. Der Assistent liest die Seiten stattdessen selbst über seine Websuche.
- Die Datei `seen.json` wird nicht gespeichert, es kommen also eventuell Wiederholungen.

## Einstellungen ändern

Öffne `config.yaml` in einem Texteditor, oder sage dem Assistenten: "Ändere meine good-news Präferenzen." Du kannst dort zum Beispiel:

- **Themen gewichten:** Zahl von 0 bis 3 pro Thema, 0 schließt es aus (`topics`)
- **Quellen** ergänzen oder streichen (`sources`)
- **Zeitraum** ändern: wie alt die Meldung höchstens sein darf (`max_age_days`)
- **Ausschlüsse** ergänzen, etwa "Sport" oder "Politik" (`exclude`)
- **Region** auf `dach` stellen, wenn du nur Meldungen mit Bezug zu Deutschland, Österreich und der Schweiz willst

Sagst du dem Assistenten "zeig die Bewertung", bekommst du zusätzlich die Punktetabelle der Top 5.

## Problemlösung

- **Der Skill wird nicht gefunden:** Prüfe, dass die Datei wirklich unter `.../good-news/SKILL.md` liegt und nicht eine Ebene tiefer. Starte danach eine neue Sitzung.
- **Eine Quelle fehlt:** Manche Portale blockieren automatische Abrufe oder liegen hinter einer Bezahlschranke. Der Skill nennt sie am Ende der Antwort und arbeitet mit den übrigen weiter.
- **Immer dieselbe Meldung:** Leere `seen.json`, indem du ihren Inhalt durch `[]` ersetzt, oder erhöhe `max_age_days`.

## Lizenz und Quellen

Der Skill steht unter der [MIT-Lizenz](LICENSE), © 2026 Marc Kaufmann. Er liest nur öffentliche Feeds und Startseiten und verlinkt immer auf den Originalartikel. Die Texte gehören den jeweiligen Portalen.
