#!/usr/bin/env python3
"""Build the document index. Use --highlight to also refresh guide code colors.

The optional highlighting step requires: python3 -m pip install Pygments==2.21.0
Published pages require no syntax-highlighting scripts or external assets.
"""

import argparse
import json
import re
from html import escape, unescape
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
SITE = "腾讯云产品选型文档"
CUBE = '<path d="m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3Zm0 9 8-4.5M12 12 4 7.5M12 12v9"/>'
ARROW = '<path d="M4 12h15m-6-6 6 6-6 6"/>'
NETWORK = '<rect x="9" y="9" width="6" height="6" rx="1.2"/><path d="M12 9V6m0 9v3m-3-6H6m9 0h3"/><circle cx="12" cy="4" r="2"/><circle cx="12" cy="20" r="2"/><circle cx="4" cy="12" r="2"/><circle cx="20" cy="12" r="2"/>'
PAGE = '<path d="M8 3h6l4 4v12a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Zm6 0v5h4M9 12h6m-6 4h4"/>'
PRODUCT_ICONS = {"agr": ("runtime", NETWORK)}

HERO_ART = '''<svg viewBox="0 0 360 172" aria-hidden="true" focusable="false">
  <defs><pattern id="portal-grid" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" fill="none" stroke="#b6c8e5" stroke-width=".75"/></pattern></defs>
  <path d="M15 5h330v162H15Z" fill="url(#portal-grid)" opacity=".55"/>
  <path d="M31 42V17h25m247 0h25v23M31 132v23h25m247 0h25v-23" fill="none" stroke="#9db7db"/>
  <path d="M53 103h36m184-32h34m-89 77h68" fill="none" stroke="#83a3d1" stroke-width="1.4" stroke-dasharray="3 5"/>
  <g fill="#23877c"><circle cx="53" cy="103" r="2.5"/><circle cx="307" cy="71" r="2.5"/><circle cx="286" cy="148" r="2.5"/></g>
  <rect x="105" y="35" width="159" height="113" rx="8" fill="#dfebfd" stroke="#a7bfe6"/>
  <rect x="89" y="23" width="160" height="111" rx="8" fill="#fff" stroke="#96b2e0"/>
  <path d="M89 47h160" stroke="#cfddf1"/>
  <g fill="#7d9fcf"><circle cx="105" cy="35" r="2"/><circle cx="113" cy="35" r="2"/><circle cx="121" cy="35" r="2"/></g>
  <path d="M158 35h22" stroke="#9cb4d8" stroke-width="2" stroke-linecap="round"/>
  <rect x="104" y="60" width="42" height="39" rx="5" fill="#eef4ff" stroke="#c9daf5"/>
  <path d="m125 66 9 5v11l-9 5-9-5V71l9-5Zm0 11 9-6m-9 6-9-6m9 6v10" fill="none" stroke="#2c64b5" stroke-width="1.6" stroke-linejoin="round"/>
  <path d="M159 65h46m-46 11h60m-60 11h29m-85 29h60" fill="none" stroke="#a5bbdc" stroke-width="2.4" stroke-linecap="round"/>
  <rect x="220" y="88" width="57" height="48" rx="7" fill="#e6f6f3" stroke="#83baaf"/>
  <path d="m232 106 6 5-6 5m12 0h15" fill="none" stroke="#087168" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''


def icon(path, size=22):
    return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{path}</svg>'


def product_title(product):
    name = product["name"]
    return f"{name} · {product['code']}" if product.get("code") else name


def document_card(doc):
    topics = "".join(f'<span class="topic">{escape(topic)}</span>' for topic in doc.get("topics", []))
    tags = f'<div class="topic-list">{topics}</div>' if topics else ""
    summary = f"<p>{escape(doc['summary'])}</p>" if doc.get("summary") else ""
    url = doc["url"] if "url" in doc else f"./{doc['slug']}/"
    privacy = ' referrerpolicy="no-referrer"' if "url" in doc else ""
    return f'''<li><a class="doc-card" href="{escape(url)}"{privacy}>
        <div><span class="doc-type">{escape(doc['type'])}</span><h3>{escape(doc['title'])}</h3>
        {summary}{tags}</div>
        <span class="arrow">{icon(ARROW)}</span>
      </a></li>'''


def product_icon(product):
    style, path = PRODUCT_ICONS.get(product["slug"], ("container", CUBE))
    return f'<span class="product-icon {style}">{icon(path, 26)}</span>'


def product_card(product):
    return f'''<li><a class="product-card" href="./{product['slug']}/">
        <div class="product-card-head">{product_icon(product)}<span class="product-route" aria-hidden="true">/{escape(product['slug'])}</span><span class="arrow">{icon(ARROW, 20)}</span></div>
        <div class="product-card-copy"><small>{escape(product['category'])}</small><h3>{escape(product_title(product))}</h3>
        <p>{escape(product['summary'])}</p></div>
      </a></li>'''


def featured_card(product, doc):
    topics = "".join(f'<span class="topic">{escape(topic)}</span>' for topic in doc["topics"])
    code = product.get("code", product["name"])
    return f'''<a class="feature-card" href="./{product['slug']}/{doc['slug']}/">
      <span class="feature-mark">{icon(PAGE, 27)}</span>
      <div class="feature-copy"><span class="doc-type">{escape(code)} · {escape(doc['type'])}</span>
        <h3>{escape(doc['title'])}</h3><p>{escape(doc['summary'])}</p><div class="topic-list">{topics}</div>
      </div><span class="feature-action">阅读指南 {icon(ARROW, 18)}</span>
    </a>'''


def page(title, summary, base, nav, body):
    return f'''<!doctype html>
