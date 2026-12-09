# -*- coding: utf-8 -*-
"""
One photo of the town on every city page.

The migrated city pages carried a stock air-conditioner picture and nothing of
the place they are about. Each one now gets a photo of a landmark in that town,
taken from Wikimedia Commons under a licence that allows commercial reuse
(public domain, CC0, CC BY or CC BY-SA). Those licences require a credit, so
the author, the licence and a link to the file page are printed under the
photo - leaving them out would break the licence.

The photos are kept in `_source/city-images.json` (one entry per page path)
and the files themselves in `assets/img`. Kept out of content.json so the
WordPress extract stays exactly as it was crawled.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
_DATA = os.path.join(os.path.dirname(HERE), "_source", "city-images.json")
PHOTOS = json.load(open(_DATA, encoding="utf-8")) if os.path.exists(_DATA) else {}


def _slot(body):
    """
    Index to insert at: just before the second section heading, so the photo
    closes the opening section (intro, and the price table where price_first
    put it) instead of pushing the prices down. Pages with a single heading
    get it before that one; pages with none, after the first paragraph.
    """
    seen = 0
    for i, b in enumerate(body):
        if b.get("type") == "heading" and b.get("level") == 2:
            seen += 1
            if seen == 2:
                return i
    for i, b in enumerate(body):
        if b.get("type") == "heading" and b.get("level") == 2 and i > 0:
            return i
    for i, b in enumerate(body):
        if b.get("type") == "paragraph":
            return i + 1
    return 0


def block_for(path, asset_url, dims):
    """The figure block for a page, or None if the page has no photo."""
    entry = PHOTOS.get(path)
    if not entry:
        return None
    w, h = dims(asset_url(entry["file"]))
    block = {"type": "figure", "src": asset_url(entry["file"]),
             "alt": entry["alt"], "caption": entry["caption"],
             "author": entry["author"], "license": entry["license"],
             "license_url": entry.get("license_url"), "source": entry["source"],
             "width": w, "height": h}
    if entry.get("file_small"):
        sw, _ = dims(asset_url(entry["file_small"]))
        block["srcset"] = "%s %dw, %s %dw" % (asset_url(entry["file_small"]), sw or 480,
                                              block["src"], w)
    return block


def add(body, path, asset_url, dims):
    """Return the body with the town photo in place (once)."""
    if any(b.get("type") == "figure" for b in body):
        return body
    block = block_for(path, asset_url, dims)
    if not block:
        return body
    i = _slot(body)
    return body[:i] + [block] + body[i:]
