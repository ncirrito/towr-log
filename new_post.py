#!/usr/bin/env python3
"""Start a new day's entry.

    python new_post.py --site "Refugio State Beach" --day 2 photo1.jpg photo2.jpg ...

Creates posts/<date>-<site-slug>.md with the front matter filled in, and copies
the photos into photos/<date>/ (numbered in the order given). Then open the .md,
write the notes under the --- block, add captions, and run build.py or push.
"""
import argparse
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def slug(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s or "entry"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("photos", nargs="*", help="image files to copy into photos/<date>/")
    ap.add_argument("--site", required=True, help="site name, e.g. 'Refugio State Beach'")
    ap.add_argument("--day", type=int, help="day number of the trip")
    ap.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD (default: today)")
    ap.add_argument("--title", default="", help="entry title (defaults to the site name)")
    ap.add_argument("--author", default="Nick")
    args = ap.parse_args()

    d = date.fromisoformat(args.date)
    post = ROOT / "posts" / f"{d.isoformat()}-{slug(args.site)}.md"
    if post.exists():
        raise SystemExit(f"{post} already exists; edit it instead")

    photo_dir = ROOT / "photos" / d.isoformat()
    photo_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    for i, src in enumerate(args.photos, 1):
        src = Path(src)
        dst = photo_dir / f"{i:02d}-{slug(src.stem)}{src.suffix.lower()}"
        shutil.copy2(src, dst)
        entries.append(f"  - file: {d.isoformat()}/{dst.name}\n    caption: \"\"")

    fm = [
        "---",
        f"title: {args.title or args.site}",
        f"date: {d.isoformat()}",
        f"day: {args.day}" if args.day else "day:",
        f"site: {args.site}",
        f"author: {args.author}",
        "photos:" + ("\n" + "\n".join(entries) if entries else " []"),
        "---",
        "",
        "Write the day's notes here. Blank lines separate paragraphs.",
        "",
    ]
    post.write_text("\n".join(fm), encoding="utf-8")
    print(f"Created {post.relative_to(ROOT)} with {len(entries)} photo(s) in photos/{d.isoformat()}/")


if __name__ == "__main__":
    main()
