"""The cover_source CHECK migration (s3 §9 open finding, closed by S5's UI).

A CHECK constraint is baked into SQLite at CREATE TABLE: widening the
cover_source vocabulary to 'manual-url' (the OQ-2 ruling, commit 7eee210)
changed app/schema.sql but cannot touch a table that already exists. s3
flagged it honestly — "any pre-existing DB needs recreation before S5's UI can
use the helper" — and S5 is that UI, so this stage ships the NAMED, TESTED
migration instead of a recreation runbook. Copy-of-existing-state semantics:
the fixture below is a DB built with the PRE-7eee210 DDL and rows already in
it; the migration runs against THAT, never against a fresh DB.

The legs: the widened value is accepted after migrate (before: IntegrityError
— the RED this test was written against); every row, id and link survives the
rebuild; the book indexes come back (DROP TABLE takes them with it); re-run is
a no-op (idempotent); a DB already on the new schema is not rewritten; and an
unknown column shape ABORTS LOUDLY rather than silently dropping data.

MC 12733 (M12 W1) adds the STATUS widening — ('read','wishlist') → +
'reading','aborted' — on the SAME entry mechanism and the SAME legs (below,
in this file's own idiom): the widened value rejected before / accepted after,
the STATUS entry firing ALONE on the live shape (cover already widened), and
the F-F index-restore re-run leg (the rebuild commits before the restore; the
schema re-run is now UNCONDITIONAL, so a crash in that gap self-heals).
"""
import re
import sqlite3

import pytest

from app import db
from app.db import init_db

# The two affected tables EXACTLY as they were before 7eee210 (git show
# 7eee210^:app/schema.sql) — the historical state under migration. The rest of
# the schema arrives through the real init_db (IF NOT EXISTS leaves these old
# tables alone — which is precisely the bug: executescript never widens them).
OLD_BOOK_DDL = """
CREATE TABLE book (
  id INTEGER PRIMARY KEY, title TEXT NOT NULL, isbn13 TEXT, isbn10 TEXT,
  year INTEGER, format TEXT NOT NULL CHECK (format IN ('bok','ljudbok')),
  date_read TEXT,
  read_year INTEGER NOT NULL,
  rating INTEGER CHECK (rating BETWEEN 1 AND 5),
  notes TEXT,
  cover_path TEXT, cover_source TEXT CHECK (cover_source IN ('libris','googlebooks','openlibrary','manual')),
  status TEXT NOT NULL DEFAULT 'read' CHECK (status IN ('read','wishlist')),
  book_key TEXT NOT NULL UNIQUE,
  tried_providers TEXT,
  enrich_fail INTEGER NOT NULL DEFAULT 0,
  created TEXT NOT NULL, updated TEXT NOT NULL);
"""
OLD_CANDIDATE_DDL = """
CREATE TABLE candidate (id INTEGER PRIMARY KEY, title TEXT NOT NULL, author_name TEXT, isbn13 TEXT,
  year INTEGER, cover_path TEXT, cover_source TEXT CHECK (cover_source IN ('libris','googlebooks','openlibrary','manual')),
  fetched_at TEXT NOT NULL);
"""


def old_seeded_db(path):
    """A pre-existing, SEEDED DB in the old shape (copy-of-existing-state).
    The rest of the schema arrives through the RAW schema.sql script — NOT
    through init_db, because init_db now also MIGRATES, and this fixture must
    stop at the exact pre-migration state the legs start from."""
    conn = sqlite3.connect(path)
    conn.executescript(OLD_BOOK_DDL + OLD_CANDIDATE_DDL)
    conn.execute("INSERT INTO book (id, title, format, read_year, book_key,"
                 " cover_source, created, updated) VALUES"
                 " (1, 'Nattfjärden', 'bok', 2025, 'key-nattfjarden', 'openlibrary',"
                 " '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')")
    conn.execute("INSERT INTO book (id, title, format, read_year, book_key,"
                 " created, updated) VALUES"
                 " (2, 'Goda natten Agda', 'bok', 2026, 'key-agnes',"
                 " '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')")
    conn.execute("INSERT INTO candidate (id, title, author_name, fetched_at)"
                 " VALUES (1, 'Kandidat', 'Författare', '2026-01-01T00:00:00Z')")
    conn.commit()
    conn.executescript(db.SCHEMA_PATH.read_text(encoding="utf-8"))
    return conn


def stored_ddl(conn, table):
    return conn.execute("SELECT sql FROM sqlite_master WHERE type='table'"
                        " AND name = ?", (table,)).fetchone()[0]


