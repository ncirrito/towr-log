# TOWR Field Log

Daily updates, site photos and field notes from the statewide TOWR deployment.
Live at https://ncirrito.github.io/towr-log/
A static site built by `build.py` and published with GitHub Pages on every push
to `main`.

## Posting a day

```bash
# 1. Start the entry and copy the day's photos in (numbered in the order given)
python new_post.py --site "Refugio State Beach" --day 2 ~/Desktop/IMG_1.jpg ~/Desktop/IMG_2.jpg

# 2. Open posts/<date>-<site>.md, write the notes below the --- block,
#    and fill in the photo captions.

# 3. Push. GitHub Pages rebuilds in about a minute.
git add -A && git commit -m "Day 2: Refugio" && git push
```

Or do it by hand: add a Markdown file to `posts/` and put the photos under
`photos/<date>/`. Any size of photo is fine. The build downsizes copies to 1800 px
for the site and never touches the originals.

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
  - file: 2026-11-25/02-beach-from-tower.jpg
    caption: "View from the tower: sandy beach, oil platforms on the horizon."
---

Notes go here. Blank lines separate paragraphs. Markdown works: **bold**,
links, lists.
```

`title`, `day`, `site`, `author` and `photos` are optional. Quote a caption that
contains a colon. Entries are listed newest first.

## Preview locally

```bash
pip install -r requirements.txt
python build.py --serve      # http://localhost:8000
```

## Hosting

`.github/workflows/pages.yml` builds `_site/` and deploys it. In the repo
settings, under **Pages**, set the source to **GitHub Actions** once.
