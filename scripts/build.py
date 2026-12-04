"""Gera HTML estático para preview ou produção, sem dependências externas."""
import argparse
from html import escape as e
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit
from xml.sax.saxutils import escape as xml_escape

from content import ABOUT, ABOUT_MORE, CATEGORIES, FAQ, INTRO, NOTICE, PAGES, PRODUCTS, STEPS
from site_config import GALLERY_ENABLED, INSTAGRAM, LOCATION, NAME, PHOTOS, WHATSAPP

ROOT = Path(__file__).resolve().parents[1]
ICONS = {
    "cake": '<path d="M4 20h16v-8H4zm0-4c3 0 3-2 5-2s2 2 5 2 3-2 6-2M12 12V8m0-2c-2 0-2-2 0-4 2 2 2 4 0 4Z"/>',
    "spark": '<path d="M12 2c0 6 4 10 10 10-6 0-10 4-10 10 0-6-4-10-10-10 6 0 10-4 10-10Zm7 1v4m-2-2h4"/>',
    "sweet": '<path d="M7 8a5.7 5.7 0 1 1 8 8 5.7 5.7 0 0 1-8-8Zm9 0 4-5 1 7-4 1m-9 5-5 4 1-7 3-1"/>',
    "heart": '<path d="M12 20 4 12a5 5 0 0 1 8-6 5 5 0 0 1 8 6Z"/>',
    "leaf": '<path d="M4 19C3 9 10 5 20 4c0 11-5 16-14 14m-3 3 12-11"/>',
    "calendar": '<rect x="4" y="6" width="16" height="15" rx="2"/><path d="M8 3v6m8-6v6M4 11h16m-11 5 2 2 4-4"/>',
}


def icon(name):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


def asset(name, base):
    return f"{base}media/{name}"


def url(slug, base):
    return f"{base}{slug}/" if slug and not slug.endswith(".html") else f"{base}{slug}"


def button(href, label, secondary=False):
    style = "button secondary" if secondary else "button"
    return f'<a class="{style}" href="{e(href)}">{e(label)}</a>'


def order(base, label="Solicitar orçamento", product=None):
    path = url("encomendas", base)
    return button(f"{path}?produto={product}#orcamento" if product else f"{path}#orcamento", label)


def whatsapp():
    return f"https://wa.me/{WHATSAPP}" if WHATSAPP else None


def contact(label="Fale pelo WhatsApp", secondary=False):
    return button(whatsapp(), label, secondary) if whatsapp() else button(INSTAGRAM, "Enviar pelo Instagram", secondary)


def logo(base, hero=False):
    attributes = 'fetchpriority="high" srcset="{0} 384w, {1} 768w, {2} 1280w" sizes="(max-width: 760px) 75vw, 400px"'.format(
        *(asset(name, base) for name in ("logo-384.webp", "logo-768.webp", "logo-original.webp"))
    ) if hero else 'decoding="async"'
    size = 384 if hero else 96
    return f'<img src="{asset(f"logo-{size}.webp", base)}" width="{size}" height="{size}" alt="{NAME}" {attributes}>'


def photo_html(photo, base, high=False):
    source = ",".join(f"{asset(file, base)} {width}w" for file, width in (*photo.variants, (photo.file, photo.width)))
    loading = 'fetchpriority="high"' if high else 'loading="lazy" decoding="async"'
    return f'<img src="{asset(photo.file, base)}" srcset="{source}" sizes="(max-width: 760px) 92vw, 540px" width="{photo.width}" height="{photo.height}" alt="{e(photo.alt)}" {loading}>'


def carousel(photos, base):
    slides = "".join(
        f'<figure data-slide>{photo_html(photo, base, index == 0)}<figcaption><a href="{url(photo.category, base)}">{e(CATEGORIES[photo.category]["card"])}</a></figcaption></figure>'
        for index, photo in enumerate(photos)
    )
    indicators = "".join(f'<button type="button" data-index="{index}" aria-label="Ir para imagem {index + 1}">{index + 1}</button>' for index in range(len(photos)))
    return f'<section class="carousel" aria-label="Seleção de bolos e doces" data-carousel><div class="slides">{slides}</div><div class="carousel-controls" hidden><button type="button" data-prev>Anterior</button><span>{indicators}</span><button type="button" data-next>Próxima</button></div><p class="sr-only" role="status"></p></section>'


