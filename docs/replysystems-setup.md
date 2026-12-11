# Einrichtung: englische Wissensbasis auf replysystems.com

Ziel: Die Artikel aus `content/en` erscheinen unter `https://www.replysystems.com/knowledge/…`, genauso wie die deutschen unter `https://www.infowhyse.com/wissen/…`. Aufteilung: **infowhyse.com = Deutsch, replysystems.com = Englisch.** Beide Fassungen sind per hreflang verknüpft, damit Google und KI-Suchen sie als Sprachversionen derselben Inhalte erkennen und nicht als Dubletten.

Ausgangslage replysystems.com: WordPress mit Sydney-Theme und SiteOrigin, Polylang (Englisch auf der Root, Deutsch unter `/de/`), Yoast SEO, Hosting bei SiteGround.

## 1. Plugins einspielen (ca. 10 Minuten)

Per SiteGround-Dateimanager oder SFTP nach `wp-content/mu-plugins/` kopieren (Ordner anlegen, falls er fehlt):

| Datei | Wohin | Zweck |
|---|---|---|
| `wordpress/rs-knowledge-base.php` | replysystems.com | Beitragstyp `knowledge` unter `/knowledge/`, Yoast-Felder per REST, Polylang-Sprache per REST (`pll_lang`) |
| `wordpress/iw-knowledge-hreflang.php` | replysystems.com **und** infowhyse.com | hreflang-Verknüpfung zwischen `/knowledge/…` und `/wissen/…` |

Danach auf replysystems.com: **Einstellungen › Permalinks › Änderungen speichern** (ohne etwas zu ändern), damit `/knowledge/` funktioniert.

Must-Use-Plugins sind immer aktiv und erscheinen unter **Plugins › Must-Use**.

## 2. Polylang (ca. 2 Minuten)

**Sprachen › Einstellungen › Benutzerdefinierte Inhaltstypen und Taxonomien:** Haken bei **Knowledge** prüfen (das Plugin setzt ihn automatisch; einmal speichern schadet nicht). Englisch muss Standardsprache bleiben, mit „Sprachkennung für die Standardsprache in URLs ausblenden“, damit die Adressen `/knowledge/…` lauten und nicht `/en/knowledge/…`.

## 3. API-Benutzer und GitHub-Secrets (ca. 10 Minuten)

1. Auf replysystems.com Benutzer **github-publisher** anlegen, Rolle **Redakteur** (Editor).
2. Im Profil dieses Benutzers unter **Anwendungspasswörter** ein Passwort „GitHub Import“ erzeugen.
3. Im GitHub-Repo unter **Settings › Secrets and variables › Actions** zwei neue Secrets anlegen:
   - `RS_WP_URL` = `https://www.replysystems.com`
   - `RS_WP_APP_PASSWORD` = das Anwendungspasswort
4. **SiteGround › Security:** Wie bei infowhyse.com müssen authentifizierte REST-Aufrufe aus GitHub Actions ohne Browser-Challenge durchkommen. Antwortet der Server beim Test mit HTTP 202, blockiert der Bot-Schutz; dann die Ausnahme so einrichten wie bei infowhyse.

## 4. Verbindung testen und importieren

In GitHub unter **Actions**:

1. **Test WordPress Connection** › Run workflow › Zielseite `replysystems`. Prüft Anmeldung und ob `/wp-json/wp/v2/knowledge` erreichbar ist.
2. **Test WordPress Import** › `replysystems` › `dry-run`. Zeigt, welche Seiten neu angelegt würden.
3. Dasselbe mit `apply`. Alle Seiten werden als **Entwurf** angelegt: Startseite `knowledge/start`, die Bereiche `industries`, `solutions`, `products`, `guides` und 39 Artikel.

Lokal geht der Prüflauf ohne Zugangsdaten mit `python scripts/import_wordpress.py --site replysystems --local`.

## 5. Prüfen und veröffentlichen

