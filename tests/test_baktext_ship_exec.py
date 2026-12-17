"""MC 13534 (M13 W4FIX) — the ship's REAL exec path, EXECUTED.

The live wave died fail-closed at `eval "$CMD"` (scripts/baktext_ship.sh:69):
eval re-expanded the guest's $rc/$? HOST-SIDE under set -u ("rc: unbound
variable") and the guest never ran — while every --dry leg stayed green,
because --dry never evals (third occurrence of the untested-criterion class;
the fix made the exec path a real argv array precisely so THIS file can run
it). ship.sh runs REAL (dry OFF) against a PATH-shim `ssh` fixture that
records its argv: a PATH fixture, NEVER a call to 192.168.5.22 — the shim
shadows ssh so nothing can reach a host, and the assertions read the wire
shape off the capture: (a) rc 0, no host-side crash, ssh called;
(b) round-trip identity dry==real — the captured b64 decodes to the SAME
sha256 as the --dry payload and the guest script is byte-identical to the
human form's; (c) `rc=$?`/`exit $rc` reach ssh LITERAL; (d) the plant —
the eval form restored into a fixture copy turns the exec legs RED (leg
(d) runs it in-suite; the external transcript rides BAKTEXT_SHIP_SH, the
conftest corpus-env precedent).
"""
import base64
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SHIP = REPO / "scripts" / "baktext_ship.sh"
ISBN = "9789173710015"
SWED = ("Syskonen ärvde stugan vid sjön och inget av bråket som följde "
        "med. Tystnaden vägde mindre än orden hon aldrig fick säga.")

# The PATH fixture: the ONLY ssh this test may resolve. Records argv (one
# word per line, order kept) to $SSH_ARGV_LOG and reports success. It never
# touches a network — that is the whole point of shimming it.
SHIM = """#!/bin/sh
for a in "$@"; do printf '%s\\n' "$a"; done > "$SSH_ARGV_LOG"
exit 0
"""


def _ship(tmp_path, *, dry, run="real", script=None):
    """ship.sh REAL (or --dry) with `ssh` resolved from the PATH shim.
    Each RUN gets its own dir (own shim, own argv log — a missing log IS
    the evidence that ssh was never called). The baked --db STRING is
    run-independent, so dry and real bake byte-identical payloads.
    BAKTEXT_SHIP_SH points the suite at a fixture copy (the red-transcript
    runner); None means the repo script."""
    if script is None:
        script = Path(os.environ.get("BAKTEXT_SHIP_SH") or SHIP)
    work = tmp_path / run
    work.mkdir()
    pack = work / "pack.jsonl"
    pack.write_text(json.dumps(
        {"id": 2, "book_key": "key-2", "isbn13": ISBN, "text": SWED,
         "source": "adlibris", "isbn_echoed": ISBN, "url": "u", "ts": "T",
         "verdict": "ok", "format_proven": "bok"},
        ensure_ascii=False) + "\n", encoding="utf-8")
    shim = work / "shim"
    shim.mkdir()
    (shim / "ssh").write_text(SHIM, encoding="utf-8")
    (shim / "ssh").chmod(0o755)
    log = work / "ssh-argv.txt"
    env = {**os.environ, "PATH": f"{shim}{os.pathsep}{os.environ['PATH']}",
           "SSH_ARGV_LOG": str(log)}
    cmd = ["bash", str(script), "--lane", "adlibris", "--pack", str(pack),
           "--db", str(tmp_path / "liselott.db")]
    if dry:
        cmd.append("--dry")
    proc = subprocess.run(cmd, capture_output=True, text=True,
                          cwd=str(REPO), env=env, timeout=120)
    argv = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
    return proc, argv


