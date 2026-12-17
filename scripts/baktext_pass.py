#!/usr/bin/env python3
"""MC 13529 (M13 W2) — the BAKTEXTEN harvest runner (PLAN-M13 REV 3 §3).

Runs FLEET-side on VM350, never inside the app, mirroring ai_rek_pass.py:
reads a sha-verified `mode=ro` copy of the live DB and WRITES NO DATABASE —
its only artifact is the PACK (L13) + a report (L14). The pure gates ride
`scripts/baktext_laws.py`, the two lanes + the status map ride
`scripts/baktext_lanes.py` (split by concern, the ai_rek_lane.py seam; both
are re-exported here so the runner keeps ONE import surface). Every external
touch is an injectable seam — the whole contract tests with zero network
(fixture transports; a transport spy proves it, §9 R9).

Usage (the §3 CLI):
  python3 scripts/baktext_pass.py --lane adlibris --db <copy.db> [--limit N]
        [--offline] [--report PATH] [--pack PATH]
Runtime: /usr/bin/python3 — `python-requests` (L10) lives there, the repo
.venv has NONE (nor in requirements*.txt — W2 DoD), so the live client is
imported LAZILY inside _requests_transport(); the offline legs never reach
it. --offline reading (L14): the WHOLE pipeline runs against a SCRATCH COPY
of the DB (the original is only ever read to copy it), the report says
`writes=0`, and no live client is ever built — the offline transport refuses
at first call. Offline means zero network AND zero database writes, anywhere.
"""
import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import time
import urllib.parse
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import auth                                   # utcnow_iso shape (R7)
from app.enrich_libris import XSEARCH_ENDPOINT         # the ONE libris host
from scripts import baktext_laws as laws               # noqa: F401 (surface)
from scripts.baktext_lanes import (                    # one import surface
    ADLIBRIS_PAGE, EXTRACTORS, _pack_row, classify, extract_adlibris,
    extract_libris)                                   # noqa: F401 (surface)

RUNNER_LANES = ("adlibris", "libris")     # bokus-vm120 is vocabulary only:
#                                 its server HTML is an empty SPA shell (L12)
PACING_S = 1.2                            # L10 (T1's measured value > 1 s)
WAVE_BUDGET_S = 60 * 60                   # L14 wave wall budget
# L10: desktop Chrome UA + Accept-Language sv-SE (T1 finding 1: curl 429s on
# EVERY hit, this client answers 200). The app's own USER_AGENT is neither
# reused nor changed. GET-only, keyless, login-free, no cookies (L12).
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                         "AppleWebKit/537.36 (KHTML, like Gecko) "
                         "Chrome/131.0.0.0 Safari/537.36",
           "Accept-Language": "sv-SE"}
OUT_ENV = "BAKTEXT_OUT_DIR"
OUT_DEFAULT = ("/home/claudecode/Hemsidor/.audits/"
               "202612161330-baktext-m13/out")


class TransportFailed(Exception):
    """Connect error / timeout — a `wall` per the L1 status map, and the
    host is blocklisted for the rest of the wave, never retried (L11)."""


class LiveTransportRefused(Exception):
    """--offline never makes a live call: the refusing transport says so."""


def _requests_transport():
    """The ONLY live transport (L10). Lazy import: requests is NOT in the
    repo .venv, the runner runs under /usr/bin/python3; offline legs inject
    a fixture transport instead — this factory is the spy's other proof."""
    import requests

    def get(url, headers=None):
        r = requests.get(url, headers={**HEADERS, **(headers or {})},
                         timeout=30, allow_redirects=True)   # GET-only (L12)
        return {"status": int(r.status_code), "body": r.content,
                "final_url": str(r.url)}
    return get


def _offline_transport(url, headers=None):
    raise LiveTransportRefused(f"--offline gör inga live-anrop: {url}")