def hero_art(base):
    featured = [next((photo for photo in PHOTOS if photo.category == slug), None) for slug in CATEGORIES]
    photos = [photo for photo in featured if photo]
    if len(photos) >= 2:
        return carousel(photos, base)
    return f'<div class="brand-art"><div class="brand-frame">{logo(base, True)}</div><i></i><i></i><i></i></div>'


def notice():
    return f'<p class="notice">{icon("calendar")}<span>{NOTICE}</span></p>'


def cards(base):
    return '<div class="category-grid">' + "".join(
        f'<article class="category-card"><div class="category-art">{icon(item["icon"])}</div><div class="card-copy"><h3>{item["card"]}</h3><p>{item["summary"]}</p><a href="{url(slug, base)}">{item["link"]}</a></div></article>'
        for slug, item in CATEGORIES.items()
    ) + '</div>'


def steps():
    return '<ol class="steps">' + "".join(f'<li><h3>{heading}</h3><p>{body}</p></li>' for heading, body in STEPS) + '</ol>'


def faq(heading):
    items = "".join(f'<details><summary>{question}</summary><p>{answer}</p></details>' for question, answer in FAQ)
    return f'<section class="wrap section reading" id="duvidas"><h2>{heading}</h2><div class="faq">{items}</div></section>'


def home(base, has_gallery):
    benefits = [
        ("heart", "Produção artesanal", "Cuidado em cada etapa do preparo."),
        ("leaf", "Ingredientes selecionados", "Qualidade premium em cada receita."),
        ("spark", "Personalização", "Bolos pensados para a sua comemoração."),
        ("calendar", "Sob encomenda", "Consulte a agenda e planeje seu pedido."),
    ]
    benefit_html = "".join(f'<li>{icon(symbol)}<div><strong>{heading}</strong><p>{body}</p></div></li>' for symbol, heading, body in benefits)
    gallery = gallery_section(base, PHOTOS[:9], home_page=True) if has_gallery else ""
    main_heading, accent = PAGES[""][3].split(" para ", 1)
    return f'''
    <section class="hero"><div class="wrap hero-grid">
      <div class="hero-copy"><p class="eyebrow">Confeitaria artesanal · {LOCATION}</p>
      <h1>{main_heading} <em>para {accent}</em></h1><p class="lead">{INTRO}</p>{notice()}
      <div class="actions">{order(base)}{button("#produtos", "Conheça nossos produtos", True)}</div></div>
      {hero_art(base)}
    </div></section>
    <div class="benefits"><ul class="wrap">{benefit_html}</ul></div>
    <section class="wrap section" id="produtos"><div class="section-intro"><h2>Delícias para cada tipo de celebração</h2><p>Cada festa tem sua história. Conheça nossas opções de bolos e doces artesanais e conte como você imagina sua comemoração.</p></div>{cards(base)}</section>
    <section class="tint"><div class="wrap section split"><div><p class="eyebrow">{NAME}</p><h2>Feito à mão, <em>pensado para celebrar</em></h2></div><div><p>{ABOUT}</p><p>{ABOUT_MORE}</p>{button(url("sobre", base), "Conheça a Dona Vilma Bolos", True)}</div></div></section>
    {gallery}
    <section class="wrap section"><div class="section-intro"><h2>Da sua ideia à nossa confeitaria</h2><p>O envio de uma solicitação não reserva a data.</p></div>{steps()}{order(base, "Planejar minha encomenda")}</section>
    {faq("Antes de encomendar, tire suas dúvidas")}
    {final_cta(base)}'''


def final_cta(base):
    return f'<section class="wrap final-section"><div class="final"><h2>Vamos planejar algo delicioso para a sua festa?</h2><p>Conte um pouco sobre o bolo ou os doces que você deseja encomendar.</p>{order(base, "Solicitar meu orçamento")}<p>Atendimento sob encomenda, mediante disponibilidade de agenda.</p></div></section>'


