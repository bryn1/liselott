"""MC 13529 (M13 W2) — the BAKTEXTEN harvest runner, OFFLINE legs (PLAN-M13
REV 3 §3 L1..L14, §5, §8). Zero live calls: every wave runs on an injected
fixture transport, and the autouse booby trap below turns the live-client
FACTORY into a failure — the transport spy is the proof (DoD: "live calls
zero — a transport spy proves it").

Fixture reading (binding, stated not hidden): the NAMED raw probe captures
(libris__vm350__02, librisrec__vm350__02/06/08, the nextory payload) carry
real diary titles/isbns — the repo's exposure gate (real-titles/real-isbns,
P0-1) AND §3 L13 (publisher copy never in git history) forbid committing
them. The RED-CAPABLE decision shapes are therefore sealed as SYNTHETIC
house-shape fixtures (the committed libris_xsearch_*.json idiom, the
Nattfjärden shelf identity); btj-plants.json is committed VERBATIM (it is
already diary-clean); language-plants.json is materialized from the gate's
own checker corpus (watch-item W-2). The captures' L8 numbers (08: 873→705
sha def94f1f…, 02: 1043→990 sha 2810086a…, 06: 1104→1095 sha 7bfcd6b6…,
.tmp-plan3/btj-recheck.txt) are named by plan §1 W5 as the W5 LIVE DoD row;
these legs pin the sealed fixtures' own measured counts + cleaned-bytes shas.
"""
import hashlib
import json
import os
import sqlite3
from pathlib import Path

import pytest

from app import db
from app.enrich_http import MAX_FETCH
from scripts import baktext_apply as ap
from scripts import baktext_laws as laws
from scripts import baktext_pass as runner

# The ONE env constant for fixture paths (§9 R9 posture).
FIXTURES = Path(os.environ.get("BAKTEXT_TEST_FIXTURES",
                               str(Path(__file__).parent / "fixtures")))
XS = "https://libris.kb.se/xsearch"
ADL = "https://www.adlibris.com/se/bok/"
CHECKPOINT = (b"We're verifying your browser: "
              b"vercel.link/security-checkpoint")
ISBN = "9789173710015"
SWED = ("Syskonen ärvde stugan vid sjön och inget av bråket som följde med. "
        "Den första vintern ensam bland isarna lärde henne att tystnaden "
        "vägde mindre än orden hon aldrig fick säga, och att arvet inte var "
        "huset utan minnenas vikt.")


