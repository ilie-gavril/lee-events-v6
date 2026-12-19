"""Generate static event pages from event-content JSON and shared homepage markup."""
import argparse
from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://lee-events.ro/"
CITIES = json.loads((ROOT / "event-content/cities.json").read_text(encoding="utf-8"))
HOME = (ROOT / "index.html").read_text(encoding="utf-8")
CONTENT = (ROOT / "content.js").read_text(encoding="utf-8")


def fragment(start, end):
    return HOME[HOME.index(start):HOME.index(end, HOME.index(start)) + len(end)]


def nested(markup):
    return re.sub(r'(href="#|(?:src|srcset)="assets/|(?<=\s)assets/|href="dj-[a-z-]+/)', prefix_path, markup)


def prefix_path(match):
    value = match.group()
    if value.startswith("href="):
        return value.replace('href="', 'href="../')
    return value.replace("assets/", "../assets/", 1)


def attrs(data):
    return " ".join(f'{key}="{escape(str(value), quote=True)}"' for key, value in data.items())


def image(item, *, hero=False):
    data = {"src": "../" + item["image"], "width": item["width"], "height": item["height"], "alt": item["alt"]}
    if item.get("variants"):
        data["srcset"] = ", ".join(f"../{path} {width}w" for width, path in item["variants"].items())
        data["sizes"] = "auto, (max-width: 720px) 46vw, (max-width: 980px) 32vw, 380px"
    elif item.get("small"):
        data["srcset"] = f'../{item["small"]} 480w, ../{item["image"]} 960w'
        data["sizes"] = "(max-width: 720px) calc(100vw - 48px), 540px"
    if hero and item.get("sizes"):
        data["sizes"] = item["sizes"]
    data.update({"class": "event-hero-image", "fetchpriority": "high"} if hero else {"loading": "lazy", "decoding": "async"})
    return f"<img {attrs(data)}>"


def gallery(data):
    media = data["gallery"]
    markup = nested(fragment('<section class="section gallery"', "</section>"))
    # Keep the existing filter, dialog and Instagram embed markup.
    markup = markup.replace('aria-labelledby="gallery-title"', attrs({
        "aria-labelledby": "gallery-title",
        "data-gallery-ids": " ".join(item["id"] for item in media),
        "data-gallery-asset-prefix": "../",
    }), 1)
    markup = re.sub(r'<h2 class="section-heading" id="gallery-title">.*?</h2>',
                    f'<h2 class="section-heading" id="gallery-title">{escape(data["galleryTitle"])}</h2>', markup, count=1, flags=re.S)
    markup = markup.replace("Momente reale. Emoții autentice. Descoperă atmosfera evenimentelor, dincolo de cuvinte.",
                            escape(data["galleryLead"]))
    markup = markup.replace('<div class="gallery-filters"', '<div class="gallery-filters" hidden')
    if data.get("galleryPreviewRows"):
        markup = markup.replace('id="gallery-grid"', f'id="gallery-grid" data-preview-rows="{int(data["galleryPreviewRows"])}"', 1)
    if not media:
        message = escape(data["galleryEmpty"])
        return markup.replace('<p class="gallery-empty" role="status" hidden></p>',
                              f'<p class="gallery-empty" role="status">{message}</p>')
    if all(item.get("type") == "video" or not item["url"].startswith("../") for item in media):
        markup = markup.replace('aria-pressed="true"', 'aria-pressed="false"', 1)
        markup = markup.replace('data-gallery-filter="video" aria-pressed="false"', 'data-gallery-filter="video" aria-pressed="true"')
    def fallback(item):
        link = {"href": item["url"]}
        if item.get("type"):
            link.update({"data-media-id": item["id"], "data-type": item["type"]})
            if item.get("duration"):
                link["data-duration"] = item["duration"]
        return f'<a {attrs(link)}>{image(item)}<span>{escape(item["title"])}</span></a>'

    cards = "\n".join(fallback(item) for item in media)
    return markup.replace('<div class="gallery-grid"', f'<div class="event-gallery-fallback">\n{cards}\n</div>\n<div hidden class="gallery-grid"', 1)