def crumbs(slug, base):
    return f'<nav class="crumb wrap" aria-label="Você está em"><a href="{base}">Início</a><span aria-hidden="true">/</span><span aria-current="page">{PAGES[slug][0]}</span></nav>'


def intro(slug, base, text, action="", art=""):
    return f'{crumbs(slug, base)}<section class="wrap page-intro { "split" if art else ""}"><div><h1>{PAGES[slug][3]}</h1><p class="lead">{text}</p>{action}</div>{art}</section>'


def category(slug, base, has_gallery):
    item = CATEGORIES[slug]
    category_photos = [photo for photo in PHOTOS if photo.category == slug]
    art = f'<div class="category-art category-photo">{photo_html(category_photos[0], base, True)}</div>' if category_photos else f'<div class="category-art page-art">{icon(item["icon"])}</div>'
    content = ""
    for title, body in item["sections"]:
        details = f"<p>{body}</p>" if isinstance(body, str) else "".join(f"<h3>{heading}</h3><p>{text}</p>" for heading, text in body)
        content += f"<section><h2>{title}</h2>{details}</section>"
    links = "".join(f'<li><a href="{url(other, base)}">{entry["nav"]}</a></li>' for other, entry in CATEGORIES.items() if other != slug)
    if has_gallery:
        links += f'<li><a href="{url("galeria", base)}">Ver galeria</a></li>'
    examples = f'<section><h2>Inspire-se com nossos trabalhos</h2><div class="photo-grid">{ "".join(photo_html(photo, base) for photo in category_photos)}</div></section>' if category_photos else ""
    return intro(slug, base, item["intro"], notice() + order(base, item["cta"], slug), art) + f'<div class="wrap section reading editorial">{content}{examples}<section><h2>Explore também</h2><ul>{links}</ul></section>{order(base, item["cta"], slug)}</div>'


def about(base):
    return intro("sobre", base, "A Dona Vilma Bolos é uma confeitaria artesanal de Caieiras, São Paulo, voltada a celebrar momentos especiais com bolos e doces.", notice(), hero_art(base) if not PHOTOS else f'<div class="brand-art"><div class="brand-frame">{logo(base, True)}</div></div>') + f'''
    <div class="wrap reading section editorial">
    <section><h2>Nosso jeito de fazer confeitaria</h2><p>Valorizamos o preparo artesanal, o cuidado com os detalhes e a escolha de ingredientes de qualidade premium.</p></section>
    <section><h2>Cada encomenda tem sua história</h2><p>{ABOUT_MORE}</p></section>
    <section><h2>Confeitaria feita sob encomenda</h2><p>Consulte a agenda antes de planejar o pedido. Cada encomenda depende de disponibilidade e confirmação pela confeitaria.</p></section>
    <div class="actions">{button(base + "#produtos", "Conheça nossos produtos", True)}{contact("Fale com a confeitaria")}</div></div>'''


def quote_form():
    options = "".join(f'<option value="{slug}">{e(label)}</option>' for slug, label in PRODUCTS.items())
    send = '<button class="button" type="submit">Enviar solicitação pelo WhatsApp</button>' if whatsapp() else f'<a class="button" href="{INSTAGRAM}">Enviar pelo Instagram</a>'
    hint = "Ao continuar, a conversa será aberta no WhatsApp, um serviço externo." if whatsapp() else "Copie a mensagem e cole na conversa do Instagram, um serviço externo."
    return f'''
    <form class="quote" data-quote data-number="{WHATSAPP or ""}" hidden>
      <p class="form-note">A solicitação não reserva a data nem confirma o pedido.</p>
      <div class="fields">
        <label>Produto <select name="produto" required><option value="">Selecione um produto</option>{options}</select></label>
        <label>Nome (opcional)<input name="nome" autocomplete="given-name" maxlength="80"></label>
        <label>Data do evento (opcional)<input name="data" type="date"></label>
        <label>Pessoas ou quantidade (opcional)<input name="quantidade" type="number" inputmode="numeric" min="1" max="100000" step="1"></label>
        <label class="full">Tema e referências (opcional)<textarea name="referencias" rows="3" maxlength="300"></textarea></label>
        <label class="full">Observações (opcional)<textarea name="observacoes" rows="3" maxlength="300" aria-describedby="order-hint"></textarea></label>
      </div>
      <p id="order-hint">Você pode enviar fotos na conversa com a confeitaria. Evite incluir dados sensíveis nesta mensagem.</p>
      <button class="button secondary" type="button" data-prepare>Preparar mensagem</button>
      <div data-message hidden>
        <label for="message-preview">Revise ou edite sua mensagem</label>
        <textarea id="message-preview" rows="8" maxlength="1400" aria-describedby="external-hint" disabled required></textarea>
        <p id="external-hint">{hint}</p>
        <div class="actions">{send}<button class="button secondary" type="button" data-copy>Copiar mensagem</button></div>
        <p role="status" data-feedback></p>
      </div>
    </form>
    <noscript><p>Informe o produto desejado, a data e a quantidade aproximada ao conversar com a confeitaria.</p>{contact()}</noscript>'''


