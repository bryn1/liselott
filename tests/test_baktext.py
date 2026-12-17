"""MC 13491 (M13 W1) — BAKTEXTEN: the Swedish back-cover blurb on the bok page.

The owner ruling (2026-12-16, verbatim, OWNER-RULINGS.md): "when clicking on
a book i want what is written on the back of its cover to be there. all in
swedish copied from the actual cover of the book." — the text is the
publisher blurb harvested by isbn; where none exists the page renders
NOTHING, and AI-written text never (ruling 3).

Ruling 2 is why the anon bytes of `/bok/2` move TODAY, and it is quoted at
PIN_BOK_2_TEXT below. The six pins it does NOT move — PIN_ANON_BOK_1,
PIN_LANDING, PIN_LANDING_ROW_FREE, PIN_SHELF, PIN_OWNER (imported, never
re-derived) and PIN_ANON_BOK_2, which stays in force twice over (leg 1
re-runs it on the text-free fixture; leg 3 re-runs it as the strip proof) —
ARE the byte-proof that a row without a text renders exactly the old page.

Fixture law (§2): the synthetic shelf (tests/test_browse), text set with an
UPDATE — no real blurb of a real book ever enters this public repo
(scripts/exposure_check.py). BLURB is invented Swedish; "fjällreviren" is
the never-searchable needle, named by no title, author or genre row.
"""
import hashlib
import re
import sqlite3
from pathlib import Path
from urllib.parse import quote

import pytest

from app import create_app, db, filtrering, search
from app.books import load_books
from app.text import fold
from tests.test_browse import PASSWORD, seed_shelf
# Reuse, never re-derive: the pin instrument and the SEALED pins this card
# must leave UNMOVED, plus the konfigurerad fixture they were measured on.
from tests.test_edit_path import PIN_ANON_BOK_1, PIN_ANON_BOK_2
from tests.test_public_filter import (  # noqa: F401  (konfigurerad = fixture)
    FORM_ROW, PIN_LANDING, PIN_LANDING_ROW_FREE, PIN_OWNER, PIN_SHELF,
    _pin, konfigurerad)

BLURB = "Sisteln vattnar över Tuna när fjällreviren vaknar."
NEEDLE = "fjällreviren"

# MEASURED IN THIS COMMIT (base 2ce5a43 + the W1 diff) on the with-text
# fixture below, `?v=` normalized. Owner ruling 2 (2026-12-16, verbatim,
# OWNER-RULINGS.md): public book pages show the text too — owner selected
# "Everyone — public pages too". Consequence, from the same record: "anon
# /bok/<id> bytes change by owner order; pins re-measured with THIS ruling
# quoted in history". This is that re-measure.
PIN_BOK_2_TEXT = (1123, "28a16a73a4d4e0a4b53b49f3ae5700150d994b5007f48f217e8b6e94dc7bf285")

# The whole element, byte for byte — the PIN_LANDING_ROW_FREE idiom: with
# this strip the with-text bytes must answer EXACTLY PIN_ANON_BOK_2, the
# page gained EXACTLY one element (the §2 pin law).
BAKTEXT_ROW = re.compile(rb'\n<section class="baktext">.*?</section>', re.DOTALL)

# app.css, F-8 + N-8: W1 appends EXACTLY this literal and nothing else —
# no comment line, no blank line. HEAD is 2ce5a43's app.css (12 270 B, the
# sha below); the shipped file is therefore 12 344 B, and deleting the
# literal must return HEAD byte for byte (the removal-proof).
LIT74 = b'.baktext { margin-top: var(--s4); }\n.baktext p { white-space: pre-line; }\n'
HEAD_CSS_SHA = "e7fd57589d20af1b4311feee3ef00ec05290437b157586e81db265fb53d36e06"
CSS_PATH = Path(__file__).resolve().parent.parent / "app" / "static" / "css" / "app.css"

BAKTEXT_COLS = ("baktext", "baktext_source", "baktext_isbn", "baktext_url",
                "baktext_ts", "baktext_checked")


def _wrap_env(tmp_path, monkeypatch):
    monkeypatch.setenv("LISELOTT_DATA_DIR", str(tmp_path))
    monkeypatch.delenv("LISELOTT_PREFIX", raising=False)
    monkeypatch.delenv("LISELOTT_ENV", raising=False)


def _set_text(db_path, blurb=BLURB):
    """The harvest posture (W2+ applies the same six values): provenance
    rides beside the text — stored, never rendered (R6)."""
    conn = sqlite3.connect(db_path)
    conn.execute("UPDATE book SET baktext = ?, baktext_source = ?,"
                 " baktext_isbn = ?, baktext_url = ?, baktext_ts = ?,"
                 " baktext_checked = ? WHERE id = 2",
                 (blurb, "adlibris", "9789173710015",
                  "https://www.adlibris.com/se/bok/9789173710015",
                  "2026-12-17T00:00:00Z", "adlibris:ok"))
    conn.commit()
    conn.close()


