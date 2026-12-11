"""Wissensartikel aus content/<sprache> per REST-API nach WordPress übertragen.

Zwei Zielseiten:
  --site infowhyse     content/de  -> https://www.infowhyse.com/wissen/...      (Standard)
  --site replysystems  content/en  -> https://www.replysystems.com/knowledge/...

Neue Artikel werden immer als Entwurf angelegt; bei vorhandenen Artikeln bleibt
der Status (Entwurf/veröffentlicht) erhalten.

Umgebungsvariablen: WP_URL, WP_USER, WP_APP_PASSWORD
Optional: IW_ALTERNATES=1 schreibt auch auf infowhyse.com den Sprachverweis
(hreflang) auf die englische Fassung; dafür muss dort das Plugin
wordpress/iw-knowledge-hreflang.php installiert sein.
"""
import html as html_lib
import argparse
import base64
import json
import os
import pathlib
import re
import time
import urllib.error
import urllib.parse
import urllib.request

import markdown
import yaml

# --------------------------------------------------
# Zielseiten
# --------------------------------------------------

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]

SITES = {
    "infowhyse": {
        "lang": "de",
        "content": "content/de",
        "rest_base": "wissen",
        "path": "wissen",
        "base_url": "https://www.infowhyse.com",
        "polylang": None,
        "alternates": os.environ.get("IW_ALTERNATES") == "1",
        "alternate_lang": "en",
        "sections": {
            "branchen": "Branchen",
            "loesungen": "Lösungen",
            "hardware": "Abstimmgeräte",
            "ratgeber": "Ratgeber",
            "begriffe": "Begriffe",
        },
        "intros": {
            "branchen": "Finden Sie passende Abstimmungslösungen für Ihre Branche und Ihre Versammlung.",
            "loesungen": "Vergleichen Sie Software und Verfahren für Wahlen, Abstimmungen und Live-Umfragen.",
            "hardware": "Lernen Sie Reply-Abstimmgeräte kennen und vergleichen Sie die Modelle.",
            "ratgeber": "Planen Sie Ihre Abstimmung mit Checklisten, Entscheidungshilfen und Praxiswissen.",
            "begriffe": "Schlagen Sie Begriffe rund um elektronische Abstimmungen nach.",
        },
        "home_entries": [
            ("branchen", "Branchen", None),
            ("loesungen", "Lösungen", None),
            ("hardware", "Abstimmgeräte", None),
            ("ratgeber", "Ratgeber", None),
            ("begriffe/glossar", "Glossar", "Begriffe verständlich erklärt."),
            ("faq", "Häufige Fragen", "Antworten auf häufige Fragen zu Abstimmungssystemen."),
        ],
        "required": ("faq", "begriffe/glossar", "ueber-infowhyse"),
        "about": ("ueber-infowhyse", "Über Infowhyse"),
        "home_title": "Wissen",
        "home_intro": "Wie stimmen Sie sicher und passend zu Ihrer Veranstaltung ab? "
                      "Hier finden Sie Lösungen, Geräte und praktische Hilfen für Ihre Planung.",
        "home_seo": {
            "_yoast_wpseo_title": "Wissen zu Abstimmungssystemen | Infowhyse",
            "_yoast_wpseo_metadesc": "Branchen, Abstimmungslösungen, Reply-Abstimmgeräte und Ratgeber: "
                                     "Finden Sie das passende Wissen für Ihre Veranstaltung.",
            "_yoast_wpseo_focuskw": "Abstimmungssysteme",
        },
        "section_seo_suffix": " | Infowhyse Wissen",
        "crumb_label": "Brotkrümelnavigation",
        "back_section": "Zur Bereichsübersicht",
        "back_home": "Zur Wissensübersicht",
        "marker": "<!-- infowhyse:generated-navigation:v1 -->",
    },
    "replysystems": {
        "lang": "en",
        "content": "content/en",
        "rest_base": "knowledge",
        "path": "knowledge",
        "base_url": "https://www.replysystems.com",
        "polylang": "en",
        "alternates": True,
        "alternate_lang": "de",
        "sections": {
            "industries": "Industries",
            "solutions": "Solutions",
            "products": "Keypads",
            "guides": "Guides",
        },
        "intros": {
            "industries": "Find the right voting solution for your organisation, meeting or event.",
            "solutions": "Compare software and methods for elections, formal votes and live polling.",
            "products": "Get to know the Reply® voting keypads and compare the models.",
            "guides": "Plan your vote with checklists, decision guides and practical know-how.",
        },
        "home_entries": [
            ("industries", "Industries", None),
            ("solutions", "Solutions", None),
            ("products", "Keypads", None),
            ("guides", "Guides", None),
            ("glossary", "Glossary", "Voting and audience response terms explained."),
            ("faq", "FAQ", "Answers to common questions about voting systems and keypads."),
        ],
        "required": ("faq", "glossary", "about-reply-systems"),
        "about": ("about-reply-systems", "About Reply Systems"),
        "home_title": "Knowledge base",
        "home_intro": "How do you run a reliable vote that fits your meeting or event? "
                      "Here you will find solutions, keypads and practical guides for your planning.",
        "home_seo": {
            "_yoast_wpseo_title": "Knowledge base: voting systems and audience response | Reply Systems",
            "_yoast_wpseo_metadesc": "Industries, voting software, Reply® keypads and practical guides: "
                                     "everything you need to plan electronic voting for your meeting or event.",
            "_yoast_wpseo_focuskw": "electronic voting system",
        },
        "section_seo_suffix": " | Reply Systems Knowledge",
        "crumb_label": "Breadcrumb",
        "back_section": "Back to section overview",
        "back_home": "Back to knowledge base",
        "marker": "<!-- replysystems:generated-navigation:v1 -->",
    },
}