def test_widened_value_is_rejected_before_and_accepted_after(tmp_path):
    conn = old_seeded_db(tmp_path / "liselott.db")
    with pytest.raises(sqlite3.IntegrityError):    # the s3 §9 fact, asserted
        conn.execute("UPDATE book SET cover_source = 'manual-url' WHERE id = 2")
    conn.rollback()
    init_db(conn)                                   # <- runs the migration
    conn.execute("UPDATE book SET cover_source = 'manual-url' WHERE id = 2")
    conn.commit()   # no IntegrityError: the UI this stage ships can now write
    conn.close()


def test_every_row_and_link_survives_the_rebuild(tmp_path):
    conn = old_seeded_db(tmp_path / "liselott.db")
    conn.execute("INSERT INTO author (id, name) VALUES (7, 'Elsa Lindqvist')")
    conn.execute("INSERT INTO book_author (book_id, author_id) VALUES (1, 7)")
    conn.commit()
    before = conn.execute("SELECT id, title, book_key, cover_source FROM book"
                          " ORDER BY id").fetchall()
    init_db(conn)
    assert conn.execute("SELECT id, title, book_key, cover_source FROM book"
                        " ORDER BY id").fetchall() == before
    # ids survive (cover files live at covers/<id>.jpg — an id renumber would
    # orphan every stored cover); links and the candidate row are intact too
    assert conn.execute("SELECT book_id, author_id FROM book_author").fetchall() \
        == [(1, 7)]
    assert conn.execute("SELECT title FROM candidate").fetchone()[0] == "Kandidat"
    conn.close()


def test_the_book_indexes_come_back(tmp_path):
    conn = old_seeded_db(tmp_path / "liselott.db")
    init_db(conn)
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master"
                                        " WHERE type='index'")}
    for idx in ("idx_book_title", "idx_book_date", "idx_book_year"):
        assert idx in names            # DROP TABLE took them; migrate restores
    conn.close()


def test_the_unique_book_key_contract_still_holds(tmp_path):
    """The UNIQUE on book_key is the P1-3 upsert match key — a rebuild that
    quietly loses it would let the bundle POST duplicate books in production."""
    conn = old_seeded_db(tmp_path / "liselott.db")
    init_db(conn)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO book (title, format, read_year, book_key,"
                     " created, updated) VALUES ('x', 'bok', 2026,"
                     " 'key-nattfjarden', 't', 't')")
    conn.close()


def test_migrate_is_idempotent(tmp_path):
    conn = old_seeded_db(tmp_path / "liselott.db")
    init_db(conn)
    after_first = (stored_ddl(conn, "book"), stored_ddl(conn, "candidate"))
    init_db(conn)                      # second pass must not rewrite anything
    assert (stored_ddl(conn, "book"), stored_ddl(conn, "candidate")) == after_first
    conn.close()


def test_a_db_on_the_new_schema_is_not_touched(tmp_path):
    """The fresh-build case: init_db on an empty dir creates the widened DDL
    straight from schema.sql and migrate must leave it byte-identical."""
    conn = sqlite3.connect(tmp_path / "liselott.db")
    init_db(conn)
    fresh = stored_ddl(conn, "book")
    init_db(conn)
    assert stored_ddl(conn, "book") == fresh
    conn.close()


def test_an_unknown_column_shape_aborts_loudly(tmp_path):
    """Data-loss guard: a future DB carrying a column today's DDL does not
    know must abort naming it — silently copying only the intersection is how
    a migration eats a user's data."""
    conn = old_seeded_db(tmp_path / "liselott.db")
    conn.execute("ALTER TABLE book ADD COLUMN framtida_falt TEXT")
    conn.commit()
    with pytest.raises(RuntimeError, match="framtida_falt"):
        init_db(conn)
    # the abort left the real table intact, not half-rebuilt
    assert conn.execute("SELECT COUNT(*) FROM book").fetchone()[0] == 2
    cols = [r[1] for r in conn.execute("PRAGMA table_info(book)")]
    assert "framtida_falt" in cols                 # nothing was rewritten away
    conn.close()


