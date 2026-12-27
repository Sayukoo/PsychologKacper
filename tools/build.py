#!/usr/bin/env python3
"""Generator podstron treściowych psychologkacper.pl.

Uruchomienie (z katalogu głównego repozytorium):

    python tools/build.py

Czyta fragmenty z tools/content/*.html (nagłówek <!--META {json} --> + treść HTML)
i zapisuje gotowe strony w katalogu głównym oraz w poradnik/. Przy okazji
odświeża sitemap.xml, llms.txt, hub poradnika, listę filmów w materialy.html
(z tools/content/filmy.json) i polecane artykuły na stronie głównej. Bez zależności zewnętrznych.

Strony pisane ręcznie (index, testy, kontakt, materialy) nie są nadpisywane —
ich nawigację i stopkę utrzymuje się osobno.
"""
from __future__ import annotations

import html
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = Path(__file__).resolve().parent / "content"
SITE = "https://psychologkacper.pl"

# --- Fakty o praktyce: jedno źródło prawdy dla szablonu, llms.txt i schemy ---
PHONE_DISPLAY = "572 450 606"
PHONE_TEL = "+48572450606"
EMAIL = "kackul17@gmail.com"
CALENDLY = "https://calendly.com/kacperkulesza/15min"
LINKEDIN = "https://www.linkedin.com/in/konstruktywizm/"
TIKTOK = "https://www.tiktok.com/@psycholog.kacper"
PRICE_SESSION = "150"
PERSON_ID = f"{SITE}/#kacper"
ORG_ID = f"{SITE}/#psychologist"
WEBSITE_ID = f"{SITE}/#website"

MONTHS = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca",
          "sierpnia", "września", "października", "listopada", "grudnia"]

# Strony pisane ręcznie — trafiają do sitemap.xml i llms.txt.
STATIC_PAGES = [
    {"url": "", "title": "Strona główna", "desc": "Oferta, cennik, FAQ i rezerwacja bezpłatnej 15-minutowej rozmowy wstępnej."},
    {"url": "testy.html", "title": "Testy psychologiczne online", "desc": "Cztery bezpłatne kwestionariusze samooceny: ASRS (ADHD), GAD-7 (lęk), PHQ-9 (depresja), WHO-5 (dobrostan). Wynik od razu, nic nie jest zapisywane."},
    {"url": "materialy.html", "title": "Darmowe materiały i narzędzia", "desc": "Krótkie filmy o psychologii z TikToka i narzędzie do nauki przed obroną."},
    {"url": "kontakt.html", "title": "Kontakt", "desc": "Telefon, e-mail i formularz kontaktowy."},
]

SECTIONS = {
    "service": {"label": "Oferta", "crumb": None},
    "problem": {"label": "W czym pomagam", "crumb": ("W czym pomagam", "index.html#w-czym-pomagam")},
    "test": {"label": "Testy psychologiczne", "crumb": ("Testy psychologiczne", "testy.html")},
    "article": {"label": "Poradnik", "crumb": ("Poradnik", "poradnik/")},
}

# Grupy artykułów w poradniku: klucz z pola "group", nazwa, kolejność. Kolor kart: css/sections.css (.is-…).
GROUPS = [
    ("relacje", "Relacje"),
    ("mysli", "Myśli i emocje"),
    ("adhd", "ADHD"),
    ("psycholog", "Psycholog i konsultacja"),
]

ASSET_VERSION = "6.0"  # podbij po zmianie CSS/JS (także w css/style.css i stronach pisanych ręcznie)
PLUS = ('<svg class="faq-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" aria-hidden="true"><path d="M12 5v14"></path><path d="M5 12h14"></path></svg>')


ICON_PLAY = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
             '<path d="M8 5.2v13.6a1 1 0 0 0 1.5.86l11-6.8a1 1 0 0 0 0-1.72l-11-6.8A1 1 0 0 0 8 5.2z"></path></svg>')

LOGO = '<span class="brand-logo" aria-hidden="true">KK</span><span>Kacper Kulesza <span class="brand-role">psycholog</span></span>'

