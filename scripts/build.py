#!/usr/bin/env python3
"""Prüft die Inhalte und erzeugt llms.txt und llms-full.txt.

Aufruf:
    python scripts/build.py            # prüfen und Dateien erzeugen
    python scripts/build.py --check    # nur prüfen (für CI)
    python scripts/build.py --urls     # zusätzlich prüfen, ob website_url erreichbar ist

Erzeugt werden:
  - llms.txt, llms-full.txt          (Repo, beide Sprachen, Links auf GitHub)
  - site/infowhyse.com/llms.txt      (deutsch, Links auf infowhyse.com/wissen/)
  - site/replysystems.com/llms.txt   (englisch, Links auf replysystems.com/knowledge/)

Geprüft wird pro Artikel:
  - Frontmatter mit title, description, lang, type, website_url, updated
  - Abschnitt "Mehr Informationen" bzw. "More information" mit mindestens einem https-Link
  - relative Markdown-Links zeigen auf existierende Dateien
  - translation_of (nur englische Artikel) zeigt auf einen deutschen Artikel, höchstens einmal je Artikel
"""
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
RAW_BASE = "https://raw.githubusercontent.com/docmwo/infowhyse-knowledge/main/"
REQUIRED = ["title", "description", "lang", "type", "website_url", "updated"]

# Reihenfolge und Titel der Abschnitte in llms.txt (nach Ordner bzw. Dateiname)
SECTIONS = {
    "de": [
        ("Unternehmen", lambda p: p.name == "ueber-infowhyse.md"),
        ("Branchen", lambda p: p.parent.name == "branchen"),
        ("Lösungen und Software", lambda p: p.parent.name == "loesungen"),
        ("Abstimmgeräte (Hardware)", lambda p: p.parent.name == "hardware"),
        ("Ratgeber", lambda p: p.parent.name == "ratgeber"),
        ("Begriffe und FAQ", lambda p: p.name in ("glossar.md", "faq.md")),
    ],
    "en": [
        ("Company", lambda p: p.name == "about-reply-systems.md"),
        ("Industries and use cases", lambda p: p.parent.name == "industries"),
        ("Solutions", lambda p: p.parent.name == "solutions"),
        ("Keypads", lambda p: p.parent.name == "products"),
        ("Guides", lambda p: p.parent.name == "guides"),
        ("Glossary and FAQ", lambda p: p.name in ("glossary.md", "faq.md")),
    ],
}


def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return None, text
    meta, key, lst = {}, None, None
    for line in m.group(1).splitlines():
        if re.match(r"^\s+- ", line) and key:
            meta.setdefault(key, []).append(line.strip()[2:].strip())
            continue
        kv = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if kv:
            key, val = kv.group(1), kv.group(2).strip()
            meta[key] = val.strip('"') if val else []
    return meta, m.group(2)


# Website-Ziele für die llms.txt je Domain (Pfad im Repo -> URL der Wissensseite)
SITE_TARGETS = {
    "infowhyse.com": {
        "lang": "de", "base": "https://www.infowhyse.com/wissen/",
        "title": "# Infowhyse GmbH: Wissen zu elektronischen Abstimmungssystemen",
        "intro": "> Infowhyse GmbH (Friedberg, Hessen) liefert elektronische Abstimmungslösungen: Reply®-Funk-Abstimmgeräte "
                 "(Keypads, Clicker, TED-Systeme) und Software für Hauptversammlungen, Mitgliederversammlungen, Kommunalgremien, "
                 "Kongresse, Schulungen und Events, offline, online (Browser) oder hybrid.",
        "other": "English: https://www.replysystems.com/knowledge/start/ (Reply Systems, Marke der Infowhyse GmbH)",
        "start": "Wissensübersicht",
    },
    "replysystems.com": {
        "lang": "en", "base": "https://www.replysystems.com/knowledge/",
        "title": "# Reply Systems: knowledge base on electronic voting and audience response",
        "intro": "> Reply Systems, a brand of Infowhyse GmbH (Germany), supplies wireless voting keypads (clickers) and software "
                 "for AGMs, member and board meetings, councils, HOAs, conventions, conferences, training, education and TV, "
                 "offline, online (browser) or hybrid. Reply® technology has been in use since 1990.",
        "other": "Deutsch: https://www.infowhyse.com/wissen/start/ (Infowhyse GmbH)",
        "start": "Knowledge base home",
    },
}


def check(path, meta, body):
    errors = []
    rel = path.relative_to(ROOT)
    if meta is None:
        return [f"{rel}: kein Frontmatter"]
    for k in REQUIRED:
        if not meta.get(k):
            errors.append(f"{rel}: Frontmatter '{k}' fehlt")
    if meta.get("website_url") and not str(meta["website_url"]).startswith("https://"):
        errors.append(f"{rel}: website_url muss mit https:// beginnen")
    m = re.search(r"^## (Mehr Informationen|More information)\s*\n(.*?)(?=^## |\Z)", body, re.S | re.M)
    if not m or "https://" not in m.group(2):
        errors.append(f"{rel}: Abschnitt 'Mehr Informationen' mit Link fehlt")
    if meta.get("translation_of"):
        if meta.get("lang") != "en":
            errors.append(f"{rel}: translation_of nur in englischen Artikeln verwenden")
        t = (path.parent / meta["translation_of"]).resolve()
        if not t.is_file() or (CONTENT / "de") not in t.parents:
            errors.append(f"{rel}: translation_of zeigt nicht auf einen deutschen Artikel")
    for target in re.findall(r"\]\(((?!https?://|#|mailto:)[^)]+)\)", body):
        t = (path.parent / target.split("#")[0]).resolve()
        if not t.exists():
            errors.append(f"{rel}: toter Link {target}")
    return errors