# ── MC 12733 (M12 W1) — the STATUS widening rides the SAME mechanism ─────────
def status_old_db(path):
    """The LIVE shape W1 meets (vm106): the cover CHECK was widened by the
    7eee210 rebuild long ago, so the COVER entry sees its literal and SKIPS —
    ONLY the STATUS entry (representative literal "'aborted'", the CHECK's
    last-listed value) can trigger this rebuild. Built from TODAY's schema.sql
    with ONLY the status CHECK narrowed back to its pre-W1 two-value list:
    entry-independent proof, hand-copied DDL would drift the moment either
    moved (the _create_current lesson)."""
    ddl = re.search(r"CREATE TABLE IF NOT EXISTS book \(.*?\);",
                    db.SCHEMA_PATH.read_text(encoding="utf-8"),
                    re.DOTALL).group(0)
    ddl = ddl.replace("IN ('read','wishlist','reading','aborted')",
                      "IN ('read','wishlist')")
    assert "'aborted'" not in ddl        # the guard: the narrowing really landed
    conn = sqlite3.connect(path)
    conn.execute(ddl)
    conn.execute("INSERT INTO book (id, title, format, read_year, book_key,"
                 " status, created, updated) VALUES"
                 " (1, 'Nattfjärden', 'bok', 2025, 'key-nattfjarden',"
                 " 'read', 't', 't')")
    conn.execute("INSERT INTO book (id, title, format, read_year, book_key,"
                 " status, created, updated) VALUES"
                 " (2, 'En skatt av silver', 'bok', 0, 'key-silver',"
                 " 'wishlist', 't', 't')")
    conn.commit()
    conn.executescript(db.SCHEMA_PATH.read_text(encoding="utf-8"))
    return conn


def test_widened_status_is_rejected_before_and_accepted_after(tmp_path):
    """The same s3 §9 fact for the new contract: RED before (the old CHECK
    refuses the new token), green after the rebuild. The STATUS entry must
    earn its keep ALONE here — the cover entry skips this table."""
    conn = status_old_db(tmp_path / "liselott.db")
    with pytest.raises(sqlite3.IntegrityError):    # the W1 fact, asserted
        conn.execute("UPDATE book SET status = 'reading' WHERE id = 1")
    conn.rollback()
    init_db(conn)                                   # <- runs the migration
    assert "'reading'" in stored_ddl(conn, "book")
    assert "'aborted'" in stored_ddl(conn, "book")
    conn.execute("UPDATE book SET status = 'reading' WHERE id = 1")
    conn.execute("UPDATE book SET status = 'aborted' WHERE id = 2")
    conn.commit()                                   # both new tokens write
    # ids survive (covers/<id>.jpg), and the UNIQUE match key still holds
    assert conn.execute("SELECT id FROM book ORDER BY id").fetchall() == [(1,), (2,)]
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO book (title, format, read_year, book_key,"
                     " created, updated) VALUES ('x', 'bok', 2026,"
                     " 'key-nattfjarden', 't', 't')")
    conn.close()


def test_the_status_migration_is_idempotent_and_indexes_survive(tmp_path):
    """Idempotence on the SAME entry (third apply rewrites nothing) and the
    rebuild's index restore — for the STATUS-triggered rebuild specifically."""
    conn = status_old_db(tmp_path / "liselott.db")
    init_db(conn)
    after_first = stored_ddl(conn, "book")
    init_db(conn)
    init_db(conn)
    assert stored_ddl(conn, "book") == after_first
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master"
                                        " WHERE type='index'")}
    for idx in ("idx_book_title", "idx_book_date", "idx_book_year"):
        assert idx in names
    conn.close()


def test_index_restore_survives_a_second_apply(tmp_path):
    """F-F (DA-verdict-plan, resolved by REV 2 §5): `_rebuild` COMMITs its
    single BEGIN→COMMIT inside itself (migrate.py:53–73) while base `apply`
    restored the dropped table's indexes only `if migrated:` (migrate.py:90–93)
    — a crash in that gap leaves `book` rebuilt WITHOUT its indexes for the
    restore step, and the next apply (migrated == []) skipped it. The cure,
    chosen from the code: every index CREATE carries IF NOT EXISTS
    (schema.sql:81–83), so the re-run is safe by design — W1 moves the
    executescript out from under `if migrated:` to run UNCONDITIONALLY.
    RED at 55f19ce on the named unit: apply directly, with the three book
    indexes dropped BY HAND (what DROP TABLE took) after a completed
    migration — base skips, the unconditional re-run restores. (The whole-
    entry-point path, init_db, was already self-healing through its own
    unconditional executescript — this leg pins the step where the plan's
    window actually lives.)"""
    from app import migrate
    conn = old_seeded_db(tmp_path / "liselott.db")
    init_db(conn)                                    # the migration itself
    for idx in ("idx_book_title", "idx_book_date", "idx_book_year"):
        conn.execute(f"DROP INDEX {idx}")
    conn.commit()
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master"
                                        " WHERE type='index'")}
    assert not {"idx_book_title", "idx_book_date", "idx_book_year"} & names
    assert migrate.apply(conn) == []                 # nothing left to migrate
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master"
                                        " WHERE type='index'")}
    for idx in ("idx_book_title", "idx_book_date", "idx_book_year"):
        assert idx in names, f"{idx} not restored by the unconditional re-run"
    conn.close()