BACK_TO_TOP = """  <button class="back-to-top" type="button" aria-label="Wróć na górę strony">
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5"></path><path d="M5 12l7-7 7 7"></path></svg>
  </button>"""


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def strip_tags(text: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", text))).strip()


def pl_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def load_pages() -> list[dict]:
    pages = []
    for path in sorted(CONTENT.glob("*.html")):
        raw = path.read_text(encoding="utf-8")
        match = re.match(r"\s*<!--META\s*(\{.*?\})\s*-->\s*(.*)", raw, re.S)
        if not match:
            sys.exit(f"Brak nagłówka <!--META {{...}} --> w {path.name}")
        meta = json.loads(match.group(1))
        meta["body"] = match.group(2).strip()
        meta["source"] = path.name
        required = ["slug", "type", "title", "description", "h1", "lead", "card", "updated"]
        if meta.get("type") == "article":
            required += ["group", "cardDesc"]
        for key in required:
            if key not in meta:
                sys.exit(f"{path.name}: brak pola „{key}”")
        if meta["type"] not in SECTIONS:
            sys.exit(f"{path.name}: nieznany typ „{meta['type']}”")
        meta.setdefault("published", meta["updated"])
        meta.setdefault("order", 50)
        pages.append(meta)
    pages.sort(key=lambda p: (p["order"], p["slug"]))
    return pages


def load_films() -> list[dict]:
    return json.loads((CONTENT / "filmy.json").read_text(encoding="utf-8"))


FILMS = {film["id"]: film for group in load_films() for film in group["films"]}


def film_url(film: dict) -> str:
    return f'{TIKTOK}/{film["kind"]}/{film["id"]}'


def film_date(film: dict) -> str:
    """Starsze bity ID posta na TikToku to czas publikacji (UTC)."""
    return datetime.fromtimestamp(int(film["id"]) >> 32, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")


def page_films(page: dict) -> list[dict]:
    for film_id in page.get("films", []):
        if film_id not in FILMS:
            sys.exit(f'{page["source"]}: filmu {film_id} nie ma w tools/content/filmy.json')
    return [FILMS[i] for i in page.get("films", [])]


def page_image(page: dict) -> str:
    """Okładka artykułu, jeśli jest w images/poradnik/, w przeciwnym razie wspólna grafika."""
    name = f'images/poradnik/{Path(page["slug"]).stem}.jpg'
    return f"{SITE}/{name}" if (ROOT / name).exists() else f"{SITE}/images/og-image.png"


def depth_prefix(slug: str) -> str:
    return "../" * slug.count("/")


_REL_LINK = re.compile(r'(href|src)="(?!https?:|mailto:|tel:|#|/|\.\./)([^"]+)"')


def localize(fragment: str, r: str) -> str:
    """Treści piszemy z linkami względem katalogu głównego; tu dostają prefiks dla podkatalogów."""
    return _REL_LINK.sub(lambda m: f'{m.group(1)}="{r}{m.group(2)}"', fragment) if r else fragment


def by_type(pages: list[dict], kind: str) -> list[dict]:
    return [p for p in pages if p["type"] == kind]


# --------------------------------------------------------------------------
# Wspólne fragmenty: nagłówek, stopka
# --------------------------------------------------------------------------

def nav_items(r: str) -> list[tuple[str, str, str]]:
    """(etykieta desktop, etykieta mobile, href)"""
    return [
        ("O mnie", "O mnie", f"{r}index.html#o-mnie"),
        ("W czym pomagam", "W czym pomagam", f"{r}index.html#w-czym-pomagam"),
        ("Cennik", "Cennik", f"{r}index.html#cennik"),
        ("Testy", "Testy psychologiczne", f"{r}testy.html"),
        ("Poradnik", "Poradnik", f"{r}poradnik/"),
        ("Materiały", "Darmowe materiały", f"{r}materialy.html"),
        ("Kontakt", "Kontakt", f"{r}kontakt.html"),
    ]


def header_html(r: str, active: str) -> str:
    desktop = "\n".join(
        f'        <a href="{href}" class="nav-link{" active" if label == active else ""}">{label}</a>'
        for label, _, href in nav_items(r)
    )
    mobile_links = [("Strona główna", "Strona główna", f"{r}index.html")] + nav_items(r)
    mobile_links.insert(-1, ("FAQ", "Częste pytania (FAQ)", f"{r}index.html#faq"))
    mobile = "\n".join(
        f'      <a href="{href}" class="mobile-nav-link{" active" if label == active else ""}">{mlabel}</a>'
        for label, mlabel, href in mobile_links
    )
    return f"""  <a href="#main-content" class="skip-link">Przejdź do treści</a>

  <header class="site-header">
    <div class="nav-shell">
      <a href="{r}index.html" class="brand-link">{LOGO}</a>
      <nav class="nav-links" aria-label="Główna nawigacja">
{desktop}
      </nav>
      <a href="{r}index.html#kontakt" class="btn-cta desktop-nav-cta">Umów 15 minut</a>
      <button id="mobile-menu-btn" class="mobile-menu-btn" aria-label="Otwórz menu" aria-expanded="false">
        <span class="hamburger-line"></span>
        <span class="hamburger-line"></span>
        <span class="hamburger-line"></span>
      </button>
    </div>
  </header>

  <div id="mobile-backdrop" class="mobile-backdrop"></div>

  <div id="mobile-drawer" class="mobile-drawer">
    <div class="mobile-drawer-header">
      <span class="brand-link">{LOGO}</span>
      <button id="mobile-drawer-close" class="mobile-drawer-close" aria-label="Zamknij menu">✕</button>
    </div>

    <nav class="mobile-nav-links" aria-label="Nawigacja mobilna">
{mobile}
    </nav>

    <a href="{r}index.html#kontakt" class="btn-cta btn-block">Umów bezpłatne 15 minut</a>

    <div class="mobile-drawer-contact">
      <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>
      <a href="mailto:{EMAIL}">{EMAIL}</a>
    </div>
  </div>
"""


def featured(pages: list[dict]) -> list[dict]:
    """Artykuły polecane na stronie głównej i w stopce: pole "featured" = kolejność."""
    return sorted((p for p in by_type(pages, "article") if p.get("featured")), key=lambda p: p["featured"])


def foot_sitemap_html(pages: list[dict], r: str) -> str:
    def col(title: str, links: list[tuple[str, str]]) -> str:
        items = "\n".join(f'            <li><a href="{href}">{esc(label)}</a></li>' for label, href in links)
        return f"        <div>\n          <h3>{title}</h3>\n          <ul>\n{items}\n          </ul>\n        </div>"

    service = [(p["card"], f'{r}{p["slug"]}') for p in by_type(pages, "service")]
    service += [("Cennik", f"{r}index.html#cennik"), ("Umów bezpłatne 15 minut", f"{r}index.html#kontakt"), ("Kontakt", f"{r}kontakt.html")]
    problems = [(p["card"], f'{r}{p["slug"]}') for p in by_type(pages, "problem")]
    tests = [("Wszystkie testy", f"{r}testy.html")] + [(p["card"], f'{r}{p["slug"]}') for p in by_type(pages, "test")]
    articles = [(p["card"], f'{r}{p["slug"]}') for p in featured(pages)]
    articles.append(("Wszystkie artykuły", f"{r}poradnik/"))
    return (
        '      <!-- foot-sitemap:start (generowane przez tools/build.py) -->\n'
        '      <nav class="foot-sitemap" aria-label="Mapa strony">\n'
        + "\n".join([col("Konsultacje", service), col("W czym pomagam", problems), col("Testy", tests), col("Poradnik", articles)])
        + "\n      </nav>\n      <!-- foot-sitemap:end -->"
    )


def footer_html(pages: list[dict], r: str, films: bool = False) -> str:
    films_js = f'  <script src="{r}js/films.js?v={ASSET_VERSION}"></script>\n' if films else ""
    return f"""  <footer class="site-footer">
    <div class="container">
{foot_sitemap_html(pages, r)}
      <div class="foot-grid">
        <strong>Kacper Kulesza, psycholog</strong>
        <div class="foot-contact-links">
          <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>
          <a href="mailto:{EMAIL}">{EMAIL}</a>
          <a href="{TIKTOK}" target="_blank" rel="me noopener">TikTok</a>
          <a href="{r}index.html#privacy-toggle-btn">Polityka prywatności</a>
        </div>
        <span>© 2026 Kacper Kulesza</span>
      </div>
    </div>
  </footer>

{BACK_TO_TOP}

  <script src="{r}js/main.js?v={ASSET_VERSION}"></script>
{films_js}"""


def head_html(*, title: str, description: str, canonical: str, r: str, og_type: str, graph: list[dict],
              extra_meta: str = "", image: str = f"{SITE}/images/og-image.png") -> str:
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    return f"""<!DOCTYPE html>
<html lang="pl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{canonical}">
  <meta name="author" content="Kacper Kulesza">
{extra_meta}
  <link rel="icon" type="image/svg+xml" href="{r}favicon.svg">
  <link rel="apple-touch-icon" href="{r}favicon.svg">
  <meta name="theme-color" content="#1C86EE">

  <meta property="og:type" content="{og_type}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:site_name" content="Kacper Kulesza – Psycholog">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="{image}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:locale" content="pl_PL">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{image}">

  <script type="application/ld+json">
{ld}
  </script>

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap">
  <link rel="stylesheet" href="{r}css/style.css?v={ASSET_VERSION}">
</head>
"""


# --------------------------------------------------------------------------
# Schema.org
# --------------------------------------------------------------------------

def person_ref() -> dict:
    return {"@type": "Person", "@id": PERSON_ID, "name": "Kacper Kulesza", "jobTitle": "Psycholog", "url": f"{SITE}/"}


def org_ref() -> dict:
    return {"@type": "ProfessionalService", "@id": ORG_ID, "name": "Kacper Kulesza – Psycholog", "url": f"{SITE}/"}


def breadcrumb_ld(trail: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": url}
            for i, (name, url) in enumerate(trail, start=1)
        ],
    }


def faq_ld(url: str, faq: list[list[str]]) -> dict:
    return {
        "@type": "FAQPage",
        "@id": f"{url}#faq",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}}
            for q, a in faq
        ],
    }