ALTERNATE_META = "_iw_alternate_url"

SITE = None
CONTENT_ROOT = None
PARENT_TITLES = {}
SECTION_INTROS = {}
GENERATED_MARKER = ""
BASE_URL = ""
API_URL = ""
auth = ""


def select_site(name):
    global SITE, CONTENT_ROOT, PARENT_TITLES, SECTION_INTROS, GENERATED_MARKER
    SITE = SITES[name]
    CONTENT_ROOT = REPO_ROOT / SITE["content"]
    PARENT_TITLES = SITE["sections"]
    SECTION_INTROS = SITE["intros"]
    GENERATED_MARKER = SITE["marker"]


def configure():
    global BASE_URL, API_URL, auth
    BASE_URL = os.environ["WP_URL"].rstrip("/")
    parsed = urllib.parse.urlsplit(BASE_URL)
    if parsed.scheme != "https" or not parsed.netloc or parsed.query or parsed.fragment:
        raise RuntimeError("WP_URL muss eine HTTPS-Basisadresse sein.")
    expected = urllib.parse.urlsplit(SITE["base_url"]).netloc
    if parsed.netloc != expected:
        raise RuntimeError(
            f"WP_URL ({parsed.netloc}) passt nicht zur gewählten Seite ({expected}). "
            "Bitte Secrets und --site prüfen."
        )
    API_URL = f"{BASE_URL}/wp-json/wp/v2/{SITE['rest_base']}"
    auth = base64.b64encode(
        f"{os.environ['WP_USER']}:{os.environ['WP_APP_PASSWORD']}".encode("utf-8")
    ).decode("ascii")

# --------------------------------------------------
# WordPress REST API
# --------------------------------------------------