<!-- Generated from catalog.json by tools/build.py. -->
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(summary)}">
  <meta name="theme-color" content="#ffffff">
  <title>{escape(title)}</title>
  <link rel="icon" type="image/svg+xml" href="{base}assets/site-icon.svg">
  <link rel="stylesheet" href="{base}assets/site.css">
</head>
<body>
  <a class="skip" href="#main">跳到主要内容</a>
  <header class="top"><div class="wrap top-inner">
    <a class="brand" href="{base}"><img class="brand-mark" src="{base}assets/site-icon.svg" alt="" width="35" height="35"><span>{SITE}</span></a>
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
    featured = featured_card(featured_product, featured_doc)
    body = f'''    <section class="hero" aria-labelledby="hero-title"><div class="wrap hero-layout">
      <div class="hero-copy"><span class="eyebrow" lang="en">~/cloud/guides</span>
        <h1 id="hero-title">{SITE}</h1>
        <p>按产品查阅选型指南，了解能力边界、计费方式和成本测算。</p>
      </div><div class="hero-art">{HERO_ART}</div>
    </div></section>
    <div class="wrap content landing-content">
      <section id="products" aria-labelledby="products-title">
        <div class="section-head"><h2 id="products-title">产品目录</h2><span class="section-route" aria-hidden="true">/products</span></div>
        <ul class="product-grid">{cards}</ul>
      </section>
      <section id="featured" aria-labelledby="featured-title">
        <div class="section-head"><h2 id="featured-title">推荐阅读</h2><span class="section-route" aria-hidden="true">/featured</span></div>
        {featured}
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
        ("resources", "相关资料", "Resources", resources),
    ):
        if not items:
            continue
        cards = "\n      ".join(document_card(doc) for doc in items)
        sections.append(f'''<section id="{anchor}" aria-labelledby="{anchor}-title">
      <div class="section-head"><span class="eyebrow" lang="en">{english}</span><h2 id="{anchor}-title">{label}</h2></div>
      <ul class="docs">{cards}</ul>
    </section>''')
    if not sections:
        sections.append(f'<p class="empty-state">{escape(product["empty_state"])}</p>')
    body = f'''    <nav class="wrap breadcrumb" aria-label="当前位置"><a href="../">首页</a>
      <span aria-hidden="true">/</span><a href="../#products">产品目录</a><span aria-hidden="true">/</span><span aria-current="page">{escape(title)}</span>
    </nav>
    <section class="product-head" aria-labelledby="product-title"><div class="wrap">
      {product_icon(product)}<div>
        <span class="eyebrow">{escape(product['category'])}</span><h1 id="product-title">{escape(title)}</h1>
        <p>{escape(product['intro'])}</p>
      </div></div>
    </section>
    <div class="wrap content">{''.join(sections)}</div>'''
    nav = '<a href="../#products">产品目录</a>'
    if documents:
        nav += '<a href="#documents">产品指南</a>'
    if resources:
        nav += '<a href="#resources">相关资料</a>'
    return page(f"{title}｜{SITE}", product["intro"], "../", nav, body)


def check_slug(slug, used):
    if not isinstance(slug, str) or not SLUG.fullmatch(slug) or slug in used:
        raise ValueError(f"Invalid or duplicate route: {slug!r}")
    used.add(slug)


CODE_BLOCK = re.compile(
    r'(?P<opening><pre tabindex="0" aria-label="(?P<label>[^"<>]+)"><code>)'
    r'(?P<body>.*?)(?P<closing></code></pre>)', re.DOTALL,
)
TOKEN_SPAN = re.compile(r'<span class="sy-[a-z]+">|</span>')
# Recognize only a kubectl YAML heredoc, not arbitrary shell input or output.
YAML_HEREDOC = re.compile(
    r'(?m)^(?P<start>[ \t]*kubectl\s+(?:apply|create|replace)[^\n]*?'
    r'<<-?[ \t]*(?P<quote>[\'\"]?)(?P<end>[A-Za-z_]\w*)(?P=quote)[ \t]*\n)'
    r'(?P<yaml>(?:(?!^[ \t]*(?P=end)[ \t]*$)[^\n]*\n)+)'
    r'(?=^[ \t]*(?P=end)[ \t]*$)',
)
YAML_NUMBER = re.compile(r'[+-]?(?:0[xX][0-9a-fA-F_]+|[0-9][0-9_]*(?:\.[0-9_]+)?(?:[eE][+-]?[0-9]+)?)')


def syntax_renderer():
    try:
        from pygments.lexers import get_lexer_by_name
        from pygments.token import Comment, Keyword, Literal, Name, Number, Operator, Punctuation, String
    except ImportError as exc:
        raise SystemExit("Highlighting requires Pygments==2.21.0. See tools/build.py.") from exc

    lexers = {label: get_lexer_by_name(alias) for label, alias in (
        ("YAML", "yaml"), ("JSON", "json"), ("Bash", "bash"), ("Python", "python"),
    )}
    groups = (
        (Name.Tag, "key"), (Comment, "comment"), (String, "str"), (Number, "num"),
        (Keyword, "keyword"), (Name.Constant, "keyword"), (Name.Builtin, "name"),
        (Name.Function, "name"), (Name.Variable, "name"), (Operator, "punct"),
        (Punctuation, "punct"),
    )

    def span(token, value, label):
        escaped = escape(value)
        if not value.strip():
            return escaped
        if label == "YAML" and (token in Literal.Scalar.Plain or token in Name.Variable):
            if YAML_NUMBER.fullmatch(value):
                color = "num"
            elif value.lower() in {"true", "false", "null", "~"}:
                color = "keyword"
            else:
                color = "str"
        else:
            color = next((name for kind, name in groups if token in kind), None)
        return f'<span class="sy-{color}">{escaped}</span>' if color else escaped

    def render_piece(text, label):
        # Skip lexer preprocessing so tabs, final newline and indentation are not rewritten.
        tokens = list(lexers[label].get_tokens_unprocessed(text))
        if "".join(value for _, _, value in tokens) != text:
            return escape(text)
        return "".join(span(token, value, label) for _, token, value in tokens)

    def replace_block(match):
        label = match["label"]
        if label not in lexers:
            return match[0]
        original = match["body"]
        plain = TOKEN_SPAN.sub("", original)
        if "<" in plain:
            return match[0]  # Keep snippets with markup we do not own unchanged.
        text = unescape(plain)
        if label == "Bash":
            pieces, cursor = [], 0
            for nested in YAML_HEREDOC.finditer(text):
                yaml_body = nested["yaml"]
                if not re.match(r'\s*(?:#[^\n]*\n\s*)*(?:---\s*\n\s*)?apiVersion[ \t]*:', yaml_body):
                    continue
                pieces.extend((render_piece(text[cursor:nested.end("start")], label), render_piece(yaml_body, "YAML")))
                cursor = nested.end()
            pieces.append(render_piece(text[cursor:], label))
            rendered = "".join(pieces)
        else:
            rendered = render_piece(text, label)
        return match["opening"] + rendered + match["closing"]

    return lambda html: CODE_BLOCK.sub(replace_block, html)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--highlight", action="store_true", help="Refresh static syntax colors in catalog guides")
    args = parser.parse_args()
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    products = catalog["products"]
    used_products = {"assets", "tools"}
    documents = {}
    for product in products:
        check_slug(product["slug"], used_products)
        local_docs = product.get("documents", [])
        resources = product.get("resources", [])
        if not local_docs and not resources and not str(product.get("empty_state", "")).strip():
            raise ValueError(f"Missing empty state for {product['slug']}")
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
    if args.highlight:
        render = syntax_renderer()
        for route in documents:
            path = ROOT / route / "index.html"
            original = path.read_text(encoding="utf-8")
            updated = render(original)
            if updated != original:
                pages[path] = updated
    for path, text in pages.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