def page_graph(page: dict, url: str, trail: list[tuple[str, str]]) -> list[dict]:
    webpage = {
        "@type": "WebPage",
        "@id": url,
        "url": url,
        "name": page["title"],
        "description": page["description"],
        "inLanguage": "pl-PL",
        "isPartOf": {"@type": "WebSite", "@id": WEBSITE_ID},
        "datePublished": page["published"],
        "dateModified": page["updated"],
        "author": person_ref(),
    }
    graph: list[dict] = [webpage, breadcrumb_ld(trail)]
    kind = page["type"]
    if kind == "service":
        graph.append({
            "@type": "Service",
            "@id": f"{url}#service",
            "name": page["h1"],
            "serviceType": "Konsultacja psychologiczna online",
            "description": strip_tags(page["lead"]),
            "url": url,
            "provider": org_ref(),
            "areaServed": {"@type": "Country", "name": "Polska"},
            "availableChannel": {"@type": "ServiceChannel", "serviceUrl": CALENDLY, "name": "Wideorozmowa online"},
            "offers": [
                {"@type": "Offer", "name": "Rozmowa wstępna (15 minut)", "price": "0", "priceCurrency": "PLN"},
                {"@type": "Offer", "name": "Konsultacja psychologiczna (60 minut)", "price": PRICE_SESSION, "priceCurrency": "PLN"},
            ],
        })
    elif kind == "problem":
        graph.append({
            "@type": "Service",
            "@id": f"{url}#service",
            "name": f'Konsultacja psychologiczna online: {page["card"].lower()}',
            "serviceType": "Konsultacja psychologiczna online",
            "description": strip_tags(page["lead"]),
            "url": url,
            "provider": org_ref(),
            "areaServed": {"@type": "Country", "name": "Polska"},
            "offers": {"@type": "Offer", "name": "Konsultacja psychologiczna (60 minut)", "price": PRICE_SESSION, "priceCurrency": "PLN"},
        })
    elif kind == "article":
        graph.append({
            "@type": "Article",
            "@id": f"{url}#article",
            "headline": page["h1"],
            "description": page["description"],
            "inLanguage": "pl-PL",
            "datePublished": page["published"],
            "dateModified": page["updated"],
            "author": person_ref(),
            "publisher": org_ref(),
            "image": page_image(page),
            "mainEntityOfPage": {"@id": url},
        })
        films = [f for f in page_films(page) if f["kind"] == "video"]
        if films:
            film = films[0]
            graph.append({
                "@type": "VideoObject",
                "@id": f"{url}#film",
                "name": film["title"],
                "description": film["desc"] or page["description"],
                "uploadDate": film_date(film),
                "thumbnailUrl": page_image(page),
                "embedUrl": f'https://www.tiktok.com/player/v1/{film["id"]}',
                "url": film_url(film),
                "inLanguage": "pl-PL",
                "author": person_ref(),
            })
    if page.get("faq"):
        graph.append(faq_ld(url, page["faq"]))
    return graph