def api(method, path="", data=None, params=None):
    url = API_URL + path

    if params:
        url += "?" + urllib.parse.urlencode(params)

    headers = {
        "Authorization": f"Basic {auth}",
        "Accept": "application/json",
    }

    body = None

    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(
        url,
        data=body,
        headers=headers,
        method=method,
    )

    # Nur Leseabfragen mit temporärer Serverantwort wiederholen.
    # POST niemals automatisch wiederholen: Die Speicherung könnte erfolgt sein.
    delays = (2, 5, 10)
    attempts = len(delays) + 1 if method == "GET" else 1
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                raw = response.read()
                status = response.status
                content_type = response.headers.get("Content-Type", "unbekannt")
                server = response.headers.get("Server", "unbekannt")
            if status == 202:
                if method == "GET" and attempt < len(delays):
                    delay = delays[attempt]
                    print(f"Leseabfrage: HTTP 202; erneuter Versuch in {delay} Sekunden.", flush=True)
                    time.sleep(delay)
                    continue
                raise RuntimeError(
                    f"REST-Abfrage abgewiesen oder zurückgestellt: {method} {url}; "
                    f"HTTP {status}; Content-Type: {content_type}; Server: {server}; "
                    f"Antwortlänge: {len(raw)} Bytes. "
                    "Bitte Hosting-/Sicherheitsprotokoll für diese Anfrage prüfen. "
                    "Authentifizierte REST-Zugriffe aus GitHub Actions müssen "
                    "ohne Browser-Challenge möglich sein. "
                    "Schreibabfragen werden nicht automatisch wiederholt."
                )
            if status not in (200, 201):
                raise RuntimeError(f"Unerwarteter REST-Status: {method} {url}; HTTP {status}.")
            try:
                return json.loads(raw)
            except (ValueError, UnicodeDecodeError) as error:
                raise RuntimeError(
                    f"WordPress liefert kein gültiges JSON: {method} {url}; "
                    f"HTTP {status}; Content-Type: {content_type}; Server: {server}; "
                    f"Antwortlänge: {len(raw)} Bytes. "
                    "Bitte Hosting-/Sicherheitsprotokoll prüfen."
                ) from error
        except urllib.error.HTTPError as error:
            details = error.read().decode("utf-8", errors="replace")
            if method == "GET" and error.code in (429, 502, 503, 504) and attempt < len(delays):
                delay = delays[attempt]
                print(f"Leseabfrage: HTTP {error.code}; erneuter Versuch in {delay} Sekunden.", flush=True)
                time.sleep(delay)
                continue
            if error.code == 404 and "rest_no_route" in details:
                raise RuntimeError(
                    f"REST-Route fehlt: {url}. Ist der Beitragstyp '{SITE['rest_base']}' "
                    "angelegt und mit show_in_rest freigegeben?"
                ) from error
            raise RuntimeError(f"WordPress API HTTP {error.code}: {details}") from error

# --------------------------------------------------
# Vorhandene Artikel suchen
# --------------------------------------------------

def find_article(slug, parent=0):
    params = {
        "slug": slug,
        "status": "draft,publish,future,private,pending",
        "per_page": 100,
        "context": "edit",
    }
    if SITE["polylang"]:
        # Polylang filtert sonst nach der Standardsprache.
        params["lang"] = SITE["polylang"]
    results = api("GET", params=params)

    if not isinstance(results, list) or any(not isinstance(item, dict) for item in results):
        raise RuntimeError(f"Unerwartete WordPress-Suchantwort für '{slug}'.")

    matches = [
        item
        for item in results
        if item.get("parent", 0) == parent
    ]

    if len(matches) > 1:
        raise RuntimeError(
            f"Mehrere Artikel gefunden: {slug}"
        )

    return matches[0] if matches else None

# --------------------------------------------------
# Artikel aktualisieren; neue Artikel ausschließlich als Entwurf erstellen
# --------------------------------------------------

def language_fields():
    return {"pll_lang": SITE["polylang"]} if SITE["polylang"] else {}


def upsert_article(slug, parent, title, content):
    existing = find_article(slug, parent)

    if existing:
        existing = api("GET", f"/{existing['id']}", params={"context": "edit"})
        if existing.get("parent", 0) != parent or existing.get("slug") != slug:
            raise RuntimeError(f"Artikelzuordnung geändert: {slug}")
        verify_identity(existing, slug, parent)
        original_status = existing["status"]

        result = api(
            "POST",
            f"/{existing['id']}",
            {
                "title": title,
                "content": content,
                **language_fields(),
            },
        )

        verify_identity(result, slug, parent, original_status)
        print(f"Artikel aktualisiert ({original_status}): {slug}")
        return result

    result = api(
        "POST",
        data={
            "slug": slug,
            "parent": parent,
            "title": title,
            "content": content,
            "status": "draft",
            **language_fields(),
        },
    )

    verify_identity(result, slug, parent, "draft")
    print(f"Entwurf erstellt: {slug}")
    return result