# ── (a) the REAL path runs on the host and actually calls ssh ───────────────
def test_real_run_exits_zero_and_calls_ssh(tmp_path):
    """(a) the live failure class: set -u killed the host at eval before
    ssh — rc must be 0 here and the shim must have been invoked."""
    proc, argv = _ship(tmp_path, dry=False)
    assert proc.returncode == 0, proc.stderr
    assert "unbound variable" not in proc.stderr
    assert argv, "ssh was never called — the guest never ran"


# ── (b) wire shape + round-trip identity dry == real ────────────────────────
def test_captured_argv_is_the_qm_command_and_one_guest_word(tmp_path):
    """(b1) the argv real mode hands to ssh, verbatim: qm guest exec 106
    --timeout 600 -- /bin/sh -c <ONE quoted word> — no host-shell splice."""
    proc, argv = _ship(tmp_path, dry=False)
    assert proc.returncode == 0, proc.stderr
    assert argv[:10] == ["root@192.168.5.22", "qm", "guest", "exec", "106",
                         "--timeout", "600", "--", "/bin/sh", "-c"]
    assert len(argv) == 11, argv
    guest = argv[-1]
    assert guest.startswith("'") and guest.endswith("'")
    assert "'" not in guest[1:-1]        # quoted whole; nothing to escape


def test_dry_and_real_carry_the_identical_payload(tmp_path):
    """(b2) round-trip identity: the captured b64 decodes to the SAME
    sha256 as the --dry payload, and the whole guest script is byte-
    identical to the §5 human form's — the wave applies what --dry showed."""
    proc_r, argv = _ship(tmp_path, dry=False)
    assert proc_r.returncode == 0, proc_r.stderr
    proc_d, argv_dry = _ship(tmp_path, dry=True, run="dry")
    assert proc_d.returncode == 0, proc_d.stderr
    assert argv_dry == []                # --dry still only PRINTS
    dry_guest = re.search(r"/bin/sh -c '(.*)'\"$",
                          proc_d.stdout.strip()).group(1)
    guest = argv[-1][1:-1]
    assert guest == dry_guest
    digests = {hashlib.sha256(base64.b64decode(
        re.search(r"printf %s (\S+) \| base64 -d", g).group(1))).hexdigest()
        for g in (guest, dry_guest)}
    assert len(digests) == 1
    assert base64.b64decode(
        re.search(r"printf %s (\S+) \| base64 -d", guest).group(1)
    ).decode("utf-8").startswith("LANE = 'adlibris'")


# ── (c) the guest's rc plumbing survives the host unexpanded ───────────────
def test_guest_rc_plumbing_arrives_literal(tmp_path):
    """(c) `rc=$?`/`exit $rc` are LITERAL in the word ssh receives — host-
    side expansion (the live killer) or substitution never reaches the wire."""
    proc, argv = _ship(tmp_path, dry=False)
    assert proc.returncode == 0, proc.stderr
    assert "rc=$?; rm -f /tmp/baktext_apply.py; exit $rc" in argv[-1]


# ── (d) the plant: the eval form back in → the exec legs go RED ────────────
def test_plant_eval_form_the_exec_leg_dies_again(tmp_path):
    """A gate that never ran red is not a gate: restore `eval "$CMD"` into
    a fixture copy and the REAL run dies host-side again — rc!=0, unbound
    variable, and ssh NEVER called (the live 2026-12-17 shape). The copy
    carries a baktext_apply.py symlink so HERE/ resolves like scripts/."""
    src = SHIP.read_text(encoding="utf-8")
    plant = src.replace('    "${SSH_ARGV[@]}"', '    eval "$CMD"')
    assert plant != src, "plant found no exec line — the fix shape changed"
    (tmp_path / "baktext_apply.py").symlink_to(
        REPO / "scripts" / "baktext_apply.py")
    p = tmp_path / "baktext_ship.sh"          # HERE = tmp_path, via symlink
    p.write_text(plant, encoding="utf-8")
    proc, argv = _ship(tmp_path, dry=False, script=p)
    assert proc.returncode != 0
    assert "unbound variable" in proc.stderr
    assert argv == []