def reviews(data):
    if not data["publishReviews"]:
        return ""
    available = json.loads(CONTENT.split("/* reviews-data:start */", 1)[1].split("/* reviews-data:end */", 1)[0])
    priority = data.get("reviewPriority")
    if priority:
        items = sorted(available, key=lambda x: priority.index(x["id"]) if x["id"] in priority else len(priority))
    else:
        items = [item for item in available if item["eventType"].casefold() == data["reviewType"].casefold()]
        if not items:
            items = [item for item in available if item["id"] in data.get("generalReviewIds", [])]
    if not items:
        return ""
    markup = re.search(r'<section class="section reviews".*?(?=\s*<section class="section faq)', HOME, re.S)
    if not markup:
        raise ValueError("Shared reviews section unavailable")
    mode = ' data-review-priority' if priority else ""
    template = nested(markup[0])
    ids = escape(" ".join(item["id"] for item in items))
    cards = "\n".join(
        f'<article class="review-card"><blockquote><p>{escape(item["review"])}</p></blockquote>'
        f'<cite>{escape(item["author"])}</cite><p class="review-meta">{escape(item["eventType"])}</p></article>'
        for item in items
    )
    return re.sub(r'<!-- reviews-fallback:start -->.*?<!-- reviews-fallback:end -->', lambda _: cards,
                  template.replace('id="recenzii"', f'id="recenzii" data-review-ids="{ids}"{mode}', 1), flags=re.S)


LANGUAGE = "ro-RO"
CITY_IDS = {
    "Iași": "municipiul-iasi", "Pașcani": "municipiul-pascani",
    "Târgu Frumos": "orasul-targu-frumos", "Roman": "municipiul-roman",
    "Bacău": "municipiul-bacau", "Botoșani": "municipiul-botosani",
    "Vaslui": "municipiul-vaslui", "Suceava": "municipiul-suceava",
}


def ref(key):
    return {"@id": SITE + "#" + key}


def service_node(slug, data):
    return {
        "@type": "Service", **ref(data["serviceId"]), "url": f"{SITE}{slug}/",
        "name": data["serviceName"], "serviceType": data["serviceType"],
        "description": data["serviceDescription"], "provider": ref("lee-events"),
        "areaServed": [ref(CITY_IDS[city]) for city in CITIES],
    }


def homepage_schema(categories):
    # The homepage owns the global entities. Only replace managed graph fields.
    match = re.search(r'<script type="application/ld\+json">\n(.*?)\n    </script>', HOME, re.S)
    document = json.loads(match[1])
    graph = document["@graph"]
    nodes = {item["@id"]: item for item in graph}
    nodes[SITE + "#website"]["inLanguage"] = LANGUAGE
    page = nodes[SITE + "#webpage"]
    page["inLanguage"] = LANGUAGE
    page["primaryImageOfPage"] = ref("dj-lee-la-pupitru")
    for slug, data in categories.items():
        if "serviceName" in data:
            service = service_node(slug, data)
            nodes[service["@id"]].update(service)
    for city in CITIES:
        node = {"@type": "City", **ref(CITY_IDS[city]), "name": city}
        if node["@id"] not in nodes:
            graph.append(node)
            nodes[node["@id"]] = node
        else:
            nodes[node["@id"]].update(node)
    raw = json.dumps(document, ensure_ascii=False, indent=2).replace("<", "\\u003c")
    block = "\n".join("        " + line for line in raw.splitlines())
    return HOME[:match.start(1)] + block + HOME[match.end(1):], nodes