# --------------------------------------------------
# Markdown mit YAML-Frontmatter lesen
# --------------------------------------------------

def read_markdown(source):
    text = source.read_text(encoding="utf-8")
    metadata = {}

    if text.startswith("---\n"):
        parts = text.split("\n---\n", 1)

        if len(parts) != 2:
            raise RuntimeError(
                "YAML-Frontmatter ist nicht abgeschlossen."
            )

        metadata = yaml.safe_load(parts[0][4:]) or {}
        text = parts[1]

    return metadata, text

# --------------------------------------------------
# Interne Markdown-Links umwandeln
# --------------------------------------------------

def convert_links(text, source):
    def replace(match):
        label, target = match.groups()
        parsed = urllib.parse.urlsplit(target)
        if parsed.scheme or parsed.netloc or parsed.path.startswith("/"):
            return match.group(0)
        if not parsed.path.endswith(".md"):
            return match.group(0)
        resolved = (source.parent / urllib.parse.unquote(parsed.path)).resolve()
        try:
            relative = resolved.relative_to(CONTENT_ROOT.resolve())
        except ValueError:
            raise RuntimeError(f"Interner Link außerhalb {SITE['content']}: {source}: {target}")
        if not resolved.is_file():
            raise RuntimeError(f"Internes Linkziel fehlt: {source}: {target}")
        slug = relative.with_suffix("").as_posix()
        url = f"{BASE_URL}/{SITE['path']}/{slug}/"
        if parsed.query:
            url += "?" + parsed.query
        if parsed.fragment:
            url += "#" + parsed.fragment
        return f"[{label}]({url})"

    return re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)", replace, text)


# --------------------------------------------------
# Sprachverweise (hreflang) zwischen infowhyse.com und replysystems.com
# --------------------------------------------------

def alternate_map():
    """Ordnet jedem Artikel der gewählten Seite die URL der anderssprachigen Fassung zu.

    Quelle ist das Feld translation_of in den englischen Artikeln
    (relativer Pfad auf den deutschen Artikel).
    """
    en_root = REPO_ROOT / SITES["replysystems"]["content"]
    de_root = REPO_ROOT / SITES["infowhyse"]["content"]
    mapping = {}
    for source in sorted(en_root.rglob("*.md")):
        metadata, _ = read_markdown(source)
        target = metadata.get("translation_of")
        if not target:
            continue
        de_file = (source.parent / target).resolve()
        if not de_file.is_file():
            raise RuntimeError(f"translation_of zeigt ins Leere: {source}: {target}")
        en_path = source.relative_to(en_root).with_suffix("").as_posix()
        de_path = de_file.relative_to(de_root.resolve()).with_suffix("").as_posix()
        en_url = f"{SITES['replysystems']['base_url']}/{SITES['replysystems']['path']}/{en_path}/"
        de_url = f"{SITES['infowhyse']['base_url']}/{SITES['infowhyse']['path']}/{de_path}/"
        if SITE is SITES["replysystems"]:
            mapping[en_path] = de_url
        else:
            if de_path in mapping:
                raise RuntimeError(f"Mehrere englische Fassungen für {de_path}")
            mapping[de_path] = en_url
    return mapping


# --------------------------------------------------
# Yoast SEO aus YAML-Metadaten übernehmen
# --------------------------------------------------

def yoast_values(metadata):
    if not isinstance(metadata, dict):
        raise RuntimeError("YAML-Frontmatter muss eine Zuordnung sein.")

    for field in ("title", "description"):
        value = metadata.get(field)
        if not isinstance(value, str) or not value.strip():
            raise RuntimeError(f"YAML-Feld '{field}' muss ein nicht leerer Text sein.")

    keywords = metadata.get("keywords")
    if (
        not isinstance(keywords, list)
        or not keywords
        or not isinstance(keywords[0], str)
        or not keywords[0].strip()
    ):
        raise RuntimeError(
            "YAML-Feld 'keywords' muss eine Liste mit einem nicht leeren "
            "ersten Text-Element sein."
        )

    return {
        "_yoast_wpseo_title": metadata["title"],
        "_yoast_wpseo_metadesc": metadata["description"],
        "_yoast_wpseo_focuskw": keywords[0],
    }