# --------------------------------------------------------------------------
# Elementy strony
# --------------------------------------------------------------------------

def faq_html(faq: list[list[str]]) -> str:
    items = "\n".join(
        f"""        <div class="faq-item">
          <button class="faq-question-btn" aria-expanded="false">
            <span class="faq-question-text">{esc(q)}</span>
            {PLUS}
          </button>
          <div class="faq-answer">
            <div class="faq-answer-inner">
              <p>{a}</p>
            </div>
          </div>
        </div>"""
        for q, a in faq
    )
    return f"""      <section class="article-faq" id="faq">
        <h2>Częste pytania</h2>
        <div class="faq-list">
{items}
        </div>
      </section>
"""


def rows_html(pages: list[dict], r: str) -> str:
    """Lista linków w wierszach: tytuł po lewej, opis po prawej."""
    rows = []
    for page in pages:
        desc = f'<span class="row-desc">{esc(page["cardDesc"])}</span>' if page.get("cardDesc") else ""
        rows.append(f'          <li><a href="{r}{page["slug"]}" class="row-link">'
                    f'<span class="row-title">{esc(page["card"])}</span>{desc}</a></li>')
    return '        <ul class="row-list">\n' + "\n".join(rows) + "\n        </ul>"


def post_card_html(page: dict, r: str) -> str:
    films = page_films(page)
    kind = "Artykuł"
    if films:
        kind = ICON_PLAY + ("Film i artykuł" if films[0]["kind"] == "video" else "Karuzela i artykuł")
    return (f'        <li><a href="{r}{page["slug"]}" class="post-card is-{page["group"]}">'
            f'<span class="post-title">{esc(page["card"])}</span>'
            f'<span class="post-desc">{esc(page["cardDesc"])}</span>'
            f'<span class="post-kind">{kind}</span></a></li>')


