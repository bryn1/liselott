#!/usr/bin/env python3
"""MC 13529 (M13 W2) — the BAKTEXTEN apply program (PLAN-M13 REV 3 §5).

The ONE write lane of M13, run INSIDE the vm106 guest as appsvc (the
`baktext_ship.sh` payload, the wave15_ship.sh shape — no owner cookie, no
owner form, no session anywhere in M13). It applies ONE pack per wave W4–W7:

  1. in-guest backup FIRST (`liselott.db.bak-baktext-<UTC>Z`), integrity ok
     asserted before anything is touched;
  2. ONE transaction, two guarded statements per pack row, BOTH keyed
     `id + isbn13 + baktext IS NULL`. `book_key` is NOT in the guard (F-6:
     redigera.spara_redigera recomputes it on every owner save — keying it
     let one title keystroke abort a whole wave). The MARK lands first (the
     row still satisfies `baktext IS NULL` at that moment; the store then
     flips it under the same guard), REPLACE semantics via
     baktext_laws.token_merge (N-9 — the REV-2 TRIM-append is DEAD: a
     re-apply grew `adlibris,libris` to `adlibris,libris,adlibris` with
     rowcount 1 and NO guard fired). Any guard mismatch aborts ALL —
     rollback, nothing lands (the MC 12646 idiom; reachable only by an
     isbn-move or a re-apply, neither of which is a title edit);
  3. fresh `mode=ro` read-back: stored count == expected, every written
     row's `baktext_isbn == isbn13`, every reported token landed, AT MOST
     ONE token per lane per row (the N-9 leg), `updated`/`book_key`
     unchanged on those ids (R7/F-6), integrity ok.

`updated` and `book_key` sit in NO SET-list — the guard-free columns the
machine fill never touches. When `baktext_ship.sh` bakes the payload it
PREPENDS `LANE = …`, `PACK = …`, `DB_PATH = …` above this body; the argv
form is the offline/test shape (tests/test_baktext_harvest.py).
"""
import argparse
import json
import shutil
import sqlite3
import sys
import types
from datetime import datetime, timezone
from pathlib import Path

if "LAWS_SRC" in globals():
    # THE SHIP SHAPE (gate F-1b): baktext_ship.sh bakes LANE/PACK/DB_PATH/
    # LAWS_SRC as Python literals above this body and runs it as a plain
    # /tmp file — the guest has NO `scripts` package, so the §5 marker
    # grammar arrives as the baked string (one source: baktext_laws.py's
    # anchored section, read by apply_laws_source at bake time).
    laws = types.ModuleType("baktext_laws")
    exec(compile(LAWS_SRC, "baktext_laws.py (5-apply-laws)", "exec"),
         laws.__dict__)
else:
    # THE REPO SHAPE (offline/test runs of scripts/baktext_apply.py direct):
    # the normal package import.
    ROOT = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(ROOT))
    from scripts import baktext_laws as laws


class ApplyRefused(Exception):
    """A guard mismatch: the whole wave rolls back, NOTHING lands."""


class LandedDrift(Exception):
    """The post-commit mode=ro read-back disagreed — the wave LANDED. The
    read-back has run INSIDE the transaction since F-2, so this is the tiny
    leftover window AFTER commit; the alarm names what happened, never a
    rollback that did not."""


def _utc_z():
    return datetime.now(timezone.utc).strftime("%Y%m%d%H%M%SZ")


def apply_pack(conn, lane, rows):
    """The §5 transaction body (caller owns BEGIN/COMMIT/ROLLBACK). Every
    statement is guarded `id + isbn13 + baktext IS NULL`; rowcount != 1 is
    a mismatch and aborts all (F-6 guard law, N-9 marker law)."""
    if lane not in laws.LANES:
        raise ApplyRefused(f"lane {lane!r} utanför §5-ordlistan")
    cur = conn.cursor()
    for row in rows:
        rid, isbn, verdict = row["id"], row["isbn13"], row["verdict"]
        current = cur.execute("SELECT baktext_checked FROM book WHERE id=?",
                              (rid,)).fetchone()
        if current is None:
            raise ApplyRefused(f"rad {rid} saknas — aborta allt")
        marked = cur.execute(
            "UPDATE book SET baktext_checked=? "
            "WHERE id=? AND isbn13=? AND baktext IS NULL",
            (laws.token_merge(current[0], lane, verdict), rid, isbn))
        if marked.rowcount != 1:
            raise ApplyRefused(f"mark-vakt sa {marked.rowcount} for rad {rid}")
        if verdict == "ok":
            saved = cur.execute(
                "UPDATE book SET baktext=?, baktext_source=?, "
                "baktext_isbn=?, baktext_url=?, baktext_ts=? "
                "WHERE id=? AND isbn13=? AND baktext IS NULL",
                (row["text"], lane, isbn, row.get("url"), row["ts"],
                 rid, isbn))
            if saved.rowcount != 1:
                raise ApplyRefused(f"store-vakt sa {saved.rowcount} for "
                                   f"rad {rid}")


def pre_state(db_path, ids):
    """`updated` + `book_key` per id BEFORE the wave — the read-back's
    untouched-columns evidence (R7/F-6)."""
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        return {r[0]: (r[1], r[2]) for r in conn.execute(
            f"SELECT id, updated, book_key FROM book "
            f"WHERE id IN ({','.join('?' * len(ids))})", tuple(ids))} \
            if ids else {}
    finally:
        conn.close()


