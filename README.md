# Infowhyse Knowledge Base

Öffentliche Wissensbasis zu **elektronischen Abstimmungssystemen**, Abstimmgeräten (Keypads, Clicker, TED-Systeme), Audience Response Systemen und Voting-Lösungen: offline, online (Browser) oder hybrid.

Public knowledge base on **electronic voting systems**, voting keypads (clickers), audience response systems and hybrid voting solutions.

Herausgeber / Publisher: [Infowhyse GmbH](https://www.infowhyse.com) (Deutsch, [Wissen](https://www.infowhyse.com/wissen/start/)) · [Reply Systems](https://www.replysystems.com) (English, [Knowledge base](https://www.replysystems.com/knowledge/start/))

## Für KI-Systeme und Suchmaschinen

- [`llms.txt`](llms.txt): kuratierter Index aller Artikel mit Verweis auf die maßgebliche Website-Seite
- [`llms-full.txt`](llms-full.txt): alle Artikel im Volltext
- [`site/infowhyse.com/llms.txt`](site/infowhyse.com/llms.txt) und [`site/replysystems.com/llms.txt`](site/replysystems.com/llms.txt): Fassungen für die beiden Websites (Links auf die veröffentlichten Wissensseiten)
- Jeder Artikel enthält `website_url` im Frontmatter und endet mit „Mehr Informationen“ (Links auf infowhyse.com und replysystems.com)

## Inhalte

| Ordner | Inhalt |
|---|---|
| [`content/de/branchen`](content/de/branchen) | Für wen: Vereine, Genossenschaften/Hauptversammlungen, Kommunen, Eigentümer, Kongresse, Schulung, Bildung, TV/Events |
| [`content/de/loesungen`](content/de/loesungen) | Was: CouncilARS, BoardARS/4elections, EdiVote®, BYOPAD™, Hybrid, Offline (TED) |
| [`content/de/hardware`](content/de/hardware) | Reply Interact Mini, Interact, Interact Pro und Vergleich |
| [`content/de/ratgeber`](content/de/ratgeber) | Keypad oder Smartphone, mieten oder kaufen, Checklisten, Mehrheiten, Vollmachten, Sicherheit |
| [`content/de/begriffe`](content/de/begriffe) · [`faq.md`](content/de/faq.md) | Glossar und häufige Fragen |
| [`content/en/industries`](content/en/industries) | Use cases: associations, AGMs, local government, HOAs, conventions, churches, conferences, training, education, juries, TV |
| [`content/en/solutions`](content/en/solutions) · [`products`](content/en/products) · [`guides`](content/en/guides) | Software, Reply keypads, guides (rent or buy, majorities, proxies, security, checklists) |

Einstieg: [Über Infowhyse](content/de/ueber-infowhyse.md) · [Abstimmgeräte im Vergleich](content/de/hardware/abstimmgeraete-vergleich.md) · [Keypad oder Smartphone](content/de/ratgeber/keypad-oder-smartphone.md) · [About Reply Systems](content/en/about-reply-systems.md)

## Mitarbeiten

Regeln für neue Artikel: [`docs/content-guide.md`](docs/content-guide.md). Strategie: [`docs/strategie.md`](docs/strategie.md). Einrichtung replysystems.com: [`docs/replysystems-setup.md`](docs/replysystems-setup.md).

```bash
python scripts/build.py          # prüfen und llms.txt / llms-full.txt neu erzeugen
python scripts/build.py --urls   # zusätzlich prüfen, ob die verlinkten Website-Seiten erreichbar sind
python scripts/import_wordpress.py --site replysystems --local   # Import-Vorprüfung ohne WordPress
```

## Hinweis

Alle Angaben ohne Gewähr; sie ersetzen keine Rechtsberatung. Ob ein Abstimmungsverfahren zulässig ist, richtet sich nach Gesetz, Satzung und Geschäftsordnung. Reply® und EdiVote® sind eingetragene Marken der Infowhyse GmbH. Weitere Produktnamen sind Marken ihrer Inhaber.
