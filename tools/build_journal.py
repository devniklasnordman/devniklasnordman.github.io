"""Build one journal post page from a draft Markdown file (stdlib only).

Usage, from the repo root:
    python -I tools/build_journal.py <draft.md> [<draft.md> ...]

Writes journal/<slug>/index.html for lang: en and journal/<slug>/fi/index.html
for lang: fi, then rebuilds the list of all posts in journal/index.html. The cover image is not copied; put it at journal/<slug>/cover.png.
Supports the Markdown the drafts use: ## headings, paragraphs, - and 1. lists,
``` code blocks, | tables |, **bold**, *italic*, `code`, [text](https://...) links and bare https links. A ```prompt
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
           "copy": "Copy prompt", "copied": "Copied", "all": "All posts",
           "date": lambda y, m, d: f"{d} {MONTHS[m - 1]} {y}"},
    "fi": {"other": "en", "other_label": "In English", "back": "Etusivu",
           "copy": "Kopioi prompti", "copied": "Kopioitu", "all": "Kaikki kirjoitukset",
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
    codes, links = [], []
    text = re.sub(r"`([^`]+)`", lambda m: codes.append(m.group(1)) or f"\0{len(codes) - 1}\0", text)
    # [text](https://...) links are set aside, so the bare-URL rule below does not link them twice
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: links.append(m.groups()) or f"\1{len(links) - 1}\1", text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    text = re.sub(r"(https?://[^\s<]+[^\s<.,)])", r'<a href="\1">\1</a>', text)
    text = re.sub(r"\x01(\d+)\x01", lambda m: '<a href="{1}">{0}</a>'.format(
        html.escape(links[int(m.group(1))][0], quote=False), html.escape(links[int(m.group(1))][1])), text)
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
        if line.startswith("|"):  # a table: header row, |---| separator, body rows
            flush()
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            cells = lambda row: [c.strip() for c in row.strip().strip("|").split("|")]
            head, rows = cells(lines[i]), [cells(r) for r in lines[i + 2:j]]
            out.append('<div class="table"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in head)
                       + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows)
                       + "</tbody></table></div>")
            i = j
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
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/journal/journal.css">
</head>
<body>
<header class="nav"><div class="wrap"><a class="mark" href="/">Niklas Nordman</a><ul><li><a href="/journal/">Journal</a></li><li><a href="/golfkelit/" lang="fi">Golfkelit</a></li><li><a href="https://www.linkedin.com/in/niklas-nordman/">LinkedIn</a></li><li><a href="{url(other)}" hreflang="{other}" lang="{other}">{ui['other_label']}</a></li></ul></div></header>
<main class="post">
<p class="kicker"><a href="/journal/">Journal</a><time datetime="{meta['date']}">{ui['date'](y, m, d)}</time></p>
<h1>{e(meta['title'])}</h1>
<img class="cover" src="{cover}" alt="{e(meta['image_alt'])}" width="1376" height="768">
<article>
{article}
</article>
<footer><a href="/journal/">{ui['all']}</a><a href="https://www.linkedin.com/in/niklas-nordman/">LinkedIn</a></footer>
</main>
{script}</body>
</html>
"""


def journal_index():
    """List every built English post, newest first, read back from the post pages themselves."""
    rows = []
    for post in (ROOT / "journal").glob("*/index.html"):
        h = post.read_text(encoding="utf-8")
        get = lambda pattern: html.unescape(re.search(pattern, h).group(1))
        date = get(r'<time datetime="([^"]+)"')
        y, m, d = (int(x) for x in date.split("-"))
        slug = post.parent.name
        fi = f'\n<p class="links"><a href="/journal/{slug}/fi/" hreflang="fi" lang="fi">Lue suomeksi</a></p>' if (post.parent / "fi" / "index.html").exists() else ""
        rows.append((date, f"""<li><time datetime="{date}">{UI['en']['date'](y, m, d)}</time>
<h2><a href="/journal/{slug}/">{html.escape(get(r'<meta property="og:title" content="([^"]+)"'))}</a></h2>
<p>{html.escape(get(r'<meta name="description" content="([^"]+)"'))}</p>{fi}</li>"""))
    items = "\n".join(r for _, r in sorted(rows, reverse=True))
    intro = "Short notes on what worked and what didn’t when I build with data and AI. Each post ends with a prompt you can copy into your own agent."
    (ROOT / "journal" / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Journal – Niklas Nordman</title>
<meta name="description" content="{intro}">
<link rel="canonical" href="{SITE}/journal/">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/journal/journal.css">
</head>
<body>
<header class="nav"><div class="wrap"><a class="mark" href="/">Niklas Nordman</a><ul><li><a href="/journal/" aria-current="page">Journal</a></li><li><a href="/golfkelit/" lang="fi">Golfkelit</a></li><li><a href="https://www.linkedin.com/in/niklas-nordman/">LinkedIn</a></li></ul></div></header>
<main class="post">
<h1>Journal</h1>
<p class="lede">{intro}</p>
<ol class="entries">
{items}
</ol>
</main>
</body>
</html>
""", encoding="utf-8", newline="\n")
    print("journal/index.html")


for src in sys.argv[1:]:
    meta, body = front_matter(Path(src).read_text(encoding="utf-8"))
    out = ROOT / "journal" / meta["slug"] / ("fi" if meta["lang"] == "fi" else "") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(meta, body), encoding="utf-8", newline="\n")
    print(out.relative_to(ROOT))

journal_index()
