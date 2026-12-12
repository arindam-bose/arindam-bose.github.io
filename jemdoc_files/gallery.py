#!/usr/bin/env python3
"""Write the gallery pages (art.jemdoc, photography.jemdoc) from the image folders.

Files are named like 2016-09-26_01-49-47_UTC.jpg or ..._UTC_2.jpg (Instagram
export). Posts are listed newest first; photos within one post keep their order.
"""
import os
import re
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))

GALLERIES = [
    # (page, image folder, page title, heading, instagram link)
    ("art", "images/art", "Art", "Art", "https://www.instagram.com/iadambose/"),
    ("photography", "images/photography", "Photography", "Photography",
     "https://www.instagram.com/iadamsgallery/"),
]

NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})_(\d{2}-\d{2}-\d{2})_UTC(?:_(\d+))?\.(jpe?g|png|mp4)$", re.I)


def entries(folder):
    items = []
    for f in os.listdir(os.path.join(ROOT, folder)):
        m = NAME.match(f)
        if not m:
            continue
        day, time, part, ext = m.groups()
        items.append((day + time, int(part or 0), f, day, ext.lower()))
    # Newest post first, then the post's photos in their own order.
    items.sort(key=lambda e: (-int(e[0].replace("-", "")), e[1]))
    return items


def tile(folder, f, day, ext, label):
    src = "%s/%s" % (folder, f)
    date = datetime.strptime(day, "%Y-%m-%d").strftime("%-d %b %Y")
    if ext == "mp4":
        return ('<a class="photo" href="%s" title="%s"><video src="%s#t=0.1" muted '
                'playsinline preload="metadata"></video></a>' % (src, date, src))
    return ('<a class="photo" href="%s" title="%s"><img src="%s" alt="%s, %s" '
            'loading="lazy" /></a>' % (src, date, src, label, date))


def main():
    for page, folder, title, heading, insta in GALLERIES:
        lines = [
            "# jemdoc: menu{MENU}{%s.html}, notime, title{%s | Arindam Bose}" % (page, title),
            "= %s" % heading,
            "",
            "Newest first. Also on [%s Instagram]." % insta,
            "",
            "~~~",
            "{}{raw}",
            '<div class="photo-grid gallery">',
        ]
        lines += [tile(folder, f, day, ext, title) for _, _, f, day, ext in entries(folder)]
        lines += ["</div>", "~~~", ""]
        with open(os.path.join(HERE, page + ".jemdoc"), "w") as out:
            out.write("\n".join(lines))


if __name__ == "__main__":
    main()