def update_yoast_fields(article_id, expected_values, expected_status):
    print("\nÜbernehme SEO-Metadaten aus YAML ...")

    # Den beim Inhaltsimport bestätigten Status vor dem SEO-Schreiben prüfen.
    current = api("GET", f"/{article_id}", params={"context": "edit"})
    if current.get("status") != expected_status or expected_status not in ("draft", "publish"):
        raise RuntimeError("SEO-Import abgebrochen: Artikelstatus geändert oder nicht freigegeben.")

    # Nur Metadaten aktualisieren. Der Artikelstatus bleibt unverändert.
    api(
        "POST",
        f"/{article_id}",
        {
            "meta": expected_values,
        },
    )

    # Gespeicherte Werte erneut aus WordPress lesen.
    saved = api(
        "GET",
        f"/{article_id}",
        params={
            "context": "edit",
        },
    )

    if saved.get("status") != expected_status:
        raise RuntimeError(
            "Sicherheitsprüfung fehlgeschlagen: "
            "Artikelstatus wurde unerwartet geändert."
        )

    meta = saved.get("meta", {})

    for field, expected in expected_values.items():
        actual = meta.get(field)

        if actual != expected:
            hint = ""
            if field == ALTERNATE_META:
                hint = " (Plugin iw-knowledge-hreflang.php installiert?)"
            raise RuntimeError(
                f"Metafeld wurde nicht korrekt "
                f"gespeichert: {field}{hint}. "
                f"Erwartet: {expected!r}, "
                f"erhalten: {actual!r}"
            )

        print(f"Erfolgreich gespeichert: {field}")

    if SITE["polylang"] and saved.get("pll_lang") != SITE["polylang"]:
        raise RuntimeError(
            f"Sprache nicht gesetzt (erwartet {SITE['polylang']!r}, erhalten {saved.get('pll_lang')!r}). "
            "Ist das Plugin rs-knowledge-base.php installiert und Polylang aktiv?"
        )

    print(f"\nAlle {len(expected_values)} Metafelder gespeichert und überprüft.")

# --------------------------------------------------
# Hauptprogramm
# --------------------------------------------------

def verify_identity(article, slug, parent, expected_status=None):
    if (article.get("status") not in ("draft", "publish")
            or (expected_status is not None and article.get("status") != expected_status)
            or article.get("slug") != slug
            or article.get("parent", 0) != parent):
        raise RuntimeError(f"Artikelstatus oder Artikelzuordnung unerwartet: {slug}")


def prepare_articles():
    sources = sorted(CONTENT_ROOT.rglob("*.md"))
    if not sources:
        raise RuntimeError(f"Keine Artikel gefunden: {CONTENT_ROOT}")
    alternates = alternate_map() if SITE["alternates"] else {}
    articles = []
    errors = []
    for source in sources:
        try:
            relative = source.relative_to(CONTENT_ROOT).with_suffix("")
            if len(relative.parts) > 2:
                raise RuntimeError("Mehr als eine Ordnerebene wird nicht unterstützt.")
            section = relative.parts[0] if len(relative.parts) == 2 else None
            if section is not None and section not in PARENT_TITLES:
                raise RuntimeError(f"Unbekannter Ordner: {section}")
            if section is None and relative.name in {*PARENT_TITLES, "start"}:
                raise RuntimeError("Artikel kollidiert mit einem Bereichs-Slug.")
            metadata, content = read_markdown(source)
            seo = yoast_values(metadata)
            if metadata.get("lang") != SITE["lang"]:
                raise RuntimeError(f"Erwartet lang: {SITE['lang']}.")
            path = relative.as_posix()
            if path in alternates:
                seo[ALTERNATE_META] = alternates[path]
            html = markdown.markdown(convert_links(content, source),
                                     extensions=["extra", "sane_lists"])
            articles.append({"path": path, "slug": relative.name,
                             "section": section, "title": metadata["title"],
                             "content": html, "meta": seo,
                             "description": metadata["description"]})
        except (RuntimeError, ValueError, yaml.YAMLError) as error:
            errors.append(f"{source.relative_to(REPO_ROOT)}: {error}")
    if errors:
        raise RuntimeError("Vorprüfung fehlgeschlagen:\n" + "\n".join(errors))
    return articles