def schema(data, url, photo, nodes):
    def minimal(key, *fields):
        source = nodes[SITE + "#" + key]
        return {field: source[field] for field in ("@type", "@id", "name", *fields)}

    page = {
        "@type": ["WebPage", "FAQPage"], "@id": url + "#webpage",
        "url": url, "name": data["heading"], "description": data["description"],
        "inLanguage": LANGUAGE, "isPartOf": ref("website"), "about": ref(data["serviceId"]),
        "breadcrumb": {"@id": url + "#breadcrumb"}, "mentions": ref("dj-lee"),
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a.replace("{cities}", ", ".join(CITIES))}}
                       for q, a in faq_items(data)],
    }
    if photo:
        page["primaryImageOfPage"] = {"@type": "ImageObject", "url": SITE + photo["image"],
                                      "width": photo["width"], "height": photo["height"]}
    service = {**nodes[page["about"]["@id"]], "mainEntityOfPage": {"@id": page["@id"]}}
    shared = [
        minimal("lee-events", "url"),
        minimal("dj-lee", "worksFor"),
        minimal("website", "url", "inLanguage", "publisher"),
    ]
    if data.get("liveServiceId"):
        service["isRelatedTo"] = ref(data["liveServiceId"])
        shared.append(minimal(data["liveServiceId"], "provider"))
    shared.extend(nodes[area["@id"]] for area in service["areaServed"])
    if data.get("eventTypes"):
        service["hasOfferCatalog"] = {
            "@type": "OfferCatalog", "@id": url + "#tipuri-evenimente",
            "name": data["eventSection"][0].capitalize(),
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {
                    "@type": "Service", "name": "DJ pentru " + name.lower(),
                    "serviceType": name, "description": text, "provider": service["provider"],
                    "url": url + "#tipuri-evenimente",
                }} for _, name, text in data["eventTypes"]
            ],
        }
    crumb = {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Acasă", "item": SITE},
        {"@type": "ListItem", "position": 2, "name": data.get("breadcrumb", data["heading"]), "item": url},
    ]}
    return json.dumps({"@context": "https://schema.org", "@graph": [page, service, crumb, *shared]}, ensure_ascii=False, indent=2).replace("<", "\\u003c")


def section(key, label, title, body, panel=False):
    classes = "section event-panel" if panel else "section"
    return f"""<section class="{classes}" id="{key}" aria-labelledby="{key}-title">
    <div class="shell">
      <span class="eyebrow">{escape(label)}</span>
      <h2 class="section-heading" id="{key}-title">{escape(title)}</h2>
      {body}
    </div>
  </section>"""


def shared(key):
    start, end = (f"<!-- shared:{key}:{part} -->" for part in ("start", "end"))
    if HOME.count(start) != 1 or HOME.count(end) != 1:
        raise ValueError(f"Check shared markers for {key}")
    return HOME.split(start)[1].split(end)[0].strip()


def navigation(data, has_reviews):
    links = [("servicii-eveniment", "Servicii"), ("tipuri-evenimente" if data.get("eventTypes") else "program", data["navProgram"])]
    if data.get("navMusic"):
        links.append(("muzica", data["navMusic"]))
    if data["gallery"] or data.get("galleryEmpty"):
        links.append(("galerie", "Galerie"))
    if data.get("navReviews"):
        if has_reviews:
            links.append(("recenzii", "Recenzii"))
    else:
        links.append(("intrebari-frecvente", "FAQ"))
    items = "".join(f'<a href="#{key}">{escape(label)}</a>' for key, label in links)
    header = nested(shared("header")).replace("../#acasa", "/")
    before, rest = header.split('<nav class="menu"', 1)
    opening, rest = rest.split(">", 1)
    after = re.sub(r'<a class="header-offer"[^>]*>.*?</a>',
                   '<a class="header-offer" href="#contact">Solicită o ofertă</a>',
                   rest.split("</nav>", 1)[1], count=1)
    return f'{before}<nav class="menu"{opening}>{items}</nav>{after}'