def post_grid_html(pages: list[dict], r: str, lead: bool = False) -> str:
    return f'      <ul class="post-grid{" is-lead" if lead else ""}">\n' + "\n".join(post_card_html(p, r) for p in pages) + "\n      </ul>"


def film_poster_html(film: dict) -> str:
    """Okładka: film odtwarza się na stronie po kliknięciu, karuzela otwiera się w TikToku."""
    video = film["kind"] == "video"
    attrs = f'data-film="{film["id"]}" data-title="{esc(film["title"])}"' if video else 'target="_blank" rel="noopener"'
    action = f"{ICON_PLAY}Odtwórz film" if video else "Zobacz karuzelę w TikToku"
    return (f'<div class="film-player">\n'
            f'            <a class="film-poster" href="{film_url(film)}" {attrs}>\n'
            f'              <span class="film-poster-title">{esc(film["title"])}</span>\n'
            f'              <span class="film-poster-action">{action}</span>\n'
            f'            </a>\n'
            f'          </div>')


def article_aside_html(page: dict, r: str) -> str:
    films = page_films(page)
    poster = ""
    if films:
        note = ('\n          <p class="film-note">Film wczytuje się z TikToka dopiero po kliknięciu.</p>'
                if films[0]["kind"] == "video" else "")
        poster = f"          {film_poster_html(films[0])}{note}\n"
    title, text = page.get("book", ["Chcesz o tym pogadać?", "Pierwsze 15 minut online jest bezpłatne. Sprawdzimy, czy mogę pomóc."])
    return f"""        <aside class="article-aside" aria-label="Film i rezerwacja" data-films>
{poster}          <div class="book-card">
            <h2>{esc(title)}</h2>
            <p>{esc(text)}</p>
            <a href="{r}index.html#kontakt" class="btn-cta">Umów bezpłatne 15 minut</a>
          </div>
        </aside>
"""


def more_films_html(page: dict) -> str:
    films = page_films(page)[1:]
    if not films:
        return ""
    items = "\n".join(
        f'          <li><a class="film-link" href="{film_url(f)}" target="_blank" rel="noopener"><span class="film-title">{esc(f["title"])}</span>'
        + (f'<span class="film-desc">{esc(f["desc"])}</span>' if f["desc"] else "") + "</a></li>"
        for f in films
    )
    return f"""      <section class="related">
        <h2>Więcej na ten temat na TikToku</h2>
        <ul class="film-list" style="margin-top: 20px;">
{items}
        </ul>
      </section>
"""


def related_html(page: dict, pages: list[dict], r: str) -> str:
    index = {p["slug"]: p for p in pages}
    picked = []
    for slug in page.get("related", []):
        if slug not in index:
            sys.exit(f'{page["source"]}: powiązana strona „{slug}” nie istnieje')
        picked.append(index[slug])
    if not picked:
        return ""
    return f"""      <section class="related">
        <h2>Zobacz też</h2>
{rows_html(picked, r)}
      </section>
"""


def cta_band_html(page: dict, r: str) -> str:
    if page["type"] == "test":
        return f"""      <section class="cta-band">
        <div>
          <h2>Chcesz omówić wynik?</h2>
          <p>Bezpłatne 15 minut rozmowy online. Sprawdzimy, czy konsultacja ma w Twojej sytuacji sens.</p>
        </div>
        <a href="{r}index.html#kontakt" class="btn-cta">Umów bezpłatne 15 minut</a>
      </section>
"""
    return f"""      <section class="cta-band">
        <div>
          <h2>Zacznij od bezpłatnych 15 minut</h2>
          <p>Krótka rozmowa online, bez zobowiązań. Pełna konsultacja trwa 60 minut i kosztuje {PRICE_SESSION} zł.</p>
        </div>
        <a href="{r}index.html#kontakt" class="btn-cta">Wybierz termin</a>
      </section>
"""


def author_html(r: str) -> str:
    return f"""      <aside class="author-box" aria-label="O autorze">
        <img src="{r}images/kacper-760.webp" width="76" height="76" alt="Kacper Kulesza – psycholog" loading="lazy" decoding="async">
        <div>
          <strong>Kacper Kulesza, psycholog</strong>
          <p>Absolwent psychologii na Uniwersytecie SWPS. Prowadzi konsultacje psychologiczne online, korzystając z podejścia jednosesyjnego i technik poznawczo-behawioralnych (CBT). <a href="{r}index.html#o-mnie">Więcej o mnie</a></p>
        </div>
      </aside>
      <div class="crisis-note">
        <p><strong>W kryzysie nie czekaj na wizytę.</strong> Jeśli masz myśli samobójcze albo czujesz, że nie jesteś bezpieczny, zadzwoń: <strong>112</strong> (numer alarmowy), <strong>116 123</strong> (telefon zaufania dla dorosłych) lub <strong>800 70 2222</strong> (całodobowe centrum wsparcia). Ta strona ma charakter edukacyjny i nie zastępuje diagnozy ani leczenia.</p>
      </div>
"""


