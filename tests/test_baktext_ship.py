"""MC 13529 (M13 W2 FIX cycle) — the ship payload BUILT and EXECUTED against
a scratch sqlite, in the guest's exact shape (gate DA-verdict-w2.md F-1/F-2).

The b64 from `baktext_ship.sh --dry` is decoded, written to a scratch dir
and run as a SUBPROCESS with `[python, -I, -S]`: no site-packages, no env,
no PYTHONPATH, a cwd OUTSIDE the repo — a plain python3, stdlib only. That
is what the vm106 venv hands /tmp/baktext_apply.py, and it is exactly where
b9fa4ed died: `json.dumps`-baked `null` NameError-ed and
`from scripts import baktext_laws` ModuleNotFoundError-ed. The §5 DoD line
is now measured by EXECUTING the payload, never by grepping it; the dry
shape-leg rides here too (moved out of test_baktext_harvest.py — the ship
contract is THIS file's concern; the offline legs stayed with the runner).
"""
import ast
import base64
import hashlib
import json
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

from app import db
from scripts import baktext_laws as laws

REPO = Path(__file__).resolve().parent.parent
ISBN = "9789173710015"
ISBN2 = "9789180068161"
SWED = ("Syskonen ärvde stugan vid sjön och inget av bråket som följde med. "
        "Den första vintern ensam bland isarna lärde henne att tystnaden "
        "vägde mindre än orden hon aldrig fick säga, och att arvet inte var "
        "huset utan minnenas vikt.")


# ── scratch db + pack (the harvest file's house shape, WET first) ────────────
def _db(tmp_path, rows, name="liselott.db"):
    """rows: (id, isbn13|None, title, format, baktext_checked, baktext)."""
    path = tmp_path / name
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


def _pack_row(rid, isbn, text=None, verdict="ok"):
    return {"id": rid, "book_key": f"key-{rid}", "isbn13": isbn,
            "text": text, "source": "adlibris", "isbn_echoed": isbn,
            "url": "u", "ts": "T", "verdict": verdict,
            "format_proven": "bok"}


def _pack_file(tmp_path, rows):
    pack = tmp_path / "pack.jsonl"
    pack.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n"
                            for r in rows), encoding="utf-8")
    return pack


def _dry_payload(tmp_path, pack, db_path):
    """--dry, the payload reassembled EXACTLY as the W4FIX-2 chunked plan
    stages it: the plan's stage-call b64 chunks in order, verified against
    the machine `sha256` line --dry must print (MC 13535 — one 585 KB word
    died E2BIG on the wire, so the plan, not one line, is the contract)."""
    proc = subprocess.run(
        ["bash", str(REPO / "scripts" / "baktext_ship.sh"), "--lane",
         "adlibris", "--pack", str(pack), "--db", str(db_path), "--dry"],
        capture_output=True, text=True, cwd=str(REPO))
    assert proc.returncode == 0, proc.stderr
    out = proc.stdout
    assert "ssh root@192.168.5.22 \"qm guest exec 106 --timeout 600" in out
    assert "sudo -u appsvc env -i HOME=/var/lib/vm106-app-liselott" in out
    assert "rm -f /tmp/baktext_apply.py" in out
    calls = [ln for ln in out.splitlines() if ln.startswith("call ")]
    assert calls, out
    b64 = "".join(m.group(1) for ln in calls[:-1]
                  for m in [re.search(
                      r"printf %s (\S+) >>? /tmp/baktext_pack\.b64", ln)] if m)
    payload = base64.b64decode(b64)
    sha = [ln.split()[1] for ln in out.splitlines()
           if ln.startswith("sha256 ")]
    assert len(sha) == 1, out
    assert hashlib.sha256(payload).hexdigest() == sha[0]
    assert "base64 -d /tmp/baktext_pack.b64" in calls[-1]   # ONE final apply
    return payload.decode("utf-8")


def _guest_shape(tmp_path, payload):
    """The vm106 payload shape: script in a dir that is NOT a repo, plain
    python3, stdlib only (-I: no env/PYTHONPATH, -S: no site-packages).
    A `scripts` or `app` import dies here exactly as it dies in the guest."""
    script = tmp_path / "baktext_apply.py"
    script.write_text(payload, encoding="utf-8")
    return subprocess.run([sys.executable, "-I", "-S", str(script)],
                          capture_output=True, text=True, cwd=str(tmp_path),
                          timeout=120)


