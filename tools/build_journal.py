"""Build one journal post page from a draft Markdown file (stdlib only).

Usage, from the repo root:
    python -I tools/build_journal.py <draft.md> [<draft.md> ...]

Writes journal/<slug>/index.html for lang: en and journal/<slug>/fi/index.html
for lang: fi. The cover image is not copied; put it at journal/<slug>/cover.png.
Supports the Markdown the drafts use: ## headings, paragraphs, - and 1. lists,
``` code blocks, **bold**, *italic*, `code` and bare https links. A ```prompt
block becomes a box with a copy button (id="prompt", so /journal/<slug>/#prompt links to it).
"""
import html, re, sys
from pathlib import Path

SITE = "https://niklasnordman.com"
ROOT = Path(__file__).resolve().parent.parent
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
UI = {
    "en": {"other": "fi", "other_label": "Suomeksi", "back": "Front page",
           "copy": "Copy prompt", "copied": "Copied",
           "date": lambda y, m, d: f"{d} {MONTHS[m - 1]} {y}"},
    "fi": {"other": "en", "other_label": "In English", "back": "Etusivu",
           "copy": "Kopioi prompti", "copied": "Kopioitu",
           "date": lambda y, m, d: f"{d}.{m}.{y}"},
}


def front_matter(text):
    head, body = text.split("\n---\n", 1)
    meta = {}
    for line in head.strip("-\n").splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip().strip('"')
    return meta, body


def inline(text):
    codes = []
    text = re.sub(r"`([^`]+)`", lambda m: codes.append(m.group(1)) or f"\0{len(codes) - 1}\0", text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    text = re.sub(r"(https?://[^\s<]+[^\s<.,)])", r'<a href="\1">\1</a>', text)
    return re.sub(r"\0(\d+)\0", lambda m: f"<code>{html.escape(codes[int(m.group(1))], quote=False)}</code>", text)


def blocks(body):
    out, para, items, kind, lines = [], [], [], None, body.strip().splitlines()

    def flush():
        nonlocal para, items, kind
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
        if items:
            out.append(f"<{kind}>" + "".join(f"<li>{inline(i)}</li>" for i in items) + f"</{kind}>")
        para, items, kind = [], [], None

    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            flush()
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            code = html.escape("\n".join(lines[i + 1:j]), quote=False)
            if line.strip() == "```prompt":  # a prompt readers copy into their own agent
                out.append(f'<div class="prompt" id="prompt"><button type="button" class="copy">{{copy}}</button>'
                           f"<pre><code>{code}</code></pre></div>")
            else:
                out.append(f"<pre><code>{code}</code></pre>")
            i = j + 1
            continue
        if line.startswith("# "):
            pass  # the title comes from the front matter
        elif line.startswith("## "):
            flush()
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif m := re.match(r"(- |\d+\. )(.*)", line):
            new = "ul" if m.group(1) == "- " else "ol"
            if para or (kind and kind != new):
                flush()
            kind = new
            items.append(m.group(2))
        elif not line.strip():
            flush()
        else:
            if items:
                flush()
            para.append(line.strip())
        i += 1
    flush()
    return "\n".join(out)


def page(meta, body):
    lang, slug = meta["lang"], meta["slug"]
    ui, other = UI[lang], UI[lang]["other"]
    y, m, d = (int(x) for x in meta["date"].split("-"))
    url = lambda l: f"/journal/{slug}/" + ("fi/" if l == "fi" else "")
    cover = f"/journal/{slug}/cover.png"
    e = lambda s: html.escape(s)
    article = blocks(body).replace("{copy}", ui["copy"])
    script = "" if 'class="prompt"' not in article else f"""<script>
for (const b of document.querySelectorAll('.prompt .copy')) b.onclick = async () => {{
  await navigator.clipboard.writeText(b.nextElementSibling.textContent);
  b.textContent = '{ui['copied']}'; b.classList.add('done');
  setTimeout(() => {{ b.textContent = '{ui['copy']}'; b.classList.remove('done'); }}, 2000);
}};
</script>
"""
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(meta['title'])} – Niklas Nordman</title>
<meta name="description" content="{e(meta['description'])}">
<link rel="canonical" href="{SITE}{url(lang)}">
<link rel="alternate" hreflang="{lang}" href="{SITE}{url(lang)}">
<link rel="alternate" hreflang="{other}" href="{SITE}{url(other)}">
<meta property="og:type" content="article">
<meta property="og:title" content="{e(meta['title'])}">
<meta property="og:description" content="{e(meta['description'])}">
<meta property="og:image" content="{SITE}{cover}">
<meta property="og:url" content="{SITE}{url(lang)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Familjen+Grotesk:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/journal/journal.css">
</head>
<body>
<main class="post">
<nav><a href="/">Niklas Nordman</a><a href="{url(other)}" hreflang="{other}" lang="{other}">{ui['other_label']}</a></nav>
<p class="kicker">Journal · <time datetime="{meta['date']}">{ui['date'](y, m, d)}</time></p>
<h1>{e(meta['title'])}</h1>
<img class="cover" src="{cover}" alt="{e(meta['image_alt'])}" width="1376" height="768">
<article>
{article}
</article>
<footer><a href="/">← {ui['back']}</a><a href="https://www.linkedin.com/in/niklas-nordman/">LinkedIn</a></footer>
</main>
{script}</body>
</html>
"""


for src in sys.argv[1:]:
    meta, body = front_matter(Path(src).read_text(encoding="utf-8"))
    out = ROOT / "journal" / meta["slug"] / ("fi" if meta["lang"] == "fi" else "") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(meta, body), encoding="utf-8", newline="\n")
    print(out.relative_to(ROOT))