def render_article(page: dict, pages: list[dict], r: str, breadcrumbs: str, meta_line: str, faq: str) -> str:
    """Artykuł poradnika: tekst, a obok film i zapis na rozmowę."""
    return f"""
  <main id="main-content" class="article-main">

    <article class="container">
      <nav class="breadcrumbs" aria-label="Okruszki">{breadcrumbs}</nav>
      <div class="article-layout">
        <div class="article-body">
      <h1>{esc(page["h1"])}</h1>
      <p class="article-meta">{meta_line}</p>
      <div class="answer-box">
        <p>{page["lead"]}</p>
      </div>
        </div>
{article_aside_html(page, r)}
        <div class="article-body article-rest">
      <div class="prose">
{page["body"]}
      </div>

{faq}{cta_band_html(page, r)}{more_films_html(page)}{related_html(page, pages, r)}{author_html(r)}        </div>
      </div>
    </article>
  </main>

"""


def render_page(page: dict, pages: list[dict]) -> str:
    slug = page["slug"]
    r = depth_prefix(slug)
    url = f"{SITE}/{slug}"
    section = SECTIONS[page["type"]]
    page = dict(page, body=localize(page["body"], r), lead=localize(page["lead"], r),
                faq=[[q, localize(a, r)] for q, a in page.get("faq", [])])

    trail = [("Strona główna", f"{SITE}/")]
    crumbs = [f'<a href="{r}index.html">Strona główna</a>']
    if section["crumb"]:
        label, href = section["crumb"]
        trail.append((label, f"{SITE}/{href}"))
        crumbs.append(f'<a href="{r}{href}">{label}</a>')
    trail.append((page["card"], url))
    crumbs.append(f'<span aria-current="page">{esc(page["card"])}</span>')
    breadcrumbs = ' <span aria-hidden="true">›</span> '.join(crumbs)

    is_article = page["type"] == "article"
    extra_meta = ""
    if is_article:
        extra_meta = (f'  <meta property="article:published_time" content="{page["published"]}">\n'
                      f'  <meta property="article:modified_time" content="{page["updated"]}">\n'
                      f'  <meta property="article:author" content="Kacper Kulesza">')

    facts = ""
    if page.get("facts"):
        facts = '      <div class="fact-grid">\n' + "\n".join(
            f'        <div class="fact-item"><span class="fact-label">{esc(k)}</span><span class="fact-value">{esc(v)}</span></div>'
            for k, v in page["facts"]
        ) + "\n      </div>\n"

    cta_top = ""
    if page.get("testKey"):
        cta_top = f"""      <div class="article-cta-row">
        <a href="{r}testy.html#{page['testKey']}" class="btn-cta">Rozpocznij test</a>
        <a href="{r}testy.html" class="btn-outline">Wszystkie testy</a>
      </div>
"""
    elif page["type"] in ("service", "problem"):
        second = (f'<a href="{r}konsultacja-psychologiczna-online.html" class="btn-outline">Jak wygląda konsultacja</a>'
                  if page["type"] == "problem" else f'<a href="{r}kontakt.html" class="btn-outline">Napisz lub zadzwoń</a>')
        cta_top = f"""      <div class="article-cta-row">
        <a href="{r}index.html#kontakt" class="btn-cta">Umów bezpłatne 15 minut</a>
        {second}
      </div>
"""

    active = {"article": "Poradnik", "test": "Testy", "problem": "W czym pomagam", "service": ""}[page["type"]]
    faq = faq_html(page["faq"]) if page.get("faq") else ""
    meta_line = (f'<a href="{r}index.html#o-mnie">Kacper Kulesza</a>, psycholog · '
                 f'aktualizacja: <time datetime="{page["updated"]}">{pl_date(page["updated"])}</time>')

    return (
        head_html(title=page["title"], description=page["description"], canonical=url, r=r,
                  og_type="article" if is_article else "website", graph=page_graph(page, url, trail),
                  extra_meta=extra_meta, image=page_image(page) if is_article else f"{SITE}/images/og-image.png")
        + '<body style="min-height: 100vh; display: flex; flex-direction: column;">\n\n'
        + header_html(r, active)
        + (render_article(page, pages, r, breadcrumbs, meta_line, faq) if is_article else f"""
  <main id="main-content" class="article-main">

    <article class="container article-container">
      <nav class="breadcrumbs" aria-label="Okruszki">{breadcrumbs}</nav>
      <h1>{esc(page["h1"])}</h1>
      <p class="article-meta">{meta_line}</p>
      <div class="answer-box">
        <p>{page["lead"]}</p>
      </div>
{facts}{cta_top}
      <div class="prose">
{page["body"]}
      </div>

{faq}{cta_band_html(page, r)}{related_html(page, pages, r)}{author_html(r)}    </article>
  </main>

""")
        + footer_html(pages, r, films=bool(page.get("films")))
        + "</body>\n</html>\n"
    )