def verify_readback(db_path, lane, rows, before):
    """§5 step 3 over a FRESH mode=ro connection — the runner's own claim is
    never the evidence; these asserts are."""
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        if conn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ApplyRefused("integrity_check efter applicationen")
        return check_state(conn, lane, rows, before)
    finally:
        conn.close()


def check_state(conn, lane, rows, before):
    """The §5 read-back asserts over ANY live connection. F-2 law (gate
    DA-verdict-w2): they run INSIDE the transaction BEFORE COMMIT — a
    poisoned `ok` row (null/whitespace text) then aborts the whole wave
    instead of committing a TERMINAL `lane:ok` token over no text while the
    alarm lies about rolling back. The post-commit mode=ro pass below is
    belt-and-braces on top, never the first line of defence."""
    stored = [r for r in rows if r["verdict"] == "ok"]
    got = conn.execute(
        f"SELECT COUNT(*) FROM book WHERE baktext IS NOT NULL AND id "
        f"IN ({','.join('?' * len(rows))})",
        tuple(r["id"] for r in rows)).fetchone()[0]
    if got != len(stored):
        raise ApplyRefused(f"lagrade {got} != forvantade {len(stored)}")
    for row in rows:
        checked, isbn13, text = conn.execute(
            "SELECT baktext_checked, isbn13, baktext FROM book "
            "WHERE id=?", (row["id"],)).fetchone()
        tokens = [t for t in (checked or "").split(",") if t]
        own = [t for t in tokens
               if t.split(":", 1)[0] == lane]
        if len(own) != 1 or own[0] != f"{lane}:{row['verdict']}":
            raise ApplyRefused(f"token landade inte/landade dubbelt "
                               f"for rad {row['id']}")
        if before.get(row["id"]) != _state_of(conn, row["id"]):
            raise ApplyRefused(f"updated/book_key rorde sig for rad "
                               f"{row['id']}")
        if row["verdict"] == "ok":
            proven = conn.execute(
                "SELECT baktext_isbn, baktext_source FROM book "
                "WHERE id=?", (row["id"],)).fetchone()
            if proven != (isbn13, lane) or text is None or \
                    text.strip() == "":
                raise ApplyRefused(f"provenans fel for rad {row['id']}")
    return {"stored": got, "marked": len(rows),
            "lane": lane, "tokens_unique_per_lane": True}


def _state_of(conn, rid):
    return conn.execute("SELECT updated, book_key FROM book WHERE id=?",
                        (rid,)).fetchone()


def run_apply(db_path, lane, rows, *, backup=True):
    """Backup → guarded transaction → fresh-RO read-back; returns the
    receipt (or raises ApplyRefused with NOTHING written)."""
    ids = [r["id"] for r in rows]
    before = pre_state(db_path, ids)
    if backup:
        db = Path(db_path)
        shutil.copy2(db, db.with_name(
            f"{db.name}.bak-baktext-{_utc_z()}"))
    conn = sqlite3.connect(db_path)
    conn.isolation_level = None
    try:
        if conn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ApplyRefused("integrity_check FORE applicationen")
        conn.execute("BEGIN IMMEDIATE")
        try:
            apply_pack(conn, lane, rows)
            check_state(conn, lane, rows, before)   # F-2: BEFORE COMMIT
            conn.execute("COMMIT")
        except (ApplyRefused, ValueError, IndexError, KeyError,
                TypeError) as e:
            conn.execute("ROLLBACK")
            raise ApplyRefused(f"{type(e).__name__}: {e}") from e
    finally:
        conn.close()
    try:
        return verify_readback(db_path, lane, rows, before)
    except ApplyRefused as e:
        raise LandedDrift(str(e)) from e


def main(argv=None):
    ap = argparse.ArgumentParser(description="M13 BAKTEXTEN apply (§5) — "
                                             "one guarded wave")
    ap.add_argument("--db", default=globals().get("DB_PATH"))
    ap.add_argument("--lane", default=globals().get("LANE"))
    ap.add_argument("--pack", default=None,
                    help="pack .jsonl (omitted when the payload baked PACK)")
    ap.add_argument("--no-backup", action="store_true",
                    help="test shape only — the live §5 lane ALWAYS backs up")
    args = ap.parse_args(argv)
    rows = globals().get("PACK")
    if rows is None:
        if not args.pack:
            ap.error("--pack kravs (payloaden bakade inte PACK)")
        rows = [json.loads(ln) for ln in
                Path(args.pack).read_text(encoding="utf-8").splitlines()
                if ln.strip()]
    if not args.db or not args.lane:
        ap.error("--db/--lane kravs (payloaden bakade inte DB_PATH/LANE)")
    try:
        receipt = run_apply(args.db, args.lane, rows,
                            backup=not args.no_backup)
    except ApplyRefused as e:
        print(f"ALARM apply avvisad — rullat tillbaka, inget landat: {e}",
              file=sys.stderr)
        return 1
    except LandedDrift as e:
        print(f"ALARM KVITT LANDAT — readback efter commit avviker: {e}",
              file=sys.stderr)
        return 2
    print(json.dumps(receipt, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