def knowledge_url(path):
    return f"{BASE_URL}/{SITE['path']}/{path}/"


def link(path, label):
    return (f'<a href="{html_lib.escape(knowledge_url(path), quote=True)}">'
            f'{html_lib.escape(label)}</a>')


def navigation_content(articles):
    """Übersichten aus denselben Quelldaten wie die Artikel erzeugen."""
    by_path = {article["path"]: article for article in articles}
    for required in SITE["required"]:
        if required not in by_path:
            raise RuntimeError(f"Navigation benötigt den Artikel: {required}")
    home_label = SITE["home_title"]
    crumb_label = html_lib.escape(SITE["crumb_label"], quote=True)
    sections = {}
    for section in PARENT_TITLES:
        children = sorted((a for a in articles if a["section"] == section),
                          key=lambda a: a["title"].casefold())
        if not children:
            raise RuntimeError(f"Bereich ohne Artikel: {section}")
        items = "\n".join(
            f'<li><h2>{link(a["path"], a["title"])}</h2>'
            f'<p>{html_lib.escape(a["description"])}</p></li>' for a in children
        )
        sections[section] = (
            GENERATED_MARKER + f'<nav aria-label="{crumb_label}">'
            + link("start", home_label) + ' / '
            + html_lib.escape(PARENT_TITLES[section]) + '</nav>'
            + f'<p>{html_lib.escape(SECTION_INTROS[section])}</p><ul>{items}</ul>'
        )
    entries = [
        (path, title, description or SECTION_INTROS[path])
        for path, title, description in SITE["home_entries"]
    ]
    cards = "".join(
        '<li style="border:1px solid #ddd;border-radius:8px;padding:1.25rem;">'
        f'<h2>{link(path, title)}</h2><p>{html_lib.escape(description)}</p></li>'
        for path, title, description in entries
    )
    about_path, about_label = SITE["about"]
    home = (GENERATED_MARKER
            + f'<p>{html_lib.escape(SITE["home_intro"])}</p>'
            + '<ul style="list-style:none;padding:0;display:grid;'
            'grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:1rem;">'
            + cards + '</ul><p>' + link(about_path, about_label) + '</p>')
    for article in articles:
        section = article["section"]
        crumbs = link("start", home_label)
        if section:
            crumbs += " / " + link(section, PARENT_TITLES[section])
        article["content"] = (
            f'<nav aria-label="{crumb_label}">' + crumbs + ' / '
            + html_lib.escape(article["title"]) + '</nav>' + article["content"]
            + '<p>' + (link(section, SITE["back_section"]) if section
                       else link("start", SITE["back_home"])) + '</p>'
        )
    return home, sections


KEEP_MANUAL = False


def check_generated_target(existing, slug):
    """True, wenn die Seite von Hand gepflegt ist und (mit --keep-manual) unverändert bleiben soll."""
    if not existing:
        return False
    verify_identity(existing, slug, 0)
    content = existing.get("content", {}).get("raw")
    if not isinstance(content, str):
        raise RuntimeError(f"Bereichsinhalt nicht lesbar: {slug}")
    if content.strip() and GENERATED_MARKER not in content:
        if KEEP_MANUAL:
            return True
        raise RuntimeError(
            f"'{slug}' enthält manuell gepflegte Inhalte. "
            "Automatisches Überschreiben abgebrochen. "
            "Mit --keep-manual bleibt die Seite unverändert und nur die Artikel werden aktualisiert."
        )
    return False


def preflight(articles):
    """Alle betroffenen vorhandenen Artikel vor dem ersten POST prüfen."""
    start = find_article("start", 0)
    if check_generated_target(start, "start"):
        print("Startseite: von Hand gepflegt, bleibt unverändert")
    else:
        print("Startseite: " + ("aktualisieren" if start else "neu"))
    parents = {}
    for section in sorted({a["section"] for a in articles if a["section"]}):
        existing = find_article(section, 0)
        manual = check_generated_target(existing, section)
        parents[section] = existing
        print(f"Bereich {section}: " + ("von Hand gepflegt, bleibt unverändert" if manual
              else existing["status"] + " vorhanden" if existing else "neu"))
    for article in articles:
        section = article["section"]
        parent = parents.get(section) if section else None
        existing = (find_article(article["slug"], parent["id"] if parent else 0)
                    if not section or parent else None)
        if existing:
            verify_identity(existing, article["slug"], parent["id"] if parent else 0)
        print(("AKTUALISIEREN " if existing else "NEU ") + article["path"])
    return parents


