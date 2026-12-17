#!/usr/bin/env python3
"""MC 13529 (M13 W2) — the BAKTEXTEN lanes (PLAN-M13 REV 3 §3 L2..L9): the
status map, the two per-lane extractors and the PER-ROW gate chain. Split
out of scripts/baktext_pass.py (file hygiene; the ai_rek_lane.py seam),
re-exported there so the runner keeps ONE import surface.

L2 exact-keying: every URL is built ONLY from the row's own isbn13 — a
search result is never a source of text, nothing is ever looked up by title.
L3 identity is a NODE FIELD (baktext_laws), L9 fetches once per isbn but
gates EVERY row against its own format/title (N-7: the rows-6/7 twin replay
is plant P18). The byte ceiling is the imported enrich_http.MAX_FETCH (L7).
"""
import json
import urllib.parse

from app.enrich_http import MAX_FETCH                  # the ONE byte cap (L7)
from app.enrich_libris import XSEARCH_ENDPOINT         # the ONE libris host
from scripts import baktext_laws as laws

ADLIBRIS_PAGE = "https://www.adlibris.com/se/bok/{isbn}"     # L2, exact-keyed
# T1 finding 4's NAMED wall shape — the definition of "a checkpoint page":
CHECKPOINT_MARKERS = ("vercel.link/security-checkpoint",
                      "verifying your browser")


def classify(resp):
    """The L1 status map (N-5) over one response: 'ok' | 'notfound' | 'wall'.
    404/410 (redirect chains END there — the live transport follows
    redirects, the FINAL status is the answer) are TERMINAL notfound; 429,
    any 5xx and the checkpoint-carrying 200 are walls. Undefined statuses
    (403…, 3xx chain ends) read as wall: being refused is wall-shaped and
    this runner never argues with a wall — it never retries either (L11)."""
    status = int(resp["status"])
    if status in (404, 410):
        return "notfound"
    if status == 429 or status >= 500:
        return "wall"
    if 200 <= status < 300:
        body = resp.get("body") or b""
        text = (bytes(body)[:8192].decode("utf-8", "replace")
                if isinstance(body, (bytes, bytearray))
                else str(body)[:8192])
        # F-4 (gate): the checkpoint is DEFINED by its markers, not by one
        # casing — T1's captures came lowercase, other Vercel interstitials
        # ride title case; match the markers case-insensitively.
        if any(marker in text.casefold() for marker in CHECKPOINT_MARKERS):
            return "wall"
        return "ok"
    return "wall"


def _body_too_large(resp):
    """L7: an over-cap BODY is refused by the imported enrich_http ceiling,
    not by a re-declared one."""
    return len(resp.get("body") or b"") > MAX_FETCH


def _json_of(resp):
    try:
        return json.loads(bytes(resp["body"]).decode("utf-8"))
    except (ValueError, UnicodeDecodeError, TypeError):
        return None                    # an error screen/interstitial, no hit


def _pack_row(row, lane, ts, verdict, text=None, url=None, isbn_echoed=None,
              format_proven=None):
    """L13 pack row — the ONLY artifact: <id>, book_key (informational only,
    F-6), isbn13, cleaned text, source, isbn_echoed, url, ts, verdict,
    format_proven. No secret, cookie or personal note ever lands here."""
    return {"id": row["id"], "book_key": row["book_key"],
            "isbn13": row["isbn13"], "text": text, "source": lane,
            "isbn_echoed": isbn_echoed, "url": url, "ts": ts,
            "verdict": verdict, "format_proven": format_proven}


def _gated(row, bound):
    """The per-row gate chain over a BOUND artifact (fetched once per isbn,
    L9): title and format run with THIS row's own values; then cleanup →
    size → language (L8, F-4/F-7). A twin row with a contradicting format
    gets its OWN terminal refusal, it never inherits the sibling's text."""
    url, fmt = bound.get("url"), bound.get("format")
    if not laws.title_ok(row["title"], bound.get("title")):
        return "title-mismatch", url, fmt, None
    if not laws.format_ok(row["format"], fmt):
        return "format-mismatch", url, fmt, None
    cleaned, refuse = laws.l8_clean(bound["text"])
    if refuse:
        return refuse, url, fmt, None
    verdict = laws.l7_size(cleaned)
    if verdict != "store":
        return verdict, url, fmt, None
    accepted, _hard, _en = laws.language_check(cleaned)
    if not accepted:
        return "language", url, fmt, None
    return "ok", url, fmt, cleaned