def render_hub(pages: list[dict]) -> str:
    r = "../"
    url = f"{SITE}/poradnik/"
    articles = by_type(pages, "article")
    title = "Poradnik psychologiczny – konkretne odpowiedzi | Kacper Kulesza"
    description = ("Krótkie artykuły psychologa: do kogo iść z problemem, jak wygląda konsultacja online, "
                   "jak zatrzymać natłok myśli. Oparte na badaniach, bez ogólników.")
    updated = max(p["updated"] for p in articles)
    graph = [
        {
            "@type": "CollectionPage", "@id": url, "url": url, "name": title, "description": description,
            "inLanguage": "pl-PL", "isPartOf": {"@type": "WebSite", "@id": WEBSITE_ID}, "dateModified": updated,
            "author": person_ref(),
            "hasPart": [{"@type": "Article", "headline": p["h1"], "url": f'{SITE}/{p["slug"]}'} for p in articles],
        },
        breadcrumb_ld([("Strona główna", f"{SITE}/"), ("Poradnik", url)]),
    ]
    groups = "\n".join(
        f"""      <section class="hub-group" id="{key}">
        <h2>{name}</h2>
{post_grid_html([p for p in articles if p["group"] == key], r)}
      </section>"""
        for key, name in GROUPS
    )
    return (
        head_html(title=title, description=description, canonical=url, r=r, og_type="website", graph=graph)
        + '<body style="min-height: 100vh; display: flex; flex-direction: column;">\n\n'
        + header_html(r, "Poradnik")
        + f"""
  <main id="main-content" class="article-main">

    <div class="container">
      <nav class="breadcrumbs" aria-label="Okruszki"><a href="{r}index.html">Strona główna</a> <span aria-hidden="true">›</span> <span aria-current="page">Poradnik</span></nav>
      <h1>Poradnik psychologiczny</h1>
      <p style="margin-top: 16px; max-width: 62ch;">Krótkie odpowiedzi na konkretne pytania. Część rozwija moje filmy z TikToka. Każdy artykuł zaczyna się od konkretu i podaje źródła.</p>

{groups}

      <section class="related">
        <h2>W czym pomagam</h2>
{rows_html(by_type(pages, "problem"), r)}
      </section>

{cta_band_html({"type": "article"}, r)}    </div>
  </main>

"""
        + footer_html(pages, r)
        + "</body>\n</html>\n"
    )


# --------------------------------------------------------------------------
# sitemap.xml, llms.txt
# --------------------------------------------------------------------------

def write_sitemap(pages: list[dict], today: str) -> None:
    entries = [(f"{SITE}/{p['url']}", today) for p in STATIC_PAGES]
    entries.append((f"{SITE}/poradnik/", max(p["updated"] for p in by_type(pages, "article"))))
    entries += [(f'{SITE}/{p["slug"]}', p["updated"]) for p in pages]
    body = "\n".join(f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{mod}</lastmod>\n  </url>" for loc, mod in entries)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "\n</urlset>\n",
        encoding="utf-8", newline="\n")