def main():
    parser = argparse.ArgumentParser(description="Wissensartikel aktualisieren; Status bewahren, neue Inhalte als Entwurf.")
    parser.add_argument("--site", choices=sorted(SITES), default="infowhyse",
                        help="Zielseite (Standard: infowhyse)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="Artikel schreiben und SEO prüfen; bestehende Veröffentlichung bewahren")
    mode.add_argument("--dry-run", action="store_true", help="Nur prüfen (Standard)")
    mode.add_argument("--local", action="store_true", help="Nur lokale Vorprüfung, ohne WordPress-Zugriff")
    parser.add_argument("--keep-manual", action="store_true",
                        help="Von Hand gestaltete Start- und Bereichsseiten nicht überschreiben, nur Artikel aktualisieren")
    args = parser.parse_args()
    global KEEP_MANUAL
    KEEP_MANUAL = args.keep_manual
    select_site(args.site)
    if args.local:
        global BASE_URL
        BASE_URL = SITE["base_url"]
        articles = prepare_articles()
        navigation_content(articles)
        with_alt = sum(1 for a in articles if ALTERNATE_META in a["meta"])
        print(f"Lokal geprüft ({args.site}): {len(articles)} Artikel, "
              f"{with_alt} mit Sprachverweis. Kein WordPress-Zugriff.")
        return
    configure()
    articles = prepare_articles()
    print(f"Lokal geprüft ({args.site}): {len(articles)} Artikel in {SITE['content']}.")
    home_content, section_contents = navigation_content(articles)
    parents = preflight(articles)
    if not args.apply:
        print("Prüfmodus abgeschlossen. Keine Änderungen an WordPress.")
        return
    # Vorhandene URLs und Parent-Zuordnungen bleiben erhalten.
    if check_generated_target(find_article("start", 0), "start"):
        print("Startseite übersprungen (von Hand gepflegt).")
    else:
        home = upsert_article("start", 0, SITE["home_title"], home_content)
        update_yoast_fields(home["id"], SITE["home_seo"], home["status"])
    parent_ids = {}
    for section in parents:
        current = find_article(section, 0)
        if check_generated_target(current, section):
            parent_ids[section] = current["id"]
            print(f"Bereich {section} übersprungen (von Hand gepflegt).")
            continue
        saved = upsert_article(section, 0, PARENT_TITLES[section], section_contents[section])
        parent_ids[section] = saved["id"]
        update_yoast_fields(saved["id"], {
            "_yoast_wpseo_title": PARENT_TITLES[section] + SITE["section_seo_suffix"],
            "_yoast_wpseo_metadesc": SECTION_INTROS[section],
            "_yoast_wpseo_focuskw": PARENT_TITLES[section],
        }, saved["status"])
    for article in articles:
        parent_id = parent_ids.get(article["section"], 0)
        if parent_id:
            parent = api("GET", f"/{parent_id}", params={"context": "edit"})
            verify_identity(parent, article["section"], 0)
        saved = upsert_article(article["slug"], parent_id,
                             article["title"], article["content"])
        update_yoast_fields(saved["id"], article["meta"], saved["status"])
        persisted = api("GET", f"/{saved['id']}", params={"context": "edit"})
        verify_identity(persisted, article["slug"], parent_id, saved["status"])
        print(f"Geprüft: {knowledge_url(article['path'])} (ID {saved['id']})")
    print(f"Import erfolgreich ({args.site}): {len(articles)} Artikel, {len(parents)} Bereiche "
          "und Startseite geprüft; vorhandener Status bewahrt, neue Inhalte als Entwurf.")
    print("Menüziel:", knowledge_url("start"))


if __name__ == "__main__":
    main()