def extract_adlibris(row, fetch, seen):
    """Page arm: one page per isbn (L2 exact-keyed), identity via the ld+json
    NODE FIELD (L3) — the verdict is from the L1 vocabulary."""
    isbn, url = row["isbn13"], ADLIBRIS_PAGE.format(isbn=row["isbn13"])
    if isbn not in seen:
        resp = fetch(url)
        kind = classify(resp)
        if kind != "ok":
            seen[isbn] = {"status": kind, "url": url}
        elif _body_too_large(resp):
            seen[isbn] = {"status": "size", "url": url}
        else:
            html_text = bytes(resp["body"]).decode("utf-8", "replace")
            bound = laws.bind_desc_node(laws.iter_ldjson(html_text), isbn)
            seen[isbn] = {"status": "isbn-mismatch", "url": url} if bound \
                is None else dict(bound, status="bound",
                                  url=resp.get("final_url") or url)
    seen_row = seen[isbn]
    if seen_row["status"] != "bound":
        return {"verdict": seen_row["status"], "url": seen_row.get("url")}
    verdict, url, fmt, text = _gated(row, seen_row)
    return {"verdict": verdict, "url": url, "format_proven": fmt,
            "text": text, "isbn_echoed": seen_row.get("isbn_echoed")}


def _libris_record_url(identifier):
    """The record is fetched from the CHOSEN hit's OWN identifier,
    http(s)://libris.kb.se/bib/<id> (VERIFIED shape); anything off the one
    named host resolves to no hit — the runner follows no foreign link."""
    parts = urllib.parse.urlsplit(str(identifier or ""))
    if parts.scheme not in ("http", "https") or \
            urllib.parse.urlsplit(XSEARCH_ENDPOINT).netloc != parts.netloc:
        return None
    return urllib.parse.urlunsplit(("https", parts.netloc, parts.path,
                                    "", ""))


def extract_libris(row, fetch, seen):
    """Libris arm: xsearch exact-hit selection (NEVER the top hit, N-2) →
    the hit's own identifier → record echo → label → per-row gates."""
    isbn = row["isbn13"]
    if isbn not in seen:
        url = (f"{XSEARCH_ENDPOINT}?" + urllib.parse.urlencode(
            {"format": "json", "query": isbn}))   # L2, AMEND-1 (the
        # enrich_libris.py:95 idiom: format=json + query=<isbn13> — the
        # plan-mistranscribed identifier=isbn: answers a NON-JSON body.
        resp = fetch(url)
        kind = classify(resp)
        if kind != "ok":
            seen[isbn] = {"status": kind, "url": url}
        elif _body_too_large(resp):
            seen[isbn] = {"status": "size", "url": url}
        else:
            seen[isbn] = {"status": "ok", "doc": _json_of(resp), "url": url}
    cache = seen[isbn]
    if cache["status"] != "ok":
        return {"verdict": cache["status"], "url": cache.get("url")}
    hit, refuse = laws.libris_select(cache["doc"], isbn, row["format"])
    if refuse:
        return {"verdict": refuse, "url": cache["url"]}
    rec_url = _libris_record_url(hit.get("identifier"))
    if rec_url is None:
        return {"verdict": "no-hit", "url": cache["url"]}
    records = cache.setdefault("records", {})
    rec = records.get(rec_url)
    if rec is None:
        resp = fetch(rec_url, {"Accept": "application/json"})
        kind = classify(resp)
        rec = {"status": kind} if kind != "ok" else (
            {"status": "size"} if _body_too_large(resp)
            else {"status": "ok", "doc": _json_of(resp)})
        records[rec_url] = rec
    if rec["status"] != "ok" or rec["doc"] is None:
        return {"verdict": rec.get("status", "wall"), "url": rec_url}
    if not laws.libris_record_echo(rec["doc"], isbn):
        return {"verdict": "isbn-mismatch", "url": rec_url}
    bound = {"text": laws.libris_label(rec["doc"]) or "",
             "title": laws.libris_record_title(rec["doc"])
             or str(hit.get("title") or ""),
             "format": laws.TYPE_PROVEN.get(hit["type"]),
             "url": rec_url,
             "isbn_echoed": isbn}
    verdict, url, fmt, text = _gated(row, bound)
    return {"verdict": verdict, "url": url, "format_proven": fmt,
            "text": text, "isbn_echoed": isbn}


EXTRACTORS = {"adlibris": extract_adlibris, "libris": extract_libris}