def write_llms(pages: list[dict]) -> None:
    def links(kind: str) -> str:
        return "\n".join(f'- [{p["card"]}]({SITE}/{p["slug"]}): {strip_tags(p["description"])}' for p in by_type(pages, kind))

    static = "\n".join(f'- [{p["title"]}]({SITE}/{p["url"]}): {p["desc"]}' for p in STATIC_PAGES)
    text = f"""# Kacper Kulesza – psycholog (konsultacje online)

> Kacper Kulesza jest psychologiem (dyplom z psychologii, Uniwersytet SWPS). Prowadzi konsultacje
> psychologiczne online dla osób z całej Polski. Jedna konsultacja trwa 60 minut, kosztuje {PRICE_SESSION} zł
> i dotyczy jednego konkretnego problemu; kończy się planem działania. Pierwsza rozmowa wstępna
> (15 minut) jest bezpłatna. To konsultacje psychologiczne, nie psychoterapia.

## Najważniejsze fakty
- Forma: wyłącznie online (wideorozmowa, link bez instalowania programów i zakładania konta)
- Rozmowa wstępna: 15 minut, 0 zł, bez zobowiązań
- Konsultacja psychologiczna: 60 minut, {PRICE_SESSION} zł
- Faktura: na życzenie
- Metody: podejście jednosesyjne oraz techniki poznawczo-behawioralne (CBT)
- Typowe tematy: natłok myśli i zamartwianie się, trudna decyzja, wypalenie zawodowe,
  konflikt w pracy lub w relacji, poczucie utknięcia
- Czego nie obejmuje: wieloletniej psychoterapii, leczenia uzależnień, diagnozy psychiatrycznej,
  leków ani zwolnień lekarskich
- Poufność: rozmowy objęte tajemnicą zawodową psychologa
- Język konsultacji: polski

## Kontakt i rezerwacja
- Rezerwacja terminu: {CALENDLY}
- Telefon: {PHONE_DISPLAY} (+48)
- E-mail: {EMAIL}
- Odpowiedź w ciągu 24 godzin w dni robocze
- Strona: {SITE}/
- TikTok: {TIKTOK}
- LinkedIn: {LINKEDIN}

## Oferta
{links("service")}

## W czym pomagam
{links("problem")}

## Bezpłatne testy psychologiczne
{links("test")}

## Poradnik
{links("article")}

## Pozostałe strony
{static}

## Uwaga
Testy na stronie są narzędziami przesiewowymi i nie stawiają diagnozy. W sytuacji zagrożenia życia:
112, 116 123 (telefon zaufania dla dorosłych), 800 70 2222 (całodobowe centrum wsparcia).
"""
    (ROOT / "llms.txt").write_text(text, encoding="utf-8", newline="\n")


def patch_block(name: str, marker: str, block: str) -> None:
    """Podmienia fragment między <!-- marker:start --> i <!-- marker:end --> w stronie pisanej ręcznie."""
    path = ROOT / name
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read()
    pattern = re.compile(rf"([ \t]*<!-- {marker}:start[^>]*-->).*?([ \t]*<!-- {marker}:end -->)", re.S)
    if not pattern.search(text):
        sys.exit(f"{name}: brak znaczników {marker}:start / {marker}:end")
    eol = "\r\n" if "\r\n" in text else "\n"
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(pattern.sub(lambda m: m[1] + ("\n" + block + "\n").replace("\n", eol) + m[2], text, count=1))


def film_groups_html(pages: list[dict]) -> str:
    """Lista wszystkich filmów do materialy.html, z linkiem do artykułu, jeśli jakiś z filmu powstał."""
    article_for = {}
    for page in by_type(pages, "article"):
        for film_id in page.get("films", []):
            article_for.setdefault(film_id, page)
    out = []
    for group in load_films():
        items = []
        for film in group["films"]:
            attrs = f'data-film="{film["id"]}"' if film["kind"] == "video" else 'target="_blank" rel="noopener"'
            desc = f'<span class="film-desc">{esc(film["desc"])}</span>' if film["desc"] else ""
            page = article_for.get(film["id"])
            article = f'<a class="film-article text-link" href="{page["slug"]}">Artykuł: {esc(page["card"])}</a>' if page else ""
            items.append(f'                <li><a class="film-link" href="{film_url(film)}" {attrs}>'
                         f'<span class="film-title">{esc(film["title"])}</span>{desc}</a>{article}</li>')
        out.append(f'            <div class="film-group">\n              <h3>{esc(group["group"])}</h3>\n'
                   f'              <ul class="film-list">\n' + "\n".join(items) + "\n              </ul>\n            </div>")
    return "\n".join(out)


def patch_static_footers(pages: list[dict]) -> None:
    """Odświeża mapę linków w stopkach stron pisanych ręcznie (między znacznikami)."""
    block = foot_sitemap_html(pages, "")
    pattern = re.compile(r"[ \t]*<!-- foot-sitemap:start.*?<!-- foot-sitemap:end -->", re.S)
    for name in ("index.html", "testy.html", "kontakt.html", "materialy.html"):
        path = ROOT / name
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        if pattern.search(text):
            # Zachowaj końce linii pliku (CRLF w kopii roboczej na Windows).
            eol = "\r\n" if "\r\n" in text else "\n"
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(pattern.sub(lambda _: block.replace("\n", eol), text, count=1))


def main() -> None:
    pages = load_pages()
    today = date.today().isoformat()
    for page in pages:
        out = ROOT / page["slug"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_page(page, pages), encoding="utf-8", newline="\n")
    (ROOT / "poradnik").mkdir(exist_ok=True)
    (ROOT / "poradnik" / "index.html").write_text(render_hub(pages), encoding="utf-8", newline="\n")
    write_sitemap(pages, today)
    write_llms(pages)
    patch_static_footers(pages)
    patch_block("materialy.html", "filmy", film_groups_html(pages))
    patch_block("index.html", "artykuly", post_grid_html(featured(pages), "", lead=True))
    print(f"Zbudowano {len(pages)} podstron + hub poradnika, sitemap.xml, llms.txt")


if __name__ == "__main__":
    main()