# ── the wave (L1 scope + exclusion, L10 pacing, L11 blocklist, L13 pack) ────
def scope_rows(db_path):
    """L1 verbatim scope — the missing-field set read FRESH at wave start,
    never a row count, never an OFFSET, never a paging cursor. WHERE + ORDER
    BY id are the law, untouched; book_key and baktext_checked ride along as
    the pack/marker inputs. The DB is opened `mode=ro`: the runner writes no
    DB in ANY mode — the pack is the idempotency seam (a crashed pre-apply
    wave re-fetches; markers land only at apply, §5)."""
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            "SELECT id, isbn13, title, format, book_key, baktext_checked "
            "FROM book WHERE isbn13 IS NOT NULL AND baktext IS NULL "
            "ORDER BY id").fetchall()
    finally:
        conn.close()
    keys = ("id", "isbn13", "title", "format", "book_key", "baktext_checked")
    return [dict(zip(keys, r)) for r in rows]


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run_wave(db_path, lane, *, transport, pack_path=None, report_path=None,
             limit=None, budget_s=WAVE_BUDGET_S, sleep=time.sleep,
             clock=time.monotonic, ts=None, say=lambda line: None):
    """One lane wave end-to-end; returns the L14 report. `transport` is the
    ONE external seam (fixture transports in tests, _requests_transport()
    in live waves); `sleep`/`clock` ride the pacing and budget legs."""
    ts = ts or auth.utcnow_iso()
    db_sha = _sha256(db_path)
    rows = scope_rows(db_path)
    scope = [r for r in rows if laws.lane_keeps(r["baktext_checked"], lane)]
    excluded_terminal = len(rows) - len(scope)
    unattempted = []
    if limit is not None and len(scope) > limit:
        unattempted += [r["id"] for r in scope[limit:]]
        scope = scope[:limit]

    fetches, last_hit, blocklist, seen, pack = 0, {}, set(), {}, []
    started = clock()

    def fetch(url, headers=None):
        nonlocal fetches
        host = urllib.parse.urlsplit(url).netloc
        prev = last_hit.get(host)
        if prev is not None:                       # L10 courtesy pacing
            gap = clock() - prev
            if gap < PACING_S:
                sleep(PACING_S - gap)
        try:
            resp = transport(url, headers)
        except TransportFailed:
            last_hit[host] = clock()
            raise
        except Exception as e:                     # connect/timeout → wall
            last_hit[host] = clock()
            raise TransportFailed(f"{type(e).__name__}: {e}") from e
        fetches += 1
        last_hit[host] = clock()
        return resp

    lane_host = urllib.parse.urlsplit(
        ADLIBRIS_PAGE.format(isbn="") if lane == "adlibris"
        else XSEARCH_ENDPOINT).netloc
    for row in scope:
        if clock() - started > budget_s:            # L14 wall budget
            unattempted.append(row["id"])
            continue
        if lane_host in blocklist:
            unattempted.append(row["id"])          # L11: never reached
            continue
        try:
            outcome = EXTRACTORS[lane](row, fetch, seen)
        except TransportFailed:
            outcome = {"verdict": "wall"}
        verdict = outcome["verdict"]
        if verdict == "wall":
            verdict = laws.next_wall_token(row["baktext_checked"], lane)
            blocklist.add(lane_host)
        pack.append(_pack_row(row, lane, ts, verdict,
                              text=outcome.get("text"),
                              url=outcome.get("url"),
                              isbn_echoed=outcome.get("isbn_echoed"),
                              format_proven=outcome.get("format_proven")))

    counts = Counter(r["verdict"] for r in pack)
    report = {"lane": lane, "ts": ts, "db_sha256": db_sha, "writes": 0,
              "limit": limit, "budget_s": budget_s,
              "scope_rows": len(scope),
              "excluded_terminal": excluded_terminal, "fetches": fetches,
              "counts": dict(counts),
              "counts_parse": ("Counter(verdict) over pack rows (jsonl at "
                               f"{pack_path}); unattempted = scope rows "
                               "without a pack row (blocklist/budget/"
                               "limit-cut)"),
              "unattempted_ids": unattempted, "unattempted": len(unattempted)}
    if pack_path:
        Path(pack_path).parent.mkdir(parents=True, exist_ok=True)
        with open(pack_path, "w", encoding="utf-8") as fh:
            for r in pack:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    if report_path:
        Path(report_path).parent.mkdir(parents=True, exist_ok=True)
        Path(report_path).write_text(
            json.dumps(report, ensure_ascii=False, indent=1),
            encoding="utf-8")
    say(f"BAKTEXT {lane}: scope={len(scope)} fetches={fetches} "
        + " ".join(f"{v}={counts[v]}" for v in sorted(counts))
        + f" unattempted={len(unattempted)} writes=0")
    return report


def main(argv=None, *, transport=None):
    ap = argparse.ArgumentParser(
        description="M13 BAKTEXTEN harvest runner (offline-first, "
                    "writes no database)")
    ap.add_argument("--lane", required=True, choices=RUNNER_LANES)
    ap.add_argument("--db", required=True,
                    help="sha-verified mode=ro COPY of the live DB")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--offline", action="store_true",
                    help="run the WHOLE pipeline against a scratch copy, "
                         "writes=0, and never make a live call")
    ap.add_argument("--report", default=None,
                    help="default $BAKTEXT_OUT_DIR/<lane>-report.json")
    ap.add_argument("--pack", default=None,
                    help="default $BAKTEXT_OUT_DIR/packs/<lane>.jsonl")
    args = ap.parse_args(argv)
    out = Path(os.environ.get(OUT_ENV) or OUT_DEFAULT)
    db = Path(args.db)
    if args.offline and out == Path(OUT_DEFAULT) and \
            not (args.pack and args.report):                  # gate F-3
        ap.error(f"--offline skriver EJ över den skyddade wave-katalogen "
                 f"{out / 'packs'} (där ligger de riktiga packen) — "
                 f"ange --pack OCH --report, eller BAKTEXT_OUT_DIR åt "
                 f"minstone en av dem, någon annanstans")
    scratch, run_db, run_transport = None, db, transport
    if args.offline:
        scratch = Path(tempfile.mkdtemp(prefix="baktext-scratch-"))
        run_db = scratch / db.name
        shutil.copy2(db, run_db)                   # original ONLY ever copied
        run_transport = run_transport or _offline_transport
    elif run_transport is None:
        run_transport = _requests_transport()
    try:
        run_wave(run_db, args.lane, transport=run_transport,
                 pack_path=args.pack or str(out / "packs" /
                                            f"{args.lane}.jsonl"),
                 report_path=args.report or str(
                     out / f"{args.lane}-report.json"),
                 limit=args.limit)
    finally:
        if scratch is not None:
            shutil.rmtree(scratch, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