def _fx(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ── the fixture transport spy (the zero-live-calls instrument) ───────────────
def _resp(status=200, body=b"", final=None):
    return {"status": status, "body": body, "final_url": final}


class Spy:
    """Strict fixture transport: an unexpected url is a loud failure, every
    call is recorded (method GET only — the transport never sees a verb)."""

    def __init__(self, routes):
        self.routes = routes
        self.calls = []

    def __call__(self, url, headers=None):
        self.calls.append(url)
        for prefix, handler in self.routes.items():
            if url.startswith(prefix):
                return handler(url) if callable(handler) else handler
        raise AssertionError(f"transport: oväntad url {url}")


@pytest.fixture(autouse=True)
def _no_live_client(monkeypatch):
    """The spy's second half: no leg may ever BUILD a live client — the
    factory raises. (requests is not even installed in the repo .venv.)"""
    def _never():
        raise AssertionError("live-transport byggdes — ett test når nätet")
    monkeypatch.setattr(runner, "_requests_transport", _never)


# ── db/wave helpers over the real schema (the ONE entry: db.init_db) ────────
def _db(tmp_path, rows, name="liselott.db"):
    """rows: (id, isbn13|None, title, format, baktext_checked, baktext)."""
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    db.init_db(conn)
    for (rid, isbn, title, fmt, checked, text) in rows:
        conn.execute(
            "INSERT INTO book (id, title, year, read_year, format, status,"
            " book_key, created, updated, isbn13, baktext_checked, baktext)"
            " VALUES (?,?,2024,0,?,'read',?, 't0','t0',?,?,?)",
            (rid, title, fmt, f"key-{rid}", isbn, checked, text))
    conn.commit()
    conn.close()
    return path


def _wave(tmp_path, rows, routes, lane="adlibris", **kw):
    path = _db(tmp_path, rows)
    spy = Spy(routes)
    pack, rep = tmp_path / "pack.jsonl", tmp_path / "report.json"
    report = runner.run_wave(path, lane, transport=spy, pack_path=str(pack),
                             report_path=str(rep), ts="2026-12-17T00:00:00Z",
                             sleep=lambda s: None, **kw)
    rows_out = (_pack_rows(pack) if pack.exists() else [])
    return report, spy, rows_out


def _pack_rows(pack):
    return [json.loads(ln) for ln in
            pack.read_text(encoding="utf-8").splitlines() if ln.strip()]


def _adl_page(isbn=ISBN, text=SWED, title="Nattfjärden", extra=""):
    node = {"@type": ["Product", "Book"], "name": title, "isbn": isbn,
            "bookFormat": "https://schema.org/Hardcover",
            "description": text}
    return ("<html><head>"
            f'<script type="application/ld+json">'
            f'{json.dumps(node, ensure_ascii=False)}</script>'
            f"</head><body>{extra}</body></html>").encode("utf-8")


def _xs_bytes(hits):
    return json.dumps({"xsearch": {"from": 1, "to": len(hits),
                                   "records": len(hits),
                                   "list": hits}}).encode("utf-8")


def _hit(bib, isbn, type_, language="swe"):
    return {"identifier": f"http://libris.kb.se/bib/{bib}",
            "title": "Nattfjärden", "creator": "Lindqvist, Elsa",
            "isbn": isbn, "type": type_, "publisher": "Runberg & Sell",
            "date": "2022", "language": language}


def _rec(bib, doc):
    return {f"https://libris.kb.se/bib/{bib}":
            _resp(body=json.dumps(doc).encode("utf-8"))}


def _store_row(rid, isbn, text=SWED, verdict="ok", url="u", ts="T"):
    return {"id": rid, "book_key": f"key-{rid}", "isbn13": isbn,
            "text": text if verdict == "ok" else None, "source": "adlibris",
            "isbn_echoed": isbn, "url": url, "ts": ts, "verdict": verdict,
            "format_proven": "bok"}


ROW2 = (2, ISBN, "Nattfjärden", "bok", None, None)

# ── L1 scope + resume ────────────────────────────────────────────────────────
def test_scope_is_the_missing_field_set_never_a_row_count(tmp_path):
    # five rows: two plain, one isbn-less, one already-texted, one later id.
    rows = [(1, "9789173710008", "Bok ett", "bok", None, None),
            (2, ISBN, "Bok två", "bok", None, None),
            (3, None, "Utan isbn", "bok", None, None),
            (4, "9789173710039", "Redan textad", "bok", None, "Redigerad."),
            (7, "9789173710046", "Bok sju", "bok", None, None)]
    _, spy, packed = _wave(tmp_path, rows, {ADL: _resp(404)})
    assert spy.calls == [ADL + "9789173710008", ADL + ISBN,
                        ADL + "9789173710046"]   # ALL of them, ORDER BY id —
    assert len(packed) == 3                      # never the first N (P5)


def test_a_checked_row_is_never_refetched_and_a_wall_row_always_is(tmp_path):
    rows = [(1, ISBN, "T", "bok", "adlibris:ok", None),
            (2, "9789173710022", "T", "bok", "adlibris:notfound", None),
            (3, "9789173710039", "T", "bok", "adlibris:wall3", None),
            (4, "9789173710046", "T", "bok", "adlibris:wall1", None),
            (5, "9789173710053", "T", "bok", "adlibris:wall2", None),
            (6, "9789173710060", "T", "bok", "libris:notfound", None),
            (7, "9789173710077", "T", "bok", None, None)]
    _, spy, _ = _wave(tmp_path, rows, {ADL: _resp(404)})
    assert spy.calls == [ADL + "9789173710046", ADL + "9789173710053",
                        ADL + "9789173710060", ADL + "9789173710077"]


def test_a_404_row_lands_a_terminal_notfound_marker(tmp_path):
    for name, body in (("404", _resp(404, b"", final=ADL + ISBN + "/kickad")),
                       ("410", _resp(410))):
        _, spy, packed = _wave(tmp_path / name, [ROW2], {ADL: body})
        assert packed[0]["verdict"] == "notfound"      # redirect-end included
        assert spy.calls == [ADL + ISBN]
        ap.run_apply(tmp_path / name / "liselott.db", "adlibris", packed,
                     backup=False)
        spy2 = Spy({ADL: _resp(404)})                  # terminal: NEVER refetched
        runner.run_wave(tmp_path / name / "liselott.db", "adlibris",
                        transport=spy2, sleep=lambda s: None)
        assert spy2.calls == []


def test_a_wall_row_lands_wall1_and_a_third_wall_lands_terminal_wall3(
        tmp_path):
    cases = [(None, _resp(429), "wall1"),
             (None, _resp(503), "wall1"),
             (None, _resp(200, CHECKPOINT), "wall1"),   # the 200 that IS a wall
             ("adlibris:wall1", _resp(429), "wall2"),
             ("adlibris:wall2", _resp(429), "wall3")]
    for i, (checked, resp, want) in enumerate(cases):
        rows = [(2, ISBN, "Nattfjärden", "bok", checked, None)]
        _, _, packed = _wave(tmp_path / f"w{i}", rows, {ADL: resp})
        assert packed[0]["verdict"] == want, (checked, resp, want)
    rows = [(2, ISBN, "Nattfjärden", "bok", "adlibris:wall3", None)]
    _, spy, packed = _wave(tmp_path / "wall3", rows, {ADL: _resp(404)})
    assert spy.calls == [] and packed == []       # wall3 TERMINAL (bound)


def test_the_checkpoint_wall_is_detected_whatever_the_marker_case():
    """F-4: L1 names T1's checkpoint shape — the MARKERS are matched, not a
    particular casing; bokus/boktab ride title-cased interstitials."""
    for body in (CHECKPOINT,                                  # as captured
                 b"Vercel Security Checkpoint\nVerifying Your Browser",
                 b"WE ARE VERIFYING YOUR BROWSER\n"
                 b"vercel.link/SECURITY-CHECKPOINT"):
        assert runner.classify(_resp(200, body)) == "wall"
    assert runner.classify(_resp(200, b"<h1>Backside</h1>")) == "ok"


def test_a_reapplied_pack_replaces_the_lane_marker_never_duplicates_it(
        tmp_path):
    rows = [(2, ISBN, "Nattfjärden", "bok", "adlibris:notfound,libris:wall1",
             None)]
    path = _db(tmp_path, rows)
    pack = [_store_row(2, ISBN, verdict="notfound")]
    ap.run_apply(path, "adlibris", pack, backup=False)
    ap.run_apply(path, "adlibris", pack, backup=False)   # re-apply: true no-op
    got = sqlite3.connect(path).execute(
        "SELECT baktext_checked FROM book WHERE id=2").fetchone()[0]
    assert got == "libris:wall1,adlibris:notfound"      # P17: never the
    #   REV-2 append (adlibris,libris → adlibris,libris,adlibris, rowcount 1)


def test_the_pack_resumes_by_the_missing_set(tmp_path):
    rows = [(1, "9789173710008", "T", "bok", None, None),
            (2, ISBN, "T", "bok", None, None)]
    routes = {ADL + "9789173710008": _resp(404),
              ADL + ISBN: _resp(200, _adl_page(isbn=ISBN))}
    _, _, packed = _wave(tmp_path, rows, routes)
    path = tmp_path / "liselott.db"
    ap.run_apply(path, "adlibris", packed, backup=False)
    conn = sqlite3.connect(path)                   # a NEW row joins later
    conn.execute("INSERT INTO book (id, title, year, read_year, format,"
                 " status, book_key, created, updated, isbn13)"
                 " VALUES (9,'Ny',2024,0,'bok','read','key-9','t0','t0',"
                 "'9789173710107')")
    conn.commit()
    conn.close()
    spy = Spy({ADL: _resp(404)})
    runner.run_wave(path, "adlibris", transport=spy, sleep=lambda s: None)
    assert spy.calls == [ADL + "9789173710107"]   # only the missing field set


# ── L3 identity + L5 format ──────────────────────────────────────────────────
def test_identity_gate_refuses_a_page_whose_isbn_differs(tmp_path):
    page = _adl_page(isbn="9789173710022")        # P4 plant target
    _, _, packed = _wave(tmp_path, [ROW2], {ADL: _resp(200, page)})
    assert packed[0]["verdict"] == "isbn-mismatch" and packed[0]["text"] \
        is None


def test_identity_reads_the_node_field_never_page_bytes(tmp_path):
    carousel = "".join(f'<li data-isbn="97891{i:08d}01">' for i in range(24))
    page = _adl_page(isbn=None, extra=carousel + f'<li data-isbn="{ISBN}">')
    assert page.count(ISBN.encode()) == 1          # the page-scan temptation
    _, _, packed = _wave(tmp_path, [ROW2], {ADL: _resp(200, page)})
    assert packed[0]["verdict"] == "isbn-mismatch"  # P12: bytes never bind


def test_a_sibling_or_carousel_isbn_never_echoes(tmp_path):
    docs = json.loads(json.dumps(_fx("nextory-payload-negative.json")))
    graph = docs[0]["@graph"][0]
    assert "isbn" not in graph and graph.get("description")   # aggregate None
    assert all("description" not in we for we in graph["workExample"])
    carousel = "".join(f'<a href="/bok/97891{i:08d}01/">{i}</a>'
                       for i in range(24))
    page = ("<html><script type=\"application/ld+json\">"
            + json.dumps(docs) + "</script><body>" + carousel
            + f'<a href="/bok/{ISBN}/">här</a></body></html>').encode()
    assert page.count(ISBN.encode()) >= 1
    _, _, packed = _wave(tmp_path, [ROW2], {ADL: _resp(200, page)})
    assert packed[0]["verdict"] == "isbn-mismatch"


def test_format_gate_refuses_the_audio_page_for_a_bok_row(tmp_path):
    assert laws.format_ok("bok", "ljudbok") is False
    docs = json.loads(json.dumps(_fx("nextory-payload-negative.json")))
    audio = docs[0]["@graph"][0]["workExample"][0]   # the SAME payload, now
    audio["description"] = SWED                      # subtree-eligible
    page = ("<html><script type=\"application/ld+json\">"
            + json.dumps(docs) + "</script></html>").encode()
    _, _, packed = _wave(tmp_path, [ROW2], {ADL: _resp(200, page)})
    assert packed[0]["verdict"] == "format-mismatch"   # audio never ships
    assert packed[0]["format_proven"] == "ljudbok"     #   to a bok row


def test_title_gate_refuses_a_different_title(tmp_path):
    page = _adl_page(title="Skilda världar")
    _, _, packed = _wave(tmp_path, [ROW2], {ADL: _resp(200, page)})
    assert packed[0]["verdict"] == "title-mismatch"


# ── L3 libris arm ────────────────────────────────────────────────────────────
def test_libris_selects_the_hit_whose_own_isbn_matches_not_the_top_hit(
        tmp_path):
    # arm A — probe-02 shape (solo sound recording): law refuses `no-hit`,
    # positional selection WOULD have shipped bib whq4t1tjt0wt6740 (P13).
    solo = json.dumps(_fx("libris-xsearch-solo-audio.json")).encode()
    _, spy, packed = _wave(tmp_path / "solo", [ROW2],
                           {XS: _resp(200, solo)}, lane="libris")
    assert packed[0]["verdict"] == "no-hit" and len(spy.calls) == 1
    assert "whq4t1tjt0wt6740" not in "".join(spy.calls)
    # arm B — exact hit at index 1 (foreign top): the law picks index 1.
    xs1 = json.dumps(_fx("libris-xsearch-exact-at-1.json")).encode()
    bib = "q722ntxhn260d5j1"
    _, spy, packed = _wave(
        tmp_path / "at1", [ROW2],
        {XS: _resp(200, xs1),
         **_rec(bib, _fx("libris_record_baktext_residues.json")
                ["variants"]["lead"])},
        lane="libris")
    assert packed[0]["verdict"] == "ok"
    assert spy.calls[1].endswith(bib) and packed[0]["url"].endswith(bib)
    # arm C — P14 detector: the fetched record must ECHO the isbn: a record
    # whose identifiedBy carries another isbn is an `isbn-mismatch`, never a
    # store on borrowed identity.
    wrong = json.loads(json.dumps(_fx("libris_record_baktext_residues.json")
                                  ["variants"]["lead"]))
    wrong["mainEntity"]["identifiedBy"][0]["value"] = "9789173710022"
    _, _, packed = _wave(tmp_path / "at1w", [ROW2],
                         {XS: _resp(200, xs1), **_rec(bib, wrong)},
                         lane="libris")
    assert packed[0]["verdict"] == "isbn-mismatch"


def test_libris_two_exact_hits_refuse_ambiguous(tmp_path):
    xs2 = json.dumps(_fx("libris-xsearch-two-exact.json")).encode()
    _, spy, packed = _wave(tmp_path, [ROW2], {XS: _resp(200, xs2)},
                           lane="libris")
    assert packed[0]["verdict"] == "ambiguous" and len(spy.calls) == 1


def test_libris_requests_the_query_shape_not_the_identifier_shape(tmp_path):
    # AMEND-1 (13536): the ONE repo idiom, enrich_libris.py:95 — query=<isbn13>.
    xs = _xs_bytes([_hit("f1akebf3nwnj9051", ISBN, "book")])
    lead = _fx("libris_record_baktext_residues.json")["variants"]["lead"]
    routes = {XS: _resp(200, xs), **_rec("f1akebf3nwnj9051", lead)}
    _, spy, packed = _wave(tmp_path, [ROW2], routes, lane="libris")
    assert spy.calls[0] == f"{XS}?format=json&query={ISBN}"  # query= present
    assert "identifier=" not in spy.calls[0]                 # identifier= gone
    assert packed[0]["verdict"] == "ok"          # replay: exact hit selected


def test_a_shared_isbn_twin_row_still_passes_its_own_format_gate(tmp_path):
    twins = [(6, ISBN, "Nattfjärden", "bok", None, None),
             (7, ISBN, "Nattfjärden", "ljudbok", None, None)]
    recs = _fx("libris_record_baktext_residues.json")["variants"]
    xs = _xs_bytes([_hit("f1akebf3nwnj9052", ISBN, "book"),
                    _hit("f1akebf3nwnj9053", ISBN, "sound recording")])
    routes = {XS: _resp(200, xs),
              **_rec("f1akebf3nwnj9052", recs["trail"]),
              **_rec("f1akebf3nwnj9053", recs["tag"])}
    _, _, packed = _wave(tmp_path / "both", twins, routes, lane="libris")
    assert [(r["id"], r["verdict"], r["format_proven"])
            for r in packed] == [(6, "ok", "bok"), (7, "ok", "ljudbok")]
    assert packed[0]["text"] != packed[1]["text"]  # each its OWN proven text
    # P18 replay (probe-06 shape): an AUDIO-only pile — the `bok` twin never
    # inherits the ljudbok text; it carries its own terminal `no-hit`.
    xs_audio = _xs_bytes([_hit("f1akebf3nwnj9053", ISBN, "sound recording")])
    routes = {XS: _resp(200, xs_audio),
              **_rec("f1akebf3nwnj9053", recs["tag"])}
    _, _, packed = _wave(tmp_path / "p18", twins, routes, lane="libris")
    assert [(r["id"], r["verdict"]) for r in packed] == [(6, "no-hit"),
                                                         (7, "ok")]


# ── L6 language gate ─────────────────────────────────────────────────────────
def test_language_gate_refuses_an_english_blurb(tmp_path):
    plants = _fx("language-plants.json")
    for case in plants["refuse"]:                  # the gate itself: exact
        assert laws.language_check(case["text"])[0] is False, case["name"]
    mixed = [c for c in plants["refuse"] if c["name"] == "P-mixed-text"][0]
    ok, hard, en = laws.language_check(mixed["text"])
    assert (ok, hard, en) == (False, 4, 2)         # THE N-3 flip: REV-2's
    #   bound (en ≤ hard-2) ACCEPTED this — hard ≥ 3·en refuses it (P9 RED).
    for case in plants["known_limit_refuse"]:      # ruling-3 sanctioned
        assert laws.language_check(case["text"])[0] is False, case["name"]
    long_refusals = ("P-first-person-I", "P-lighthouse", "P-mixed-text",
                     "P-mixed-text-2")             # ≥80 chars: gate-able
    for case in plants["refuse"]:                  # end-to-end, real waves
        page = _adl_page(text=case["text"])
        want = ("language" if case["name"] in long_refusals else "size")
        _, _, packed = _wave(tmp_path / case["name"], [ROW2],
                             {ADL: _resp(200, page)})
        assert packed[0]["verdict"] == want, case["name"]
    control = plants["accept"][0]                  # non-vacuity: Swedish
    _, _, packed = _wave(tmp_path / "accept", [ROW2],
                         {ADL: _resp(200, _adl_page(text=control["text"]))})
    assert packed[0]["verdict"] == "ok"


# ── L7/L8 cleanup before store ───────────────────────────────────────────────
def test_size_gate_refuses_a_stub_and_a_dump(tmp_path):
    for name, page in (("stub", _adl_page(text="Kort om boken.")),
                       ("dump", _adl_page(text="ord " * 2000)),
                       ("cap", None)):             # the imported MAX_FETCH
        routes = {ADL: (_resp(200, b"x" * (MAX_FETCH + 1)) if page is None
                        else _resp(200, page))}
        _, _, packed = _wave(tmp_path / name, [ROW2], routes)
        assert packed[0]["verdict"] == "size", name


def test_visa_mer_and_btj_remnants_are_stripped_before_store(tmp_path):
    # Sealed house-shape residues carry the CAPTURE shapes (list label +
    # glued quote-citation, trailing signature + [WeDoBooks], [Bokinfo]) —
    # the captures' own 873→705 / 1043→990 / 1104→1095 shas are W5's live
    # DoD row (§1 W5); these pins are the fixtures' measured numbers.
    PINS = {"lead": (277, 223, "2f5646bb6f195c9a4799acb45392b8859e38616f1"
                              "3701e518d21b63a6608c195"),
            "trail": (225, 196, "273fc1aa00cc715ae115219bc1f7a43889e04be8e"
                                "328b668ddaf23ae81ea5aa9"),
            "tag": (174, 165, "c99e97ab0d414a71872c441a1c303f433776c40604"
                              "204051968f6f49c0098729")}
    recs = _fx("libris_record_baktext_residues.json")["variants"]
    for name, (raw_len, clean_len, sha) in PINS.items():
        bib = {"lead": "f1akebf3nwnj9051", "trail": "f1akebf3nwnj9052",
               "tag": "f1akebf3nwnj9053"}[name]
        assert len(laws.libris_label(recs[name])) == raw_len
        xs = _xs_bytes([_hit(bib, ISBN, "book")])
        routes = {XS: _resp(200, xs), **_rec(bib, recs[name])}
        _, _, packed = _wave(tmp_path / name, [ROW2], routes, lane="libris")
        assert packed[0]["verdict"] == "ok", name
        text = packed[0]["text"]
        assert len(text) == clean_len and _sha(text) == sha, name
        for remnant in ("BTJ-häftet", "Helhetsbetyg", "WeDoBooks",
                        "Bokinfo", "Visa mer"):
            assert remnant not in text, (name, remnant)
    vm = _adl_page(text="<p>" + SWED + "</p> Visa mer")   # the adlibris UI
    _, _, packed = _wave(tmp_path / "vm", [ROW2],         # tail + html shell
                         {ADL: _resp(200, vm)})
    assert packed[0]["verdict"] == "ok" and packed[0]["text"] == SWED
    #   stripped, tags unrendered — the store column is PLAIN text (L8)


def test_btj_plants_refuse_or_survive_as_named():
    for case in _fx("btj-plants.json")["cases"]:   # P15: REV-2 law ate the
        cleaned, refuse = laws.l8_clean(case["text"])   # dialogue/title leads
        if case["expect_verdict"]:                 # and shipped the quoteless
            assert refuse == case["expect_verdict"], case["name"]
            continue                               #   signature
        assert refuse is None, case["name"]
        assert laws.l7_size(cleaned) == case["expect_l7"], case["name"]
        if "expect_startswith" in case:
            assert cleaned.startswith(case["expect_startswith"]), case["name"]
        for banned in case.get("expect_no", []):
            assert banned not in cleaned, (case["name"], banned)


def test_a_whitespace_only_cleanup_refuses_to_store(tmp_path):
    # P11 writer-half (F-7): text that strips to NOTHING never stores.
    doc = {"mainEntity": {
        "hasTitle": [{"title": "Nattfjärden"}],
        "identifiedBy": [{"@type": "ISBN", "value": ISBN}],
        "summary": [{"label": "\"Citat.\"BTJ-häftet nr 1, 2020 Helhetsbetyg:"
                              " 5/x[WeDoBooks]"}]}}
    xs = _xs_bytes([_hit("f1akebf3nwnj9054", ISBN, "book")])
    routes = {XS: _resp(200, xs),
              **_rec("f1akebf3nwnj9054", doc)}
    _, _, packed = _wave(tmp_path, [ROW2], routes, lane="libris")
    assert packed[0]["verdict"] == "empty-after-cleanup"
    assert packed[0]["text"] is None


# ── L10/L11 manners ──────────────────────────────────────────────────────────
def test_pacing_pauses_before_every_hit_to_the_same_host(tmp_path):
    rows = [(1, "9789173710008", "T", "bok", None, None),
            (2, ISBN, "T", "bok", None, None)]
    path = _db(tmp_path, rows)
    spy, sleeps = Spy({ADL: _resp(404)}), []
    runner.run_wave(path, "adlibris", transport=spy,
                    sleep=sleeps.append, clock=lambda: 0.0,
                    ts="T")                        # frozen clock: gap always 0
    assert len(spy.calls) == 2 and sleeps == [runner.PACING_S]


def test_a_429_host_is_never_retried(tmp_path):
    rows = [(1, "9789173710008", "T", "bok", None, None),
            (2, ISBN, "T", "bok", None, None),
            (3, "9789173710039", "T", "bok", None, None)]
    report, spy, packed = _wave(tmp_path, rows, {ADL: _resp(429)})
    assert spy.calls.count(ADL + "9789173710008") == 1     # no retry, ever
    assert packed == [] or packed[0]["verdict"] == "wall1"
    assert len(packed) == 1                          # only the walled row
    assert report["unattempted_ids"] == [2, 3]       # blocklisted, UNMARKED


# ── §5 apply ─────────────────────────────────────────────────────────────────
def test_apply_never_overwrites_an_existing_text(tmp_path):
    rows = [(2, ISBN, "Nattfjärden", "bok", None, "Redigerad text.")]
    path = _db(tmp_path, rows)
    with pytest.raises(ap.ApplyRefused):             # P6 plant target
        ap.run_apply(path, "adlibris", [_store_row(2, ISBN)], backup=False)
    got = sqlite3.connect(path).execute(
        "SELECT baktext, baktext_checked FROM book WHERE id=2").fetchone()
    assert got == ("Redigerad text.", None)          # abort-all: nothing moved


def test_apply_refuses_a_row_whose_isbn_moved(tmp_path):
    rows = [(1, "9789173710008", "T", "bok", None, None),
            (2, "9789173710099", "T", "bok", None, None)]  # isbn MOVED after
    path = _db(tmp_path, rows)                      # the pack was built
    pack = [_store_row(1, "9789173710008"), _store_row(2, ISBN)]
    with pytest.raises(ap.ApplyRefused):             # P7: the AND isbn13 guard
        ap.run_apply(path, "adlibris", pack, backup=False)
    got = sqlite3.connect(path).execute(
        "SELECT id, baktext, baktext_checked FROM book ORDER BY id"). \
        fetchall()
    assert got == [(1, None, None), (2, None, None)]  # abort-ALL, not partial


def test_apply_never_touches_updated_or_book_key(tmp_path):
    path = _db(tmp_path, [ROW2])
    receipt = ap.run_apply(path, "adlibris", [_store_row(2, ISBN)],
                           backup=False)
    assert receipt["stored"] == 1
    got = sqlite3.connect(path).execute(
        "SELECT updated, book_key FROM book WHERE id=2").fetchone()
    assert got == ("t0", "key-2")                   # R7: machine fill, never


def test_a_title_edit_midwindow_never_aborts_the_wave(tmp_path):
    path = _db(tmp_path, [ROW2])                    # F-6: guard is id+isbn13
    pack = [_store_row(2, ISBN)]                    # ONLY — never book_key
    conn = sqlite3.connect(path)                    # (redigera re-keys EVERY
    conn.execute("UPDATE book SET title='Ny titel', book_key='nyckel-9',"   #
                 " updated='t9' WHERE id=2")        # owner save, VERIFIED)
    conn.commit()
    conn.close()
    receipt = ap.run_apply(path, "adlibris", pack, backup=False)
    assert receipt["stored"] == 1                   # the wave SURVIVES her edit


def test_a_poisoned_ok_row_rolls_back_the_mark_too(tmp_path):    # F-2
    """Gate F-2: `verdict ok` with no (or whitespace-only) text is POISON —
    a TERMINAL `adlibris:ok` token over no text, under a false "inget
    landat" alarm. The read-back now runs INSIDE the transaction, so the
    whole wave — the MARK included — rolls back: the db is byte-unchanged."""
    for gift, name in ((None, "g1.db"), ("   ", "g2.db")):
        path = _db(tmp_path, [ROW2], name=name)
        before = path.read_bytes()
        with pytest.raises(ap.ApplyRefused):
            ap.run_apply(path, "adlibris", [_store_row(2, ISBN,
                           text=gift)], backup=False)
        assert path.read_bytes() == before          # byte-identical, mark incl
        assert sqlite3.connect(path).execute(
            "SELECT baktext, baktext_checked FROM book WHERE id=2"
            ).fetchone() == (None, None)            # never marked, never stored


# ── --offline (the ship payload legs: tests/test_baktext_ship.py) ───────────
def test_offline_writes_nothing(tmp_path):
    path = _db(tmp_path, [ROW2])
    before = path.read_bytes()
    pack, rep = tmp_path / "pack.jsonl", tmp_path / "report.json"
    spy = Spy({ADL: _resp(404)})
    runner.main(["--lane", "adlibris", "--db", str(path), "--offline",
                 "--pack", str(pack), "--report", str(rep)], transport=spy)
    assert path.read_bytes() == before              # the ORIGINAL never moves
    assert json.loads(rep.read_text(encoding="utf-8"))["writes"] == 0
    rep2 = tmp_path / "report2.json"
    runner.main(["--lane", "adlibris", "--db", str(path), "--offline",
                 "--pack", str(tmp_path / "p2.jsonl"),
                 "--report", str(rep2)])            # no transport injected:
    assert path.read_bytes() == before              # the refusing transport
    assert json.loads(rep2.read_text(encoding="utf-8"))["writes"] == 0


def test_offline_refuses_the_protected_default_out_dir(tmp_path, monkeypatch,
                                                      capsys):        # F-3
    out = tmp_path / "out"
    (out / "packs").mkdir(parents=True)
    canary = out / "packs" / "adlibris.jsonl"
    canary.write_text("KANARIE", encoding="utf-8")
    monkeypatch.setattr(runner, "OUT_DEFAULT", str(out))
    monkeypatch.delenv(runner.OUT_ENV, raising=False)
    path = _db(tmp_path, [ROW2])
    with pytest.raises(SystemExit) as stop:         # LOUD, before any write
        runner.main(["--lane", "adlibris", "--db", str(path), "--offline"])
    assert stop.value.code == 2
    assert str(out / "packs") in capsys.readouterr().err   # names the wall
    assert canary.read_text(encoding="utf-8") == "KANARIE"  # NEVER overwritten
    monkeypatch.setenv(runner.OUT_ENV, str(tmp_path / "scratch-out"))
    assert runner.main(["--lane", "adlibris", "--db", str(path),           # a
                        "--offline"]) == 0                     # scratch runs
    assert (tmp_path / "scratch-out" / "packs" / "adlibris.jsonl").exists()
