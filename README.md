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
3. Claude Code erkennt neue Skills meist sofort. Taucht er nicht auf, gib `/reload-skills` ein oder starte eine neue Sitzung.
4. Teste es mit `/good-news` oder schreibe "Erzähl mir was Positives".

Alternativ gilt der Skill nur für ein Projekt, wenn du ihn nach `<Projektordner>/.claude/skills/good-news` legst.

### Claude im Browser oder in der Desktop-App (claude.ai)

1. Der Ordner muss `good-news` heißen. Wenn du das Repo als ZIP von GitHub geladen hast, heißt der entpackte Ordner anders (`good-news-skill-main`). Benenne ihn um, sonst lehnt Claude den Upload ab.
2. Packe den Ordner `good-news` als ZIP-Datei. Der Ordner selbst muss in der ZIP-Datei liegen, nicht nur sein Inhalt.
3. Öffne **Customize → Skills**, klicke auf **+**, dann auf **+ Create skill** und wähle **Upload a skill**. Lade die ZIP-Datei hoch.
4. Dafür muss die Code-Ausführung aktiv sein: **Settings → Capabilities → Code execution and file creation** (je nach Oberfläche heißt der Punkt **Create and edit files**).
5. Schreibe im Chat "Gute Nachricht des Tages".

Skills gibt es in allen Tarifen. Bei Team und Enterprise kann ein Admin das Hochladen sperren. Ob ein Skill in claude.ai Internetzugriff hat, hängt von deinen Einstellungen ab. Am zuverlässigsten läuft dieser Skill in Claude Code.

## Installation mit OpenAI

Der Skill-Aufbau (Ordner mit `SKILL.md`) ist ein offenes Format, das auch OpenAI nutzt.

### Codex (Kommandozeile oder IDE-Erweiterung)

1. Lade das Repository herunter wie oben.
2. Kopiere den Ordner in den Skill-Ordner von Codex:
   ```bash
   mkdir -p ~/.agents/skills
   cp -R good-news ~/.agents/skills/good-news
   ```
   Für ein einzelnes Projekt legst du ihn stattdessen nach `<Projektordner>/.agents/skills/good-news`.
3. Codex erkennt neue Skills automatisch. Taucht er nicht auf, starte Codex neu. Mit `/skills` siehst du die installierten Skills.
4. Rufe ihn mit `$good-news` auf oder bitte Codex: "Gib mir die beste gute Nachricht."

Die OpenAI-Dokumentation nennt `~/.agents/skills` als Ort für persönliche Skills. Ältere Anleitungen verwenden `~/.codex/skills`. Ob dieser alte Pfad noch geht, ist nicht belegt.

### ChatGPT

**Der einfachste Weg (getestet):** Schreibe in einen ChatGPT-Chat den Link zu diesem Repository und bitte darum, den Skill zu installieren, zum Beispiel:

> Bitte installiere mir den Skill aus https://github.com/marc-kaufmann/good-news-skill

Das hat im Test ausgereicht. Du musst nichts herunterladen oder hochladen. Im Test lieferte der Skill in ChatGPT eine gute Nachricht mit Link. Das Hilfsskript `fetch_feeds.py` lief dabei nicht, ChatGPT hat die Nachrichtenseiten selbst gelesen.

ChatGPT unterstützt Skills nur in bestimmten Tarifen (laut OpenAI-Hilfe Business, Enterprise, Healthcare und Edu, abhängig von den Workspace-Einstellungen). Klappt der einfache Weg bei dir nicht, kannst du den Skill von Hand hochladen. Die Hilfe beschreibt das so:

1. Wähle in der Seitenleiste **Plugins**.
2. Öffne im **Plugin Directory** den Tab **Skills**.
3. Wähle **Add** und dann **Upload from your computer**.

ChatGPT prüft hochgeladene Skills automatisch. Ein Skill kann den Status **Needs Review** oder **Blocked** bekommen und lässt sich dann erst nach Prüfung oder gar nicht nutzen. Welches Dateiformat der Upload erwartet, nennt die Hilfe nicht.

Was du in ChatGPT beachten solltest: Das Skript `fetch_feeds.py` läuft dort nicht, die Nachrichtenseiten liest ChatGPT selbst. Das Ergebnis war im Test trotzdem brauchbar. Die Datei `seen.json` speichert ChatGPT auch zwischen verschiedenen Chats, bereits gezeigte Meldungen kommen also nicht doppelt.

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
