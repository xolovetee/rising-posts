#!/usr/bin/env python3
"""Find pages Google is suddenly showing more.

  rising.py NOW.csv BEFORE.csv [--min 50]    two exports: the newest 28 days, then the 28 days before that
  rising.py COMPARE.csv [--min 50]           one export made with Search Console's Compare option

Export from Search Console: Performance > Search results > Pages tab > Export > CSV, then use Pages.csv.
Plain Python 3.9+, nothing to install, nothing leaves the computer.
"""
import argparse
import csv
import io
import re
import sys
from pathlib import Path


def number(x):
    x = re.sub(r"[^\d.,]", "", x or "")
    if re.fullmatch(r"\d+,\d{1,2}", x):                          # 14,2 means 14.2 in many countries
        x = x.replace(",", ".")
    x = x.replace(",", "")
    return float(x) if x and x.count(".") < 2 else 0.0


def whole(x):
    """clicks and views are whole numbers: 5,400 and 5.400 and 5 400 are the same"""
    return int(re.sub(r"\D", "", re.sub(r"[.,]0?$", "", (x or "").strip())) or 0)


def read_text(path):
    """a file saved by Excel, Google Sheets or anything else, or a plain message"""
    try:
        raw = Path(path).expanduser().read_bytes()
    except OSError:
        sys.exit(f"STOPPED: I can't open {path}. Check the name and the folder.")
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16", "replace")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def table(path):
    """rows of a CSV with commas, semicolons or tabs, blank rows kept"""
    text = read_text(path)
    first = text.lstrip().split("\n")[0]
    csv.field_size_limit(10 ** 9)
    got = list(csv.reader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=first.count)))
    if got and not any(x.strip() for x in got[0]):
        sys.exit(f"STOPPED: the first line of {path} is empty. The column names go there.")
    return got


def rows(path):
    """(header, rows) with the header in lowercase"""
    got = [r for r in table(path) if any(x.strip() for x in r)]
    if len(got) < 2:
        sys.exit(f"STOPPED: {path} has no rows in it.")
    wide = len(got[0])
    return [h.lower() for h in got[0]], [(r + [""] * wide)[:wide] for r in got[1:]]


def columns(head, what):
    return [i for i, h in enumerate(head) if what in h]


def load(path):
    """{page: (views, clicks, position)}"""
    head, body = rows(path)
    v, c, p = (columns(head, x) for x in ("impressions", "clicks", "position"))
    if not v or not c:
        sys.exit(f"STOPPED: {path} needs Clicks and Impressions columns. Export the Pages tab.")
    return {r[0]: (whole(r[v[0]]), whole(r[c[0]]), number(r[p[0]]) if p else 0) for r in body}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("now")
    ap.add_argument("before", nargs="?")
    ap.add_argument("--min", type=int, default=50, help="skip pages shown fewer times than this")
    a = ap.parse_args()
    if a.before:
        now, before = load(a.now), load(a.before)
    else:
        head, body = rows(a.now)
        v, c, p = (columns(head, x) for x in ("impressions", "clicks", "position"))
        if len(v) < 2 or len(c) < 2:
            sys.exit("STOPPED: that's one period. Give me two files, or an export made with Compare.")
        pick = lambda n: {r[0]: (whole(r[v[n]]), whole(r[c[n]]), number(r[p[n]]) if len(p) > 1 else 0)
                          for r in body}
        now, before = pick(0), pick(1)
    up = []
    for page, (views, clicks, spot) in now.items():
        old_views, old_clicks, old_spot = before.get(page, (0, 0, 0))
        if views >= a.min and views > old_views and views >= old_views * 1.5:
            up.append((views - old_views, page, views, old_views, clicks, old_clicks, spot, old_spot))
    up.sort(reverse=True)
    total, old = sum(x[0] for x in now.values()), sum(x[0] for x in before.values())
    print(f"All pages: shown {old:,.0f} times before, {total:,.0f} now.")
    if old and total > old * 1.5:
        print("The whole site is up a lot. Check that both periods are the same number of days.")
    if total < old * 0.67:
        print("The whole site is down a lot. Check that the newest file came first.")
    print(f"{len(up)} rising (up by half or more, shown at least {a.min} times)\n")
    for _, page, v1, v0, c1, c0, s1, s0 in up:
        times = f"{v1 / v0:.1f}x" if v0 else "new"
        near = "  ON THE EDGE OF PAGE 1" if 8 <= s1 <= 20 else ""
        few = "  SEEN A LOT, CLICKED LITTLE" if 0 < s1 <= 10 and c1 / v1 < 0.01 else ""
        print(f"{page}\n  shown {v0:,.0f} > {v1:,.0f} ({times})  clicks {c0:,.0f} > {c1:,.0f}  "
              f"spot {f'{s0:.0f}' if s0 else 'none'} > {f'{s1:.0f}' if s1 else 'none'}{near}{few}")


if __name__ == "__main__":
    main()