def _clients(tmp_path):
    seed_shelf(tmp_path / "liselott.db")
    app = create_app()
    app.testing = True
    owner = app.test_client()
    assert owner.post("/liselott/satt-loesenord",
                      data={"loesenord": PASSWORD,
                            "bekrafta": PASSWORD}).status_code == 302
    anon_app = create_app()
    anon_app.testing = True
    return owner, anon_app.test_client()


@pytest.fixture()
def plain(tmp_path, monkeypatch):
    """The synthetic shelf as it stands — no row carries a text (the seed is
    never reshaped, §2's fixture law): the missing-text posture."""
    _wrap_env(tmp_path, monkeypatch)
    return _clients(tmp_path)


@pytest.fixture()
def texted(tmp_path, monkeypatch):
    """Row 2 carries the synthetic blurb through the harvest columns."""
    _wrap_env(tmp_path, monkeypatch)
    clients = _clients(tmp_path)
    _set_text(tmp_path / "liselott.db")
    return tmp_path, *clients


# ── the render: calm, only-when-present, public too ─────────────────────────
def test_a_row_without_a_text_renders_the_pinned_anon_page(plain):
    """Ruling 3's NOTHING as bytes: neither seeded row carries a text, and
    both anonymous pages are the sealed pre-M13 pages — no section, not
    even a whitespace residue behind it (the MC 12606 whitespace law)."""
    _, anon = plain
    for path, pin in (("/liselott/bok/1", PIN_ANON_BOK_1),
                      ("/liselott/bok/2", PIN_ANON_BOK_2)):
        body = anon.get(path).data
        assert _pin(body) == pin, path
        assert b'class="baktext"' not in body, path


def test_the_owner_page_paints_the_text_too(texted):
    _, owner, _ = texted
    html = owner.get("/liselott/bok/2").text
    assert '<section class="baktext"><h2>Baktext</h2>' in html
    assert html.count('class="baktext"') == 1
    assert BLURB in html


def test_the_text_element_is_the_only_change_on_the_anon_page(texted):
    """The strip proof (ruling 2 quoted at PIN_BOK_2_TEXT): the with-text
    anon bytes answer the new pin, and deleting the ONE baktext section
    returns PIN_ANON_BOK_2 exactly — len AND sha — the page gained exactly
    one element and the old pin stays alive as proof, never deleted.
    Provenance (R6): no lane token, no url rides the rendered bytes."""
    _, _, anon = texted
    body = anon.get("/liselott/bok/2").data
    assert _pin(body) == PIN_BOK_2_TEXT
    stripped, hits = BAKTEXT_ROW.subn(b"", body, count=1)
    assert hits == 1, "the page must carry exactly one baktext section"
    assert _pin(stripped) == PIN_ANON_BOK_2, "the page changed beside the section"
    assert b"adlibris" not in body          # stored, never rendered


def test_the_landing_and_the_shelf_carry_no_text(konfigurerad):
    """R4: the text renders on the bok page ONLY — _bokkort.html is
    untouched, so landing, shelf and the owner's pages keep their sealed
    bytes with a text stored in the DB, and the blurb appears nowhere in
    them (the card macro carries title/author/meta/stars only)."""
    owner, anon = konfigurerad
    _set_text(db.state_base() / db.DB_NAME)
    landing = anon.get("/liselott/").data
    assert _pin(landing) == PIN_LANDING
    row_free, hits = FORM_ROW.subn(b"", landing, count=1)
    assert hits == 1
    assert _pin(row_free) == PIN_LANDING_ROW_FREE
    shelf = anon.get("/liselott/bibliotek").data
    stripped, hits = FORM_ROW.subn(b"", shelf, count=1)
    assert hits == 1
    assert _pin(stripped) == PIN_SHELF
    for path in ("/liselott/", "/liselott/bibliotek"):
        assert _pin(owner.get(path).data) == PIN_OWNER, path
    for body in (landing, shelf, owner.get("/liselott/").data):
        assert BLURB.encode() not in body


def test_a_whitespace_only_text_paints_nothing(texted):
    """F-7: Jinja truthiness alone lets " " paint an empty public section —
    the guard carries |trim, and a whitespace text is INVISIBLE: the page
    answers the OLD pin byte for byte (ruling 3's NOTHING covers blanks)."""
    tmp, _, anon = texted
    _set_text(tmp / "liselott.db", " ")
    body = anon.get("/liselott/bok/2").data
    assert b'<section class="baktext">' not in body
    assert b'class="baktext"' not in body
    assert _pin(body) == PIN_ANON_BOK_2


def test_the_text_is_escaped_not_html(texted):
    """Autoescape is the contract: markup inside a harvested blurb paints as
    text, never as markup (the same posture anteckningar proved)."""
    tmp, _, anon = texted
    _set_text(tmp / "liselott.db", "<script>alert(1)</script>")
    body = anon.get("/liselott/bok/2").data
    assert b"<script>alert" not in body
    assert b"&lt;script&gt;" in body


