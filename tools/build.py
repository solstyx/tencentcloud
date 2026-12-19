#!/usr/bin/env python3
"""Render the static document index from catalog.json. Run: python3 tools/build.py."""

import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
SITE = "腾讯云产品选型文档"
BOOK = '<path d="M5 4.5h9a2 2 0 0 1 2 2V17H7a2 2 0 0 0-2 2zm0 14.5a2 2 0 0 0 2 2h10m-7-12h3m-3 3h3"/>'
CUBE = '<path d="m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3Zm0 9 8-4.5M12 12 4 7.5M12 12v9"/>'
ARROW = '<path d="M4 12h15m-6-6 6 6-6 6"/>'

HERO_ART = '''<svg viewBox="0 0 480 332" aria-hidden="true" focusable="false">
  <defs>
    <pattern id="hero-grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#7ba2ee" stroke-opacity=".18"/></pattern>
    <linearGradient id="hero-card" x2="1" y2="1"><stop stop-color="#284b8a"/><stop offset="1" stop-color="#162c56"/></linearGradient>
    <linearGradient id="hero-paper" x2="1" y2="1"><stop stop-color="#345d9c"/><stop offset="1" stop-color="#1b3769"/></linearGradient>
  </defs>
  <path d="M14 35H457V295H14z" fill="url(#hero-grid)"/>
  <path d="M22 79V41h38m359 0h30v34M22 254v38h38m356 0h33v-33" fill="none" stroke="#638ccb" stroke-width="1.4"/>
  <path d="M78 173h33m254 0h35v53h21M252 83V63h65" fill="none" stroke="#84a9e7" stroke-width="1.5" stroke-dasharray="3 6"/>
  <g fill="#9dbaf1"><circle cx="78" cy="173" r="3"/><circle cx="421" cy="226" r="3"/><circle cx="317" cy="63" r="3"/></g>
  <rect x="110" y="111" width="241" height="159" rx="14" fill="#081832" fill-opacity=".42"/>
  <rect x="120" y="96" width="241" height="159" rx="14" fill="url(#hero-card)" stroke="#4d76b8"/>
  <path d="M120 126h241" stroke="#4d76b8"/>
  <g fill="#acc4ee"><circle cx="139" cy="111" r="2.5"/><circle cx="149" cy="111" r="2.5"/><circle cx="159" cy="111" r="2.5"/></g>
  <g fill="none" stroke-linecap="round">
    <path d="M137 150h27m-27 14h16m-16 14h29m-29 14h18" stroke="#87a8dc" stroke-width="2"/>
    <path d="M173 141v91" stroke="#648dc8" stroke-opacity=".6"/>
  </g>
  <rect x="195" y="140" width="151" height="90" rx="8" fill="#183562" stroke="#5e86c5"/>
  <path d="M207 157h57m-57 12h80m-80 12h65m-65 28h26m8 0h28" fill="none" stroke="#aac4ed" stroke-width="2.4" stroke-linecap="round"/>
  <rect x="303" y="170" width="87" height="93" rx="10" fill="url(#hero-paper)" stroke="#8aadE7" stroke-width="1.3"/>
  <path d="m320 237 13-12 11 5 20-23 9 5m-52-18h31" fill="none" stroke="#d5e4ff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''


def icon(path, size=22):
    return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{path}</svg>'


def product_title(product):
    name = product["name"]
    return f"{name} · {product['code']}" if product.get("code") else name


def document_card(product, doc, prefix, featured=False):
    topics = "".join(f'<span class="topic">{escape(topic)}</span>' for topic in doc["topics"])
    kind = f'{product.get("code", product["name"])} · {doc["type"]}' if featured else doc["type"]
    url = doc["url"] if "url" in doc else f"{prefix}{doc['slug']}/"
    return f'''<li><a class="doc-card{' featured' if featured else ''}" href="{escape(url)}">
        <div><span class="doc-type">{escape(kind)}</span><h3>{escape(doc['title'])}</h3>
        <p>{escape(doc['summary'])}</p><div class="topic-list">{topics}</div></div>
        <span class="arrow">{icon(ARROW)}</span>
      </a></li>'''


def product_card(product):
    return f'''<li><a class="product-card" href="./{product['slug']}/">
        <span class="product-icon">{icon(CUBE, 27)}</span>
        <div><small>{escape(product['category'])}</small><h3>{escape(product_title(product))}</h3>
        <p>{escape(product['summary'])}</p></div><span class="arrow">{icon(ARROW)}</span>
      </a></li>'''


def page(title, summary, base, nav, body):
    return f'''<!doctype html>
<!-- Generated from catalog.json by tools/build.py. -->
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(summary)}">
  <meta name="theme-color" content="#0c1a35">
  <title>{escape(title)}</title>
  <link rel="stylesheet" href="{base}assets/site.css">
</head>
<body>
  <a class="skip" href="#main">跳到主要内容</a>
  <header class="top"><div class="wrap top-inner">
    <a class="brand" href="{base}"><span class="brand-mark">{icon(BOOK, 21)}</span><span>{SITE}</span></a>
    <nav aria-label="主导航">{nav}</nav>
  </div></header>
  <main id="main" tabindex="-1">
{body}
  </main>
  <footer class="foot"><div class="wrap"><strong>{SITE}</strong><span>选型参考 · 产品能力与价格以官方文档和正式报价为准</span></div></footer>