# ── F-1: the baked payload is a Python program, and it RUNS ──────────────────
def test_ship_dry_bakes_a_payload_the_guest_can_parse(tmp_path):
    """F-1a: PACK rides as a PYTHON literal (repr) — json.dumps'
    null/true/false NameError-ed at module exec, and ast.literal_eval of
    the PACK line is the exact instrument that died at b9fa4ed."""
    pack = _pack_file(tmp_path, [_pack_row(2, ISBN, text=SWED),
                                 _pack_row(3, ISBN2, verdict="notfound")])
    payload = _dry_payload(tmp_path, pack, tmp_path / "liselott.db")
    compile(payload, "baktext_apply.py", "exec")    # syntactically alive
    assert payload.startswith("LANE = 'adlibris'")  # §5: literals baked above
    assert "LAWS_SRC = " in payload                 # F-1b: laws ride along
    line = [ln for ln in payload.splitlines() if ln.startswith("PACK = ")][0]
    assert ast.literal_eval(line[len("PACK = "):]) == \
        [json.loads(ln) for ln in
         pack.read_text(encoding="utf-8").splitlines()]   # repr round-trips
    assert payload.count("WHERE id=? AND isbn13=? AND baktext IS NULL") == 2
    assert "token_merge" in payload and "TRIM(" not in payload   # N-9/§5
    assert not Path("/tmp/baktext_apply.py").exists()   # NOTHING executed


def test_the_ship_payload_executes_the_wave_for_real(tmp_path):
    """F-1b, the DoD line: the extracted payload EXECUTES in the guest
    shape and lands the pack — receipt + tokens + text + provenance,
    `updated`/`book_key` never moved, §5's backup written FIRST."""
    path = _db(tmp_path, [(2, ISBN, "Nattfjärden", "bok", None, None),
                          (3, ISBN2, "Stubbskogen", "bok", None, None)])
    pack = _pack_file(tmp_path, [_pack_row(2, ISBN, text=SWED),
                                 _pack_row(3, ISBN2, verdict="notfound")])
    proc = _guest_shape(tmp_path, _dry_payload(tmp_path, pack, path))
    assert proc.returncode == 0, proc.stderr        # it RUNS, end to end
    assert json.loads(proc.stdout) == {"stored": 1, "marked": 2,
                                       "lane": "adlibris",
                                       "tokens_unique_per_lane": True}
    got = sqlite3.connect(path).execute(
        "SELECT id, baktext, baktext_isbn, baktext_checked, updated,"
        " book_key FROM book ORDER BY id").fetchall()
    assert got == [(2, SWED, ISBN, "adlibris:ok", "t0", "key-2"),
                   (3, None, None, "adlibris:notfound", "t0", "key-3")]
    assert list(path.parent.glob("liselott.db.bak-baktext-*"))  # backup FIRST


def test_a_poisoned_payload_leaves_the_db_byte_unchanged(tmp_path):
    """F-2 through the SHIP: an `ok` row with text null committed the MARK,
    then b9fa4ed's read-back (AFTER commit) cried "inget landat" while the
    row sat terminally poisoned. The read-back now runs INSIDE the
    transaction: rc 1, the alarm is TRUE, the db is byte-identical."""
    path = _db(tmp_path, [(2, ISBN, "Nattfjärden", "bok", None, None)])
    before = path.read_bytes()
    pack = _pack_file(tmp_path, [_pack_row(2, ISBN, text=None)])
    proc = _guest_shape(tmp_path, _dry_payload(tmp_path, pack, path))
    assert proc.returncode == 1 and "inget landat" in proc.stderr
    assert path.read_bytes() == before              # the MARK rolled back too
    assert sqlite3.connect(path).execute(
        "SELECT baktext, baktext_checked FROM book WHERE id=2"
        ).fetchone() == (None, None)                # never poisoned


def test_the_baked_laws_section_is_the_grammar_the_repo_ships():
    """LAWS_SRC is no second implementation: the ship bakes the §5-apply
    section of scripts/baktext_laws.py VERBATIM (ONE source, the anchors) —
    exec'd standalone it must BEHAVE as the module the repo runs."""
    ns = {}
    exec(compile(laws.apply_laws_source(), "5-apply-laws", "exec"), ns)
    assert ns["LANES"] == laws.LANES
    for checked, verdict in ((None, "ok"), ("adlibris:wall1", "notfound"),
                             ("libris:wall2,adlibris:wall1", "size"),
                             ("libris:notfound", "wall1")):
        assert ns["token_merge"](checked, "adlibris", verdict) == \
            laws.token_merge(checked, "adlibris", verdict)