def contact_form(data):
    form = shared("contact")
    option = f'value="{escape(data["formType"])}"'
    if form.count(option) != 1:
        raise ValueError(f"Unknown form option {option}")
    return (form.replace(option, option + " checked")
            .replace("Hai să <em>vorbim.</em>", escape(data["ctaTitle"]))
            .replace("Spune-mi câteva detalii despre eveniment și discutăm despre atmosfera pe care ți-o dorești.", escape(data["ctaText"])))


ICONS = {
    "guests": "M13 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M2 21v-2a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v2M17 4a4 4 0 0 1 0 8m1 2a5 5 0 0 1 4 5v2",
    "microphone": "M9 5a3 3 0 0 1 6 0v6a3 3 0 0 1-6 0ZM5 10v1a7 7 0 0 0 14 0v-1M12 18v4m-4 0h8",
    "cake": "M3 21V11q0-2 2-2h14q2 0 2 2v10ZM3 14q3 4 6 0 3 4 6 0 3 4 6 0M7 9V6m5 3V6m5 3V6M7 3V2m5 1V2m5 1V2",
    "play-circle": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM10 8l6 4-6 4Z",
    "arrow-down": "M12 4v16m-7-7 7 7 7-7",
    "audio": "M3 10v4m4-8v12m5-16v20m5-16v12m4-8v4",
    "music": "M9 18V5l12-3v13M9 9l12-3M9 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0M21 15a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
    "award": "M19 9a7 7 0 1 1-14 0 7 7 0 1 1 14 0M8 15l-1 7 5-3 5 3-1-7M9 9l2 2 4-4",
    "location": "M20 10q0 5-8 12Q4 15 4 10a8 8 0 1 1 16 0M15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
}


def service_icon(key):
    if re.fullmatch(r"dual-tone/[a-z-]+", key):
        # Inline SVG inherits the site's color variables.
        return (ROOT / "assets/services" / f"{key}.svg").read_text(encoding="utf-8").strip()
    return f'<img src="../assets/services/{escape(key)}.svg" width="72" height="72" alt="" loading="lazy">'


def icon_svg(key):
    return f'<svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[key]}"/></svg>'


def hero_photo(data, photo):
    if not photo:
        return ""
    return image(data.get("heroBackdrop", photo), hero=True)


def hero_actions(data):
    if data.get("heroActions") == "gallery-services":
        return (f'<a class="btn btn-light" href="#galerie">{icon_svg("play-circle")}Vezi atmosfera</a>'
                f'<a class="btn btn-ghost" href="#servicii-eveniment">Descoperă serviciile{icon_svg("arrow-down")}</a>')
    actions = '<a class="btn btn-light" href="#contact">Solicită o ofertă</a>'
    if data["gallery"] or data.get("galleryEmpty"):
        actions += '<a class="btn btn-ghost" href="#galerie">Vezi atmosfera</a>'
    return actions


def benefit_cards(data):
    cards = "".join(f'<article>{icon_svg(icon)}<h3>{escape(title)}</h3><p>{escape(copy)}</p></article>'
                    for icon, title, copy in data["benefits"])
    return f'<div class="benefits">{cards}</div>'


def faq_answer(answer):
    before, marker, after = answer.partition("{cities}")
    if not marker:
        return f'<p>{escape(answer)}</p>'
    pin = icon_svg("location")
    places = "".join(f'<li>{pin}{escape(city)}</li>' for city in CITIES)
    return (f'<p>{escape(before.strip())}</p><ul class="event-genres faq-cities">{places}</ul>'
            f'<p>{escape(after.removeprefix(".").strip())}</p>')


def faq_items(data):
    faq = data["faq"]
    return [pair for group in faq.values() for pair in group] if isinstance(faq, dict) else faq


def accordion(items, key="event"):
    return "".join(
        f'<details name="event-questions"><summary aria-controls="{key}-answer-{i}" aria-expanded="false">{escape(q)}</summary>'
        f'<div id="{key}-answer-{i}">{faq_answer(a)}</div></details>'
        for i, (q, a) in enumerate(items, 1))