</body>
</html>
'''


def home(products, featured_product, featured_doc):
    cards = "\n      ".join(product_card(product) for product in products)
    layout = "landing-content" if len(products) == 1 else "landing-content expanded"
    featured = document_card(featured_product, featured_doc, f"./{featured_product['slug']}/", featured=True)
    body = f'''    <section class="hero" aria-labelledby="hero-title"><div class="wrap hero-layout">
      <div class="hero-copy"><span class="eyebrow" lang="en">Cloud Product Guides</span>
        <h1 id="hero-title">{SITE}</h1>
        <p>按产品查阅选型指南，了解能力边界、计费方式与成本测算口径。</p>
        <a class="cta" href="#products">浏览产品目录 {icon(ARROW, 18)}</a>
      </div><div class="hero-art">{HERO_ART}</div>
    </div></section>
    <div class="wrap content {layout}">
      <section id="products" aria-labelledby="products-title">
        <div class="section-head"><span class="eyebrow" lang="en">Products</span><h2 id="products-title">产品目录</h2></div>
        <ul class="product-grid">{cards}</ul>
      </section>
      <section id="featured" aria-labelledby="featured-title">
        <div class="section-head"><span class="eyebrow" lang="en">Featured</span><h2 id="featured-title">推荐阅读</h2></div>
        <ul class="docs">{featured}</ul>
      </section>
    </div>'''
    nav = '<a href="#products">产品目录</a><a href="#featured">推荐阅读</a>'
    return page(SITE, "按产品查阅腾讯云选型指南，了解能力边界、计费方式与成本测算口径。", "./", nav, body)


def product_page(product):
    title = product_title(product)
    documents = product.get("documents", [])
    resources = product.get("resources", [])
    sections = []
    for anchor, label, english, items in (
        ("documents", "产品指南", "Guides", documents),
        ("resources", "官方资料", "Official Resources", resources),
    ):
        if not items:
            continue
        cards = "\n      ".join(document_card(product, doc, "./") for doc in items)
        sections.append(f'''<section id="{anchor}" aria-labelledby="{anchor}-title">
      <div class="section-head"><span class="eyebrow" lang="en">{english}</span><h2 id="{anchor}-title">{label}</h2></div>
      <ul class="docs">{cards}</ul>
    </section>''')
    body = f'''    <nav class="wrap breadcrumb" aria-label="当前位置"><a href="../">首页</a>
      <span aria-hidden="true">/</span><a href="../#products">产品目录</a><span aria-hidden="true">/</span><span aria-current="page">{escape(title)}</span>
    </nav>
    <section class="product-head" aria-labelledby="product-title"><div class="wrap">
      <span class="product-icon">{icon(CUBE, 27)}</span><div>
        <span class="eyebrow">{escape(product['category'])}</span><h1 id="product-title">{escape(title)}</h1>
        <p>{escape(product['intro'])}</p>
      </div></div>
    </section>
    <div class="wrap content">{''.join(sections)}</div>'''
    nav = '<a href="../#products">产品目录</a>'
    if documents:
        nav += '<a href="#documents">产品指南</a>'
    if resources:
        nav += '<a href="#resources">官方资料</a>'
    return page(f"{title}｜{SITE}", product["intro"], "../", nav, body)


def check_slug(slug, used):
    if not isinstance(slug, str) or not SLUG.fullmatch(slug) or slug in used:
        raise ValueError(f"Invalid or duplicate route: {slug!r}")
    used.add(slug)


def main():
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    products = catalog["products"]
    used_products = {"assets", "tools"}
    documents = {}
    for product in products:
        check_slug(product["slug"], used_products)
        local_docs = product.get("documents", [])
        resources = product.get("resources", [])
        if not local_docs and not resources:
            raise ValueError(f"No documents or resources for {product['slug']}")
        for resource in resources:
            url = urlsplit(resource["url"])
            if url.scheme != "https" or not url.hostname or url.username or url.password:
                raise ValueError(f"Expected a public HTTPS URL: {resource['url']!r}")
        used_docs = set()
        for doc in local_docs:
            check_slug(doc["slug"], used_docs)
            route = f"{product['slug']}/{doc['slug']}"
            if not (ROOT / route / "index.html").is_file():
                raise ValueError(f"Missing document: {route}/index.html")
            documents[route] = (product, doc)
    featured = documents.get(catalog["featured"])
    if not featured:
        raise ValueError("Featured route must match a catalog document")
    # Render before writing, so invalid catalog entries cannot leave a partial render.
    pages = {ROOT / product["slug"] / "index.html": product_page(product) for product in products}
    pages[ROOT / "index.html"] = home(products, *featured)
    for path, text in pages.items():
        if path.is_file() and not path.read_bytes().startswith(b"<!doctype html>\n<!-- Generated from catalog.json by tools/build.py. -->\n"):
            raise ValueError(f"Refusing to overwrite a non-generated page: {path.relative_to(ROOT)}")
    for path, text in pages.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