- Entwürfe unter **Knowledge** in WordPress durchsehen; Darstellung im Sydney-Theme prüfen (Tabellen, Überschriften).
- Veröffentlichen: zuerst `start` und die vier Bereichsseiten, dann die Artikel. Der Import behält den Status bei späteren Läufen bei.
- Spätere Änderungen nur im Repo vornehmen und den Import erneut starten; Änderungen direkt in WordPress werden beim nächsten Import überschrieben.

## 6. Menü, robots.txt, Sitemap

- **Menü:** Hauptmenü um **Knowledge** › `https://www.replysystems.com/knowledge/start/` ergänzen, darunter optional Industries, Solutions, Keypads, Guides. Zusätzlich im Footer verlinken.
- **robots.txt** (Yoast › Werkzeuge › Datei-Editor oder Dateimanager) durch `wordpress/robots-replysystems.txt` ersetzen. Änderungen gegenüber heute: Bilder (`/wp-content/uploads/`) sowie CSS/JS (`/wp-content/plugins/`, `/wp-includes/`) werden nicht mehr gesperrt; die Sitemap zeigt auf den Yoast-Index `sitemap_index.xml` statt nur auf `page-sitemap.xml`.
- **Yoast › Einstellungen › Inhaltstypen › Knowledge:** „In Suchergebnissen anzeigen“ = an. Danach muss `https://www.replysystems.com/knowledge-sitemap.xml` im Sitemap-Index auftauchen.
- **Google Search Console:** Sitemap `sitemap_index.xml` einreichen, Startseite `/knowledge/start/` zur Indexierung anmelden. Zusätzlich **Bing Webmaster Tools** einrichten (Sitemap einreichen), weil ChatGPT- und Copilot-Suche auf den Bing-Index zurückgreifen.

## 7. llms.txt

`python scripts/build.py` erzeugt je Website eine eigene Datei:

| Datei im Repo | Hochladen nach |
|---|---|
| `site/replysystems.com/llms.txt` | `https://www.replysystems.com/llms.txt` (ersetzt die vorhandene) |
| `site/infowhyse.com/llms.txt` | `https://www.infowhyse.com/llms.txt` |

Die Einträge verlinken direkt auf die Wissensseiten der jeweiligen Domain. Erst hochladen, wenn die Seiten veröffentlicht sind.

## 8. hreflang auf infowhyse.com aktivieren (nachdem die englischen Seiten online sind)

1. `wordpress/iw-knowledge-hreflang.php` auf infowhyse.com nach `wp-content/mu-plugins/` kopieren.
2. Den infowhyse-Import einmal mit der Variable `IW_ALTERNATES=1` laufen lassen (lokal: `IW_ALTERNATES=1 python scripts/import_wordpress.py --site infowhyse --apply`, oder die Variable im Workflow ergänzen). Dann tragen 37 deutsche Artikel den Verweis auf ihre englische Fassung.

Auf replysystems.com schreibt der Import die Verweise auf die deutschen Seiten automatisch. Ausgegeben werden die Tags nur bei veröffentlichten Seiten.

Welche Artikel zusammengehören, steht im Feld `translation_of` der englischen Artikel. Englische Artikel ohne deutsches Gegenstück (z. B. HOAs) und deutsche ohne englisches (z. B. Jagdgenossenschaften, Kommunalaufsicht Brandenburg) bekommen keinen Verweis.

## Kontrolle nach dem Livegang

- [ ] `https://www.replysystems.com/knowledge/start/` lädt, Menüpunkt vorhanden
- [ ] Quelltext eines Artikels: `<link rel="alternate" hreflang="de" …>` und Yoast-Title/Description vorhanden
- [ ] `https://www.replysystems.com/knowledge-sitemap.xml` listet die Artikel
- [ ] `https://www.replysystems.com/robots.txt` neu
- [ ] `https://www.replysystems.com/llms.txt` neu
- [ ] Search Console und Bing: Sitemap eingereicht