def grouped_faq(data):
    groups = data["faq"]
    if not isinstance(groups, dict):
        return accordion(groups)
    tabs = fragment('<div class="faq-tabs"', '</div>')
    labels = dict(re.findall(r'aria-controls="faq-([a-z-]+)">.*?<span>(.*?)</span>', tabs, re.S))
    for key, label in data.get("faqLabels", {}).items():
        text = escape(label)
        tabs = tabs.replace(f"<span>{labels[key]}</span>", f"<span>{text}</span>", 1)
        labels[key] = text
    if labels.keys() != groups.keys():
        raise ValueError("FAQ categories must match the homepage tabs")
    return tabs + "".join(
        f'<div class="faq-list" id="faq-{key}"><h3 class="faq-group-title">{label}</h3>'
        f'{accordion(groups[key], key)}</div>' for key, label in labels.items())


def fixed_form(data):
    alignment = ' data-scroll-align="start"' if data.get("contactAlign") == "start" else ""
    return section("contact", "Contact", data["ctaTitle"], f"""<p>{escape(data["ctaText"])}</p>
      <form class="contact-form" id="offer-form"{alignment}>
        <label>Numele tău<input name="nume" autocomplete="name" required placeholder="Cum te numești?"></label>
        <label>Tipul evenimentului<input name="tip" readonly value="{escape(data["formType"])}"></label>
        <label>Data evenimentului<input type="date" name="data" required></label>
        <label>Localitatea<input name="localitate" required placeholder="Ex. Iași"></label>
        <label>Numărul de invitați<input type="number" name="invitati" min="1" step="1" required placeholder="Ex. 150"></label>
        <label class="wide">Detalii suplimentare<textarea name="detalii" rows="4" placeholder="{escape(data["detailsPlaceholder"])}"></textarea></label>
        <button class="btn btn-light wide" type="submit">Solicită o ofertă</button>
        <small class="wide">Se va deschide WhatsApp cu mesajul pregătit. Nu trimitem datele către un server.</small>
      </form>""")


