# CLAUDE.md

## What this is

A static travel log for the statewide TOWR (mobile lidar/camera tower) deployment
run by Nick Cirrito at Scripps Institution of Oceanography. One Markdown post per
day, with site photos and field notes. Built by `build.py`, deployed by GitHub
Actions to **https://ncirrito.github.io/towr-log/** on every push to `main`.

Public, no login. A separate Claude-artifact version of the log exists
(https://claude.ai/artifact/BX4Av2CHPja7fhjC6MQYhF) but this repo is the one that
gets shared.

## Layout

```
posts/            one Markdown file per day: YYYY-MM-DD-<site-slug>.md
photos/<date>/    original photos for that day (any size; never modified)
templates/index.html   the single page template ({{INDEX}}, {{FEED}}, {{STATS}}, ...)
build.py          renders posts + photos -> _site/   (python build.py --serve to preview)
new_post.py       scaffolds a new day's post and copies photos in
.github/workflows/pages.yml   pip install -r requirements.txt, build, deploy
_site/            build output, gitignored
```

## Post format

```markdown
---
title: Night 1 was a success
date: 2026-11-25
day: 1
site: El Capitán State Beach
author: Nick
photos:
  - file: 2026-11-25/01-tower-dusk.jpg
    caption: TOWR set up in the bluff-top lot at dusk.
---

Notes in Markdown. Blank lines separate paragraphs.
```

- `date` is required; everything else is optional.
- `photos[].file` is relative to `photos/`; the build fails loudly if one is missing.
- Quote captions that contain a colon (YAML).
- Entries sort newest first by `date`, then `day`.

## Adding a day

```bash
python new_post.py --site "Refugio State Beach" --day 2 IMG_1.jpg IMG_2.jpg
# edit posts/<date>-refugio-state-beach.md: write notes, fill captions
git add -A && git commit -m "Day 2: Refugio" && git push
```

Photos are numbered in the order given on the command line. The site shows them in
front-matter order, so reorder the `photos:` list to change the layout.

## Build details

- `build.py` writes 1800 px web copies and 900 px thumbnails of every referenced
  photo into `_site/photos/` (JPEG q85, EXIF orientation applied). Originals in
  `photos/` are untouched and committed as-is, so full-size phone photos are fine.
- Portrait photos (h > 1.15 w) get the `tall` class and span two grid rows.
- Markdown is rendered with the `smarty` extension (curly quotes, dashes).
- The page is one HTML file: light/dark via `prefers-color-scheme`, a lightbox on
  click, a trip index that anchors to `#<post-slug>`. All CSS and JS live in
  `templates/index.html`; `build.py` only does string substitution on the
  `{{PLACEHOLDER}}` tokens.
- Fonts are the system stack (no web fonts); the user asked for a plain look, so keep it that way.
- Palette is earthy by request: sand background, driftwood text, kelp-green accent (site names, title), rust for day labels and the quote bar, sea blue-gray in the coastline band under the masthead. Dark mode is the warm-brown version of the same set.

## Local environment

System Python on this Mac refuses `pip install` (PEP 668). Use a venv:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python build.py --serve     # http://localhost:8000
```

A local build is optional; GitHub Actions builds on push.

## Hosting notes

- Pages source is **GitHub Actions** (set once in repo Settings > Pages). If a
  workflow run fails at `actions/configure-pages`, that setting was lost.
- The `gh` CLI is not installed on this Mac (Homebrew refuses under the current
  Command Line Tools). Push over SSH; the key is already set up for `ncirrito`.
- Public Actions status without auth:
  `curl -s https://api.github.com/repos/ncirrito/towr-log/actions/runs?per_page=1`

## Conventions

- Keep the site a single page. Add per-post pages only if the log grows past
  roughly 30 entries.
- Don't commit `_site/`.
- Site names: use the official park name (e.g. "El Capitán State Beach"); the index
  and stats count distinct `site` strings.