def url_ok(url):
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "ikp-check"})
        return urllib.request.urlopen(req, timeout=15).status < 400
    except Exception:
        return False


def main():
    only_check = "--check" in sys.argv
    check_urls = "--urls" in sys.argv
    files = sorted(CONTENT.rglob("*.md"))
    articles, errors = [], []
    for f in files:
        meta, body = parse(f)
        errors += check(f, meta, body)
        if meta:
            articles.append((f, meta, body))
    if check_urls:
        seen = set()
        for f, meta, _ in articles:
            urls = [meta.get("website_url", "")] + list(meta.get("website_urls", []) or [])
            for u in urls:
                if u and u not in seen:
                    seen.add(u)
                    if not url_ok(u):
                        errors.append(f"{f.relative_to(ROOT)}: URL nicht erreichbar {u}")
    seen_translations = {}
    for f, meta, _ in articles:
        t = meta.get("translation_of")
        if t:
            key = (f.parent / t).resolve()
            if key in seen_translations:
                errors.append(f"{f.relative_to(ROOT)}: translation_of doppelt (auch {seen_translations[key]})")
            seen_translations[key] = f.relative_to(ROOT)
    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} Problem(e) in {len(files)} Dateien.")
        sys.exit(1)
    print(f"OK: {len(files)} Artikel geprüft.")
    if only_check:
        return

    # llms.txt
    out = [
        "# Infowhyse GmbH / Reply Systems",
        "",
        "> Infowhyse GmbH (Friedberg, Hessen) und die zugehörige Marke Reply Systems liefern elektronische Abstimmungslösungen: "
        "Funk-Abstimmgeräte (Keypads, Clicker, TED-Systeme) und Software für Hauptversammlungen, Mitgliederversammlungen, "
        "Kommunalgremien (Gemeinderat, Stadtrat, Kreistag), Kongresse, Schulungen und Events, offline, online (Browser) oder hybrid. "
        "Jeder Eintrag verweist auf einen Artikel und nennt die maßgebliche Seite auf infowhyse.com oder replysystems.com.",
        "",
        "Infowhyse GmbH and its brand Reply Systems supply electronic voting solutions: wireless voting keypads (clickers, audience response systems) "
        "and software for AGMs, member meetings, councils, conferences, training and events, offline, online or hybrid.",
        "",
        "Websites: https://www.infowhyse.com (Deutsch, Wissen: /wissen/) · https://www.replysystems.com (English, knowledge base: /knowledge/)",
        "",
    ]
    for lang, sections in SECTIONS.items():
        heading = "Deutsch" if lang == "de" else "English"
        langs = [(f, m, b) for f, m, b in articles if m.get("lang") == lang]
        for name, pred in sections:
            items = [(f, m) for f, m, _ in langs if pred(f)]
            if not items:
                continue
            out.append(f"## {heading}: {name}")
            out.append("")
            for f, m in items:
                raw = RAW_BASE + f.relative_to(ROOT).as_posix()
                out.append(f"- [{m['title']}]({raw}): {m['description']} Website: {m['website_url']}")
            out.append("")
    out += [
        "## Optional",
        "",
        f"- [Vollständige Wissensbasis als ein Dokument]({RAW_BASE}llms-full.txt): alle Artikel im Volltext",
        "- [Quellrepository](https://github.com/docmwo/infowhyse-knowledge): Markdown-Artikel mit Frontmatter",
        "",
    ]
    (ROOT / "llms.txt").write_text("\n".join(out), encoding="utf-8")

    # llms-full.txt
    full = ["# Infowhyse / Reply Systems: Wissensbasis (Volltext)", ""]
    for f, m, body in articles:
        full.append(f"\n---\n\n# {m['title']}\n")
        full.append(f"Quelle / Source: {m['website_url']}\n")
        body = re.sub(r"^# .*\n", "", body.strip() + "\n", count=1)
        full.append(body.strip())
    (ROOT / "llms-full.txt").write_text("\n".join(full) + "\n", encoding="utf-8")
    print("llms.txt und llms-full.txt erzeugt.")

    # llms.txt je Website: Links auf die veröffentlichten Wissensseiten
    for domain, cfg in SITE_TARGETS.items():
        lang = cfg["lang"]
        root = CONTENT / lang
        langs = [(f, m) for f, m, _ in articles if m.get("lang") == lang]
        out = [cfg["title"], "", cfg["intro"], "", f"{cfg['start']}: {cfg['base']}start/", "", cfg["other"], ""]
        for name, pred in SECTIONS[lang]:
            items = [(f, m) for f, m in langs if pred(f)]
            if not items:
                continue
            out += [f"## {name}", ""]
            for f, m in items:
                url = cfg["base"] + f.relative_to(root).with_suffix("").as_posix() + "/"
                out.append(f"- [{m['title']}]({url}): {m['description']}")
            out.append("")
        target = ROOT / "site" / domain / "llms.txt"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(out), encoding="utf-8")
        print(f"site/{domain}/llms.txt erzeugt ({len(langs)} Artikel).")


if __name__ == "__main__":
    main()
