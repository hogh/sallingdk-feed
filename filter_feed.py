#!/usr/bin/env python3
"""
Filters the Salling product feed:
- Excludes product_type starting with Dame or Herre
- Under Børn, excludes Tøj and Sko
"""

import urllib.request
import re
import sys

SOURCE = "https://feeds.datafeedwatch.com/62556/1da849292fd14069f33dfa777cde562c1bd6899d.xml"
OUTPUT = "sallingdk_feed.xml"

def should_keep(product_type: str) -> bool:
    if not product_type:
        return True

    decoded = (product_type
               .replace("&gt;", ">")
               .replace("&lt;", "<")
               .replace("&amp;", "&")
               .replace("&quot;", '"')
               .replace("&apos;", "'")
               .strip())

    parts = [p.strip() for p in decoded.split(">")]
    if not parts:
        return True

    top = parts[0].lower()

    if top in ("dame", "herre"):
        return False

    if top in ("børn", "born") and len(parts) >= 2:
        second = parts[1].lower()
        if second in ("tøj", "toj", "sko"):
            return False

    return True

def main():
    print("Downloading feed...", file=sys.stderr)
    with urllib.request.urlopen(SOURCE) as response:
        data = response.read().decode("utf-8", errors="replace")

    print(f"Downloaded {len(data):,} characters", file=sys.stderr)

    # Split into header + items + footer
    first_item = data.find("<item>")
    if first_item == -1:
        print("No items found", file=sys.stderr)
        sys.exit(1)

    header = data[:first_item]
    rest = data[first_item:]

    # Find all items
    items = re.findall(r"<item>.*?</item>", rest, flags=re.DOTALL)
    print(f"Found {len(items):,} items", file=sys.stderr)

    kept = []
    for item in items:
        m = re.search(r"<g:product_type>([^<]*)</g:product_type>", item)
        pt = m.group(1) if m else ""
        if should_keep(pt):
            kept.append(item)

    print(f"Kept {len(kept):,} items", file=sys.stderr)

    # Footer is everything after the last </item>
    last_item_end = rest.rfind("</item>")
    footer = rest[last_item_end + 7:] if last_item_end != -1 else "\n</channel>\n</rss>\n"

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(header)
        for item in kept:
            f.write(item)
        f.write(footer)

    print(f"Wrote {OUTPUT}", file=sys.stderr)

if __name__ == "__main__":
    main()