# ── the projection: public by ruling 2, notes still stripped (F-1) ──────────
def test_the_public_projection_carries_the_text_but_never_notes(plain, tmp_path):
    """R5: baktext rides the public projection; the F-1 posture stands
    EXACTLY — public_only still NULLs nothing but notes. baktext_checked is
    fleet-internal and never loaded (§2)."""
    _set_text(tmp_path / "liselott.db")
    conn = sqlite3.connect(tmp_path / "liselott.db")
    public = {b["id"]: b for b in load_books(conn, public_only=True)}
    every = {b["id"]: b for b in load_books(conn)}
    conn.close()
    assert public[2]["baktext"] == BLURB and public[2]["notes"] is None
    assert every[2]["baktext"] == BLURB          # both postures carry it
    assert every[1]["notes"] == "Sommarstugeklassikern, igen."
    assert public[1]["notes"] is None            # the F-1 gate, unchanged
    for col in ("baktext_checked", "baktext_source", "baktext_isbn",
                "baktext_url", "baktext_ts"):
        assert col not in public[2] and col not in every[2]


def test_the_text_is_never_searchable(texted):
    """§7's no-new-mechanism law: /sok and the public q keep their own
    haystacks (title+authors, + genres on /sok) — a blurb word finds
    NOTHING on either door, though the with-text page itself is public."""
    _, owner, anon = texted
    conn = sqlite3.connect(db.state_base() / db.DB_NAME)
    hits = {b["id"] for b in search.search(conn, NEEDLE)}
    row2 = load_books(conn, ids=[2])[0]
    conn.close()
    assert 2 not in hits and filtrering.matches_text(row2, fold(NEEDLE)) is False
    assert "/liselott/bok/2" not in owner.get(
        "/liselott/sok?q=" + quote(NEEDLE)).text
    shelf_page = anon.get("/liselott/bibliotek?q=" + quote(NEEDLE)).text
    assert "Inga träffar" in shelf_page and 'class="bok-kort"' not in shelf_page
    assert anon.get("/liselott/bok/2").status_code == 200   # public, just not findable


# ── the edit path: a new isbn is a new identity (§2) ────────────────────────
def _csrf(client):
    with client.session_transaction("/liselott/logga-in") as sess:
        return sess["csrf"]


def _row(tmp_path, cols, book_id=2):
    conn = sqlite3.connect(tmp_path / "liselott.db")
    try:
        return conn.execute(f"SELECT {', '.join(cols)} FROM book WHERE id = ?",
                            (book_id,)).fetchone()
    finally:
        conn.close()


def test_editing_the_isbn_clears_the_unproven_text(texted):
    """The identity law: the provenance binds text to ONE isbn13; when she
    edits the ISBN, the SAME UPDATE nulls all six columns (9789173710022 is
    a valid ISBN-13 — the route's own normalizer gates the POST)."""
    tmp, owner, _ = texted
    r = owner.post("/liselott/redigera/2",
                   data={"isbn13": "9789173710022", "csrf": _csrf(owner)})
    assert r.status_code == 302
    assert _row(tmp, BAKTEXT_COLS) == (None,) * 6
    assert _row(tmp, ("title",))[0] == "Nattfjärden"     # nothing else moved


def test_a_title_only_edit_keeps_the_text(texted):
    """The same identity law's other half: a title edit changes no isbn, so
    the text AND its provenance stand — and F-6: the owner's save may
    recompute book_key, the text does not care."""
    tmp, owner, _ = texted
    r = owner.post("/liselott/redigera/2",
                   data={"titel": "Nattfjärden i mars", "csrf": _csrf(owner)})
    assert r.status_code == 302
    assert _row(tmp, BAKTEXT_COLS) == (BLURB, "adlibris", "9789173710015",
                                       "https://www.adlibris.com/se/bok/9789173710015",
                                       "2026-12-17T00:00:00Z", "adlibris:ok")


# ── app.css, pinned by byte literal (F-8 + N-8) ─────────────────────────────
def test_the_css_gains_only_the_two_baktext_rules():
    """HEAD (2ce5a43) app.css = 12 270 B, sha256 e7fd5758…d36e06; shipped =
    HEAD + LIT74 (12 344 B) — the literal sits at the end, exactly once, and
    removing it returns HEAD byte for byte. Nothing else in the file moved,
    no new token (test_design_tokens), and pre-text the rules are inert
    (no .baktext element exists — the UNMOVED anon pins)."""
    body = CSS_PATH.read_bytes()
    assert len(LIT74) == 74
    assert body.endswith(LIT74)
    head = body.replace(LIT74, b"", 1)           # removal-proof
    assert len(head) == 12270 and body == head + LIT74
    assert hashlib.sha256(head).hexdigest() == HEAD_CSS_SHA