def render(slug, data, categories, nodes):
    url = f"{SITE}{slug}/"
    heading = escape(data["heading"])
    photo = data.get("hero") or next((item for item in data["gallery"] if item.get("small")), None)
    review_section = reviews(data)
    header = navigation(data, bool(review_section))
    footer = nested(shared("footer")).replace('href="../#acasa">Înapoi sus', 'href="#main">Înapoi sus')
    related = "".join(f'<a class="btn btn-ghost" href="../{key}/">{escape(item["eyebrow"].split("•")[-1].strip())}</a>'
                      for key, item in categories.items() if key != slug)

    def card_grid(items, note):
        services = "\n".join(
            f'<article class="service-card"><div class="service-icon">{service_icon(icon)}</div>'
            f'<h3>{escape(title)}</h3><p>{escape(text)}</p></article>'
            for icon, title, text in items)
        service_content = f'<div class="service-grid">{services}</div>'
        if note:
            service_content += (
                f'<p style="margin:1.5rem auto 0;text-align:center;color:var(--muted);font-size:.875rem">'
                f'{escape(note)}</p>')
        return service_content

    service_content = card_grid(data["services"], data.get("serviceNote"))

    def timeline_item(title, text, icon=None):
        symbol = (f'<span style="vertical-align:middle;color:var(--accent)">{icon_svg(icon)}</span> '
                  if icon else "")
        return f'<li><h3>{symbol}{escape(title)}</h3><p>{escape(text)}</p></li>'

    timeline = "".join(timeline_item(*step) for step in data.get("timeline", []))
    genres = "".join(f'<li>{escape(name)}</li>' for name in data["genres"])

    def text_section(key, metadata, body, panel=False):
        label, title, *lead = data[metadata]
        if lead:
            body = f'<p class="event-copy">{escape(lead[0])}</p>\n' + body
        return section(key, label, title, body, panel)

    genre_list = f'<ul class="event-genres">{genres}</ul>'
    standard = data.get("layout") == "standard"
    private = bool(data.get("eventTypes"))
    if private:
        cities = "".join(f'<li>{icon_svg("location")}{escape(city)}</li>' for city in CITIES)
        area = text_section("zone", "areaSection", f'<ul class="event-genres faq-cities">{cities}</ul>')
        media = [gallery(data), review_section, area]
        faqs = grouped_faq(data)
        genre_list += f'<p class="timeline-note">{escape(data["musicNote"])}</p>'
    elif standard:
        intro = benefit_cards(data)
        timeline_body = (f'<p class="event-copy">{escape(data["experience"])}</p>'
                         f'<ol class="event-timeline">{timeline}</ol>'
                         f'<p class="timeline-note">{escape(data["timelineNote"])}</p>')
        label, title, lead = data["musicSection"]
        if data.get("musicNote"):
            genre_list += f'<p class="timeline-note" style="margin:16px 0 0">{escape(data["musicNote"])}</p>'
        timeline_body += (
            f'<div class="program-music" id="muzica">'
            f'<span class="eyebrow">{escape(label)}</span>'
            f'<h3>{escape(title)}</h3><p class="event-copy">{escape(lead)}</p>'
            f'{genre_list}</div>'
        )
        media = [gallery(data), review_section]
        faqs = grouped_faq(data)
    else:
        faqs = "".join(f'<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>' for q, a in data["faq"])
        area = text_section("zone", "areaSection", f'<div class="event-copy"><p>{escape(data["area"])}</p></div>')
        media = [gallery(data), review_section, area]
        paragraphs = "".join(f'<p>{escape(text)}</p>' for text in data["experience"])
        intro = f'<div class="event-copy">{paragraphs}</div>'
        timeline_body = f'<ol class="event-timeline">{timeline}</ol>'

    faq_lead = f'<p class="faq-lead">{escape(data["faqLead"])}</p>' if data.get("faqLead") else ""
    sections = [
        "" if private else text_section("experienta", "experienceSection", intro),
        text_section("servicii-eveniment", "serviceSection", service_content, True),
        (text_section("tipuri-evenimente", "eventSection", card_grid(data["eventTypes"], data["eventNote"]))
         if private else text_section("program", "timelineSection", timeline_body)),
        "" if standard and not private else text_section("muzica", "musicSection", genre_list, True),
        section("tehnica", *data["technical"][:2], f'<p class="event-copy">{escape(data["technical"][2])}</p>') if data.get("technical") else "",
        text_section("momente-live", "liveSection", f'<div class="event-copy"><p>{escape(data["live"])}</p></div>') if data.get("liveSection") else "",
        *media,
        section("intrebari-frecvente", data.get("faqEyebrow", "FAQ"), data["faqTitle"], f'{faq_lead}<div class="event-faq event-copy">{faqs}</div>', True),
        fixed_form(data) if standard else contact_form(data),
        "" if private else f'<section class="section related"><div class="shell"><h2>Descoperă și celelalte tipuri de evenimente</h2><div class="event-actions">{related}</div></div></section>',
    ]
    title, description = (escape(data[key]) for key in ("title", "description"))
    social = SITE + photo["image"] if photo else SITE + "assets/og-cover.jpg"
    social_alt = escape(photo["alt"] if photo else "Lee Events")
    social_title = escape(data["socialTitle"]) if private else title
    social_description = escape(data["socialDescription"]) if private else description
    page_style = ""
    extra_meta = '\n  <meta name="robots" content="index, follow">'
    if private:
        cover = data["socialImage"]
        social, social_alt = SITE + cover["image"], escape(cover["alt"])
        extra_meta += (f'\n  <meta property="og:image:width" content="{cover["width"]}">'
                      f'\n  <meta property="og:image:height" content="{cover["height"]}">')
        for font in ("space-grotesk-latin", "space-grotesk-latin-ext", "manrope-latin"):
            extra_meta += f'\n  <link rel="preload" href="../assets/fonts/{font}.woff2" as="font" type="font/woff2" crossorigin fetchpriority="low">'
        page_style = '\n  <link rel="stylesheet" href="private-events.css">'
    breadcrumb = escape(data.get("breadcrumb", data["heading"]))
    hero_heading = heading
    if data.get("heroAccent"):
        accent = escape(data["heroAccent"])
        hero_heading = heading.replace(accent, f'<span class="title-accent">{accent}</span>', 1)
    section_markup = "\n    ".join(filter(None, sections))
    return f"""<!doctype html>
<!-- Generat cu python3 tools/build-event-pages.py. Editează sursa din event-content/. -->
<html lang="{data.get('language', 'ro-RO')}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#090909">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="{url}">
  <link rel="describedby" href="{SITE}llms.txt">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="ro_RO">
  <meta property="og:site_name" content="Lee Events">
  <meta property="og:title" content="{social_title}">
  <meta property="og:description" content="{social_description}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{social}">{extra_meta}
  <meta property="og:image:alt" content="{social_alt}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{social_title}">
  <meta name="twitter:description" content="{social_description}">
  <meta name="twitter:image" content="{social}">
  <meta name="twitter:image:alt" content="{social_alt}">
  <link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="../styles.css">
  <link rel="stylesheet" href="../event-page.css">{page_style}
{'  <script defer src="../content.js"></script>' if data["gallery"] or 'data-review-ids=' in section_markup else ''}
  <script defer src="../script.js"></script>
</head>
<body class="event-page{' event-standard' if standard else ''}">
  <a class="skip" href="#main">Sari la conținut</a>
  {header}
  <main id="main">
    <section class="event-page-hero" aria-labelledby="event-heading">
      <div class="shell">
        <nav class="event-breadcrumb" aria-label="Fir de navigare">
          <ol><li><a href="../">Acasă</a></li><li aria-current="page">{breadcrumb}</li></ol>
        </nav>
        <div class="event-hero-grid">
          <div>
            <span class="eyebrow">{escape(data["eyebrow"])}</span>
            <h1 id="event-heading">{hero_heading}</h1>
            <p class="event-tagline">{escape(data["tagline"])}</p>
            <p>{escape(data["intro"])}</p>
            <div class="event-actions">{hero_actions(data)}</div>
          </div>
          {hero_photo(data, photo)}
        </div>
      </div>
    </section>
    {section_markup}
  </main>
  {footer}
  <script type="application/ld+json">
{schema(data, url, data.get("heroBackdrop", photo), nodes)}
  </script>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify generated pages without writing them")
    parser.add_argument("--page", help="Only generate the specified event slug")
    args = parser.parse_args()
    categories = {}
    for key in ("nunta", "botez", "corporate", "evenimente"):
        slug = f"dj-{key}-iasi"
        source = ROOT / "event-content" / f"{slug}.json"
        data = json.loads(source.read_text(encoding="utf-8"))
        if data.get("published", True):
            categories[slug] = data
    if args.page and args.page not in categories:
        parser.error("Unknown event page")
    homepage, nodes = homepage_schema(categories)
    if homepage != HOME:
        if args.check:
            raise SystemExit("Regenerate index.html")
        (ROOT / "index.html").write_text(homepage, encoding="utf-8")
    for slug, data in categories.items():
        if args.page and slug != args.page:
            continue
        target = ROOT / slug / "index.html"
        html = render(slug, data, categories, nodes)
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != html:
                raise SystemExit(f"Regenerate {target.relative_to(ROOT)}")
        else:
            target.parent.mkdir(exist_ok=True)
            if not target.exists() or target.read_text(encoding="utf-8") != html:
                target.write_text(html, encoding="utf-8")
        print(target.relative_to(ROOT))


if __name__ == "__main__":
    main()
