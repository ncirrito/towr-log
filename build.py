#!/usr/bin/env python3
"""Build the TOWR Field Log static site.

    python build.py            # writes _site/
    python build.py --serve    # builds, then serves _site/ on http://localhost:8000

Posts are Markdown files in posts/ with YAML front matter (see README.md).
Photos referenced from a post live under photos/ and are copied into
_site/photos/, downsized to at most MAX_PX on the long side when Pillow is
installed (the originals in photos/ are never modified).
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import sys
from datetime import date
from pathlib import Path

import markdown
import yaml

ROOT = Path(__file__).resolve().parent
POSTS = ROOT / "posts"
PHOTOS = ROOT / "photos"
TEMPLATES = ROOT / "templates"
OUT = ROOT / "_site"
MAX_PX = 1800
THUMB_PX = 900

SITE_TITLE = "TOWR Field Log"
SITE_TAGLINE = "Daily updates, site photos and field notes from the road."
SITE_KICKER = "Scripps Institution of Oceanography · Statewide TOWR deployment"


def esc(s) -> str:
    return html.escape("" if s is None else str(s), quote=True)


def load_posts() -> list[dict]:
    posts = []
    for path in sorted(POSTS.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
        if not m:
            sys.exit(f"{path.name}: missing front matter (--- block at top)")
        meta = yaml.safe_load(m.group(1)) or {}
        body = m.group(2).strip()
        if "date" not in meta:
            sys.exit(f"{path.name}: front matter needs a date")
        d = meta["date"]
        if not isinstance(d, date):
            d = date.fromisoformat(str(d))
        meta["date"] = d
        meta["slug"] = path.stem
        meta["body_html"] = markdown.markdown(body, extensions=["smarty"])
        meta["photos"] = meta.get("photos") or []
        for ph in meta["photos"]:
            if "file" not in ph:
                sys.exit(f"{path.name}: every photo needs a 'file'")
            src = PHOTOS / ph["file"]
            if not src.exists():
                sys.exit(f"{path.name}: photo not found: photos/{ph['file']}")
        posts.append(meta)
    posts.sort(key=lambda p: (p["date"], p.get("day") or 0, p["slug"]), reverse=True)
    return posts


def copy_photo(rel: str) -> tuple[str, str, int, int]:
    """Copy photos/<rel> into _site/photos/, downsized. Returns (full, thumb, w, h)."""
    src = PHOTOS / rel
    dst = OUT / "photos" / rel
    thumb = dst.with_name(dst.stem + "_t" + dst.suffix)
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image, ImageOps
    except ImportError:
        shutil.copy2(src, dst)
        shutil.copy2(src, thumb)
        return f"photos/{rel}", f"photos/{rel}", 0, 0
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        w, h = im.size
        for target, px in ((dst, MAX_PX), (thumb, THUMB_PX)):
            copy = im.copy()
            copy.thumbnail((px, px))
            copy.save(target, "JPEG", quality=85, optimize=True, progressive=True)
    return (f"photos/{rel}", f"photos/{thumb.relative_to(OUT / 'photos')}", w, h)


def fmt_date(d: date) -> str:
    return d.strftime("%a, %b %-d, %Y")


def render_post(p: dict) -> str:
    figs = []
    for ph in p["photos"]:
        full, thumb, w, h = copy_photo(ph["file"])
        tall = " tall" if (w and h and h > w * 1.15) else ""
        cap = ph.get("caption", "")
        figs.append(
            f'<figure class="{tall.strip()}"><a class="ph" href="{esc(full)}" data-caption="{esc(cap)}">'
            f'<img src="{esc(thumb)}" alt="{esc(cap)}" loading="lazy"></a>'
            + (f"<figcaption>{esc(cap)}</figcaption>" if cap else "")
            + "</figure>"
        )
    photos_html = f'<div class="photos">{"".join(figs)}</div>' if figs else ""
    day = f"Day {esc(p['day'])}" if p.get("day") else "Entry"
    site = f'<div class="site">{esc(p["site"])}</div>' if p.get("site") else ""
    sig = f'<div class="sig">— {esc(p["author"])}</div>' if p.get("author") else ""
    return f"""<article class="post" id="{esc(p['slug'])}">
  <div class="kicker"><span class="day">{day}</span><span class="mono">{esc(fmt_date(p['date']))}</span></div>
  <h2><a href="#{esc(p['slug'])}">{esc(p.get('title') or 'Untitled')}</a></h2>
  {site}
  <div class="body">{p['body_html']}</div>
  {sig}
  {photos_html}
</article>"""


def render_index(posts: list[dict]) -> str:
    items = []
    for p in posts:
        label = (f"Day {esc(p['day'])} · " if p.get("day") else "") + esc(p.get("site") or p.get("title") or "")
        items.append(f'<li><a href="#{esc(p["slug"])}">{label}<span class="d">{esc(fmt_date(p["date"]))}</span></a></li>')
    n_photos = sum(len(p["photos"]) for p in posts)
    sites = {(p.get("site") or "").strip() for p in posts} - {""}
    stats = (
        f"<b>{len(posts)}</b> {'entry' if len(posts) == 1 else 'entries'} · "
        f"<b>{len(sites)}</b> {'site' if len(sites) == 1 else 'sites'} · <b>{n_photos}</b> photos"
    )
    return "".join(items), stats


def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    posts = load_posts()
    feed = "\n".join(render_post(p) for p in posts) or '<div class="empty">No entries yet.</div>'
    index_html, stats = render_index(posts)
    tpl = (TEMPLATES / "index.html").read_text(encoding="utf-8")
    page = (
        tpl.replace("{{SITE_TITLE}}", esc(SITE_TITLE))
        .replace("{{SITE_TAGLINE}}", esc(SITE_TAGLINE))
        .replace("{{SITE_KICKER}}", esc(SITE_KICKER))
        .replace("{{INDEX}}", index_html)
        .replace("{{STATS}}", stats)
        .replace("{{FEED}}", feed)
        .replace("{{BUILT}}", date.today().isoformat())
    )
    (OUT / "index.html").write_text(page, encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    print(f"Built {len(posts)} post(s) -> {OUT}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--serve", action="store_true", help="serve _site/ on http://localhost:8000 after building")
    args = ap.parse_args()
    build()
    if args.serve:
        import functools
        from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

        handler = functools.partial(SimpleHTTPRequestHandler, directory=str(OUT))
        print("Serving on http://localhost:8000  (Ctrl-C to stop)")
        ThreadingHTTPServer(("", 8000), handler).serve_forever()


if __name__ == "__main__":
    main()