# ── MC 13491 (M13 W1) — the baktext columns land on pre-existing DBs ────────
BAKTEXT_COLS = ("baktext", "baktext_source", "baktext_isbn", "baktext_url",
                "baktext_ts", "baktext_checked")


def _cols(conn):
    return [r[1] for r in conn.execute("PRAGMA table_info(book)")]


def test_the_baktext_columns_land_on_a_pre_existing_db(tmp_path):
    """The oldest live shape (old_seeded_db: pre-7eee210, born without the
    baktext columns): after init_db all six carry through the SAME entry
    point — plain, nullable, and writable beside the two rebuilt CHECKs."""
    conn = old_seeded_db(tmp_path / "liselott.db")
    assert not [c for c in _cols(conn) if c in BAKTEXT_COLS]   # the pre-state
    init_db(conn)
    cols = _cols(conn)
    for name in BAKTEXT_COLS:
        assert cols.count(name) == 1, name           # landed exactly once
    conn.execute("UPDATE book SET baktext = 'x', baktext_source = 'adlibris',"
                 " baktext_checked = 'adlibris:ok' WHERE id = 1")
    conn.commit()                                    # no CHECK, writes clean
    conn.close()


def test_the_additive_pass_is_idempotent(tmp_path):
    """The PRAGMA-table_info guard: a second and third apply (every request
    after the first, db.init_db) rewrites nothing — same columns, same
    order, no duplicate ALTER."""
    conn = old_seeded_db(tmp_path / "liselott.db")
    init_db(conn)
    after = _cols(conn)
    init_db(conn)
    init_db(conn)
    assert _cols(conn) == after
    assert sum(c in BAKTEXT_COLS for c in after) == 6
    conn.close()


def baktext_status_old_db(path):
    """The ORDER-law shape (Trap 2): a DB that lacks the baktext columns AND
    still needs the STATUS rebuild — the one combination where a CHECK
    rebuild COPIES TODAY's column list (migrate._rebuild names every current
    column) over rows that do not have them yet. Built from schema.sql like
    status_old_db, then narrowed the same way and with every baktext line
    dropped (the _create_current lesson: no hand-copied DDL)."""
    ddl = re.search(r"CREATE TABLE IF NOT EXISTS book \(.*?\);",
                    db.SCHEMA_PATH.read_text(encoding="utf-8"),
                    re.DOTALL).group(0)
    ddl = ddl.replace("IN ('read','wishlist','reading','aborted')",
                      "IN ('read','wishlist')")
    ddl = "\n".join(ln for ln in ddl.splitlines() if "baktext" not in ln)
    assert "'aborted'" not in ddl and "baktext" not in ddl   # both guards
    conn = sqlite3.connect(path)
    conn.execute(ddl)
    conn.execute("INSERT INTO book (id, title, format, read_year, book_key,"
                 " status, created, updated) VALUES"
                 " (1, 'Nattfjärden', 'bok', 2025, 'key-nattfjarden',"
                 " 'read', 't', 't')")
    conn.execute("INSERT INTO book (id, title, format, read_year, book_key,"
                 " status, created, updated) VALUES"
                 " (2, 'En skatt av silver', 'bok', 0, 'key-silver',"
                 " 'wishlist', 't', 't')")
    conn.commit()
    conn.executescript(db.SCHEMA_PATH.read_text(encoding="utf-8"))
    return conn


def test_add_columns_run_before_a_check_rebuild(tmp_path):
    """THE ORDER LAW (§2 Trap 2, plant P8): COLUMN_ADDITIONS runs FIRST
    inside apply() — RED with the loops swapped, on exactly this DB, because
    _rebuild's INSERT ... SELECT names baktext before the ALTER added it
    ("no such column: baktext", aborting the migration of an old live DB —
    the shape vm106 presented before W3). Green here means: the columns
    landed, the status widening rode the SAME apply, ids and rows survived."""
    conn = baktext_status_old_db(tmp_path / "liselott.db")
    init_db(conn)                                    # RED swapped: OperationalError
    cols = _cols(conn)
    for name in BAKTEXT_COLS:
        assert name in cols, name
    assert "'reading'" in conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name='book'"
    ).fetchone()[0]                                  # the widening rode along
    assert conn.execute("SELECT id FROM book ORDER BY id").fetchall() == [(1,), (2,)]
    conn.close()