def orders(base):
    return intro("encomendas", base, "Quer encomendar um bolo personalizado ou doces para sua festa? Informe os detalhes da sua comemoração para que possamos avaliar as opções e a disponibilidade para a data desejada.", notice()) + f'''
    <section class="wrap section"><h2>Como funciona</h2>{steps()}</section>
    <div class="tint"><section class="wrap section reading" id="orcamento"><h2>Conte sobre sua encomenda</h2>{quote_form()}</section></div>
    {faq("Perguntas frequentes")}
    <section class="wrap section reading"><h2>Fale com a Dona Vilma Bolos</h2><p>Converse sobre a disponibilidade para a sua data.</p>{contact()}</section>'''


def gallery_section(base, photos, home_page=False):
    sections = ""
    for slug, category_item in CATEGORIES.items():
        group = [photo for photo in photos if photo.category == slug]
        if group:
            figures = "".join(f'<figure>{photo_html(photo, base)}<figcaption>{e(photo.alt)}</figcaption></figure>' for photo in group)
            sections += f'<section data-group="{slug}"><h{"3" if home_page else "2"}>{category_item["nav"]}</h{"3" if home_page else "2"}><div class="photo-grid">{figures}</div></section>'
    filters = '<div class="actions" data-filters hidden><button type="button" data-filter="all" aria-pressed="true">Todos</button>' + "".join(
        f'<button type="button" data-filter="{slug}" aria-pressed="false">{item["nav"]}</button>' for slug, item in CATEGORIES.items() if any(photo.category == slug for photo in photos)
    ) + '</div>'
    title = '<h2>Inspirações para sua próxima comemoração</h2>' if home_page else filters
    action = button(url("galeria", base), "Conhecer a galeria", True) if home_page else order(base, "Tenho uma ideia para minha encomenda")
    return f'<section class="wrap section editorial" data-gallery>{title}{sections}{action}</section>'

def nav_links(slug, base, has_gallery):
    destinations = ["", *CATEGORIES, "sobre", *(["galeria"] if has_gallery else []), "encomendas"]
    return "".join(
        f'<a href="{url(page, base)}"{" aria-current=\"page\"" if page == slug else ""}>{PAGES[page][0]}</a>'
        for page in destinations
    )


