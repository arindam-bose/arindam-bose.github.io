#!/usr/bin/env python3
"""Write the gallery pages (art.jemdoc, photography.jemdoc) from the image folders.

Files are named like 2016-09-26_01-49-47_UTC.jpg or ..._UTC_2.jpg (Instagram
export). Files sharing a timestamp are one post: the page shows one tile per
post (newest first) with a count badge, and the lightbox steps through every photo.
"""
import os
import re
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))

GALLERIES = [
    # (page, image folder, page title, heading)
    ("art", "images/art", "Art", "Art"),
    ("photography", "images/photography", "Photography", "Photography"),
]

NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})_(\d{2}-\d{2}-\d{2})_UTC(?:_(\d+))?\.(jpe?g|png|mp4)$", re.I)


def posts(folder):
    """Group files into posts (same timestamp = one Instagram post), newest first."""
    groups = {}
    for f in os.listdir(os.path.join(ROOT, folder)):
        m = NAME.match(f)
        if not m:
            continue
        day, time, part, ext = m.groups()
        groups.setdefault(day + "_" + time, []).append((int(part or 0), f, day, ext.lower()))
    return [sorted(groups[k]) for k in sorted(groups, reverse=True)]


def tile(folder, f, day, ext, label, n, total):
    """One link. The first photo of a post is its visible cover; the rest are
    hidden on the page but still reachable in the lightbox."""
    src = "%s/%s" % (folder, f)
    date = datetime.strptime(day, "%Y-%m-%d").strftime("%-d %b %Y")
    cls, extra = "photo", ""
    if total > 1:
        extra = ' data-part="%d / %d"' % (n, total)
        if n == 1:
            cls += " group"
            extra += ' data-count="%d"' % total
        else:
            extra += " hidden"
    attrs = 'class="%s" href="%s" title="%s"%s' % (cls, src, date, extra)
    if n > 1:  # Hidden: nothing to load until the lightbox opens it.
        return "<a %s></a>" % attrs
    if ext == "mp4":
        return ('<a %s><video src="%s#t=0.1" muted playsinline preload="metadata">'
                '</video></a>' % (attrs, src))
    return '<a %s><img src="%s" alt="%s, %s" loading="lazy" /></a>' % (attrs, src, label, date)


def main():
    for page, folder, title, heading in GALLERIES:
        lines = [
            "# jemdoc: menu{MENU}{%s.html}, notime, title{%s | Arindam Bose}, "
            "addjs{js/lightbox}" % (page, title),
            "= %s" % heading,
            "",
            "~~~",
            "{}{raw}",
            '<div class="photo-grid gallery" data-lightbox="">',
        ]
        for post in posts(folder):
            for n, (_, f, day, ext) in enumerate(post, 1):
                lines.append(tile(folder, f, day, ext, title, n, len(post)))
        lines += ["</div>", "~~~", ""]
        with open(os.path.join(HERE, page + ".jemdoc"), "w") as out:
            out.write("\n".join(lines))


if __name__ == "__main__":
    main()