def schema(slug, base, origin):
    home_url = origin + base
    brand_id = home_url + "#confeitaria"
    site_id = home_url + "#site"
    page_url = origin + url(slug, base)
    brand = {"@type": "Organization", "@id": brand_id, "name": NAME, "url": home_url,
             "logo": origin + asset("logo-original.webp", base), "sameAs": [INSTAGRAM],
             "areaServed": {"@type": "City", "name": "Caieiras"}}
    if WHATSAPP:
        brand["contactPoint"] = {"@type": "ContactPoint", "contactType": "customer service",
                                 "url": whatsapp(), "telephone": "+" + WHATSAPP}
    page_type = {"sobre": "AboutPage", "encomendas": "ContactPage", "galeria": "CollectionPage"}
    page = {"@type": page_type.get(slug, "WebPage"), "url": page_url,
            "name": PAGES[slug][1], "description": PAGES[slug][2], "inLanguage": "pt-BR",
            "isPartOf": {"@id": site_id}, "about": {"@id": brand_id}}
    graph = [brand, {"@type": "WebSite", "@id": site_id, "name": NAME, "url": home_url,
                     "inLanguage": "pt-BR", "publisher": {"@id": brand_id}}, page]
    if slug:
        page["breadcrumb"] = {"@id": page_url + "#breadcrumbs"}
        graph.append({"@type": "BreadcrumbList", "@id": page_url + "#breadcrumbs",
                      "itemListElement": [
                          {"@type": "ListItem", "position": 1, "name": "Início", "item": home_url},
                          {"@type": "ListItem", "position": 2, "name": PAGES[slug][0], "item": page_url},
                      ]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")


def layout(slug, body, base, origin, has_gallery):
    _, title, desc, _ = PAGES[slug]
    head = '<meta name="robots" content="noindex,follow">'
    if origin and slug != "404.html":
        canonical = origin + url(slug, base)
        image = origin + asset("social.webp", base)
        head = f'''
        <link rel="canonical" href="{e(canonical)}">
        <meta property="og:type" content="website"><meta property="og:locale" content="pt_BR">
        <meta property="og:site_name" content="{NAME}"><meta property="og:url" content="{e(canonical)}">
        <meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
        <meta property="og:image" content="{e(image)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{NAME}">
        <meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{e(image)}"><meta name="twitter:image:alt" content="{NAME}">
        <script type="application/ld+json">{schema(slug, base, origin)}</script>'''
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#FFEBEF">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{head}
<link rel="icon" href="{asset("logo-96.webp", base)}" type="image/webp">
<link rel="stylesheet" href="{base}styles/site.css">
<script src="{base}javascript/site.js" defer></script>
</head>
<body>
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<div class="topline">Produção exclusiva sob encomenda <span>·</span> {LOCATION}</div>
<header class="site-header"><div class="wrap header-inner">
<a class="header-logo" href="{base}">{logo(base)}</a>
<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="primary-nav" hidden>Menu</button>
<nav id="primary-nav" class="primary-nav" aria-label="Principal">{nav_links(slug, base, has_gallery)}</nav>
{order(base)}
</div></header>
<main id="conteudo" tabindex="-1">{body}</main>
<footer class="site-footer"><div class="wrap footer-grid">
<div><a href="{base}">{logo(base)}</a><p>Confeitaria artesanal em {LOCATION}.</p><p>{NOTICE}</p></div>
<nav aria-label="Rodapé">{nav_links(slug, base, has_gallery)}</nav>
<div><p><strong>Converse com a confeitaria</strong></p>{contact()}<p><a href="{INSTAGRAM}">Instagram @donavilmabolos</a></p></div>
<p class="copyright">© 2026 {NAME}</p>
</div></footer>
{f'<a class="floating-contact" href="{whatsapp()}" aria-label="Fale com a Dona Vilma Bolos pelo WhatsApp">WhatsApp</a>' if whatsapp() else ""}
</body></html>'''


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(line.rstrip() for line in content.splitlines()) + "\n",
                    encoding="utf-8")


def build(output, base="/", origin=None, production=False):
    if not re.fullmatch(r"/(?:[a-zA-Z0-9_-]+/)*", base):
        raise ValueError("Use um base path começando e terminando com /, por exemplo /dvb-site/.")
    if production:
        options = urlsplit(origin or "")
        if (options.scheme != "https" or not options.hostname or "." not in options.hostname
                or options.hostname in {"example.com", "example.org", "example.net"}
                or options.path not in ("", "/") or options.query or options.fragment or options.username
                or options.netloc != options.hostname):
            raise ValueError("Informe a origem HTTPS confirmada, sem caminho, credenciais ou porta.")
        origin = f"https://{options.hostname}"
    else:
        origin = None
    if WHATSAPP and not re.fullmatch(r"55[1-9][0-9]9[0-9]{8}", WHATSAPP):
        raise ValueError("Informe um celular brasileiro no formato E.164 sem o sinal +.")

    images = ROOT / "src/images"
    media = {"logo-96.webp", "logo-384.webp", "logo-768.webp", "logo-original.webp", "social.webp"}
    for photo in PHOTOS:
        files = [photo.file, *(file for file, _ in photo.variants)]
        if photo.category not in CATEGORIES or min(photo.width, photo.height) <= 0 or not photo.alt.strip():
            raise ValueError(f"Categoria, dimensões e alt obrigatórios: {photo.file}")
        if any(not re.fullmatch(r"[a-zA-Z0-9_-]+\.(?:avif|webp|jpg|jpeg|png)", file) for file in files):
            raise ValueError(f"Nomes seguros de mídia são obrigatórios: {photo.file}")
        if any(not 0 < width < photo.width for _, width in photo.variants):
            raise ValueError(f"Variantes devem ser menores que a imagem original: {photo.file}")
        media.update(files)
    for file in media:
        if not (images / file).is_file():
            raise ValueError(f"Mídia ausente: {file}")

    has_gallery = GALLERY_ENABLED and len(PHOTOS) >= 6
    pages = {
        "": home(base, has_gallery),
        **{slug: category(slug, base, has_gallery) for slug in CATEGORIES},
        "sobre": about(base),
        "encomendas": orders(base),
        "404.html": intro("404.html", base, PAGES["404.html"][2],
                          f'<div class="actions">{button(base, "Voltar ao início")}{order(base)}</div>'),
    }
    if has_gallery:
        pages["galeria"] = intro("galeria", base, "Explore encomendas produzidas pela Dona Vilma Bolos e encontre inspirações para sua comemoração.", notice()) + gallery_section(base, PHOTOS)
    for slug, body in pages.items():
        relative = slug if slug.endswith(".html") else Path(slug) / "index.html"
        write(output / relative, layout(slug, body, base, origin, has_gallery))
    if not has_gallery:
        (output / "galeria/index.html").unlink(missing_ok=True)

    media_dir = output / "media"
    media_dir.mkdir(parents=True, exist_ok=True)
    for file in media:
        shutil.copyfile(images / file, media_dir / file)
    for relative in ("styles/site.css", "javascript/site.js"):
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "src" / relative, target)

    robots = "User-agent: *\n"
    if origin:
        entries = "\n".join(f"  <url><loc>{xml_escape(origin + url(slug, base))}</loc></url>" for slug in pages if slug != "404.html")
        write(output / "sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{entries}\n</urlset>\n')
        robots += f"Allow: {base}\nSitemap: {origin}{base}sitemap.xml\n"
    else:
        (output / "sitemap.xml").unlink(missing_ok=True)
        robots += "Allow: /\n"
    write(output / "robots.txt", robots)
    return pages


def build_pages_root(origin):
    """Atualiza os HTML publicados pelo GitHub Pages a partir da raiz."""
    output = ROOT / "dist"
    pages = build(output, origin=origin, production=True)
    for slug in pages:
        relative = Path(slug) if slug.endswith(".html") else Path(slug) / "index.html"
        html = (output / relative).read_text(encoding="utf-8")
        html = (html.replace("/media/", "/src/images/")
                .replace('"/styles/site.css"', '"/src/styles/site.css"')
                .replace('"/javascript/site.js"', '"/src/javascript/site.js"'))
        write(ROOT / relative, html)
    if "galeria" not in pages:
        (ROOT / "galeria/index.html").unlink(missing_ok=True)
    for relative in ("robots.txt", "sitemap.xml"):
        shutil.copyfile(output / relative, ROOT / relative)
    return pages


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="/")
    parser.add_argument("--origin")
    parser.add_argument("--production", action="store_true")
    parser.add_argument("--pages-root", action="store_true",
                        help="Gerar também na raiz publicada pelo GitHub Pages.")
    args = parser.parse_args()
    if args.pages_root and (not args.production or args.base != "/"):
        parser.error("--pages-root exige --production e base /.")
    try:
        if args.pages_root:
            pages = build_pages_root(args.origin)
        else:
            pages = build(ROOT / "dist", args.base, args.origin, args.production)
    except ValueError as error:
        parser.error(str(error))
    destination = "dist/ e raiz" if args.pages_root else "dist/"
    print(f"{len(pages)} páginas geradas em {destination} ({'produção' if args.production else 'preview'}).")
