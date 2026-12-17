"""MC 13534 (M13 W4FIX) + MC 13535 (W4FIX-2) — the ship's REAL exec path.

Two live failure classes, both dead here and nowhere else: (1) `eval "$CMD"`
re-expanded the guest's $rc/$? HOST-SIDE under set -u ("rc: unbound
variable") and the guest never ran while every --dry leg stayed green; (2)
tonight's ship (2026-12-17) then died "Argument list too long" — the 585 KB
b64 rode as ONE /bin/sh -c word and execve allows MAX_ARG_STRLEN = 128 KB
per argv word (guest verified untouched, zero /tmp/baktext* files). The REAL
path is now a CHUNKED transport: per <=96 KB b64 chunk one qga call stages
`/tmp/baktext_pack.b64` (`>` then `>>`), and the FINAL call verifies the
staged bytes against a HOST-side computed sha256 (carried as its own
literal in that word) BEFORE executing — mismatch aborts, rm, never exec —
then runs the UNCHANGED §5 exec shape, still ONE apply in ONE transaction.

ship.sh runs REAL (dry OFF) against a PATH-shim `ssh` fixture that records
EVERY call's argv (a PATH fixture, NEVER a call to 192.168.5.22 — the shim
shadows ssh so nothing can reach a host). With SSH_STAGE_DIR the shim also
SIMULATES the guest: it rewrites the fixed /tmp paths into the fixture dir
and executes the shipped word through `sh`, so the verify/apply/cleanup
shell code on the wire is the code under test. Legs: (a) rc 0, ssh called,
1 KB payload == 2 calls (stage+exec); (b1) every call is the qm command
with ONE pre-quoted guest word; (b2) dry==real — reassembled real chunks
decode to the payload whose sha256 is exactly --dry's printed line; (c) the
final word carries the §5 rc-plumbing and the exec shape literal, with the
expected sha as its own literal; (d1) the eval plant — the exec legs die
again host-side if eval is restored; (d2) the E2BIG plant — restore the
single-word transport and tonight's real death ("Argument list too long")
reproduces before the shim is ever called; (e) 200 KB payload -> >=4 calls,
every single argv word <=100 KB; (f) corruption plant: the shim mutates one
byte of chunk 2 -> the final verify aborts, exec NEVER happens, the receipt
says sha-mismatch; (g) the clean simulated run verifies, executes ONCE and
leaves no stage files. The verify-abstent plant of leg (f) (VERIFY neutered
-> exec proceeds -> leg RED) is an external transcript,
$B/.tmp/W4-red-transport.txt, the BAKTEXT_SHIP_SH conftest-corpus precedent.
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
QM_PREFIX = ["root@192.168.5.22", "qm", "guest", "exec", "106",
             "--timeout", "600", "--", "/bin/sh", "-c"]
STAGE_GUEST = "/tmp/baktext_pack.b64"
# Wire law of MC 13535: an execve'd argv word above 128 KB (MAX_ARG_STRLEN)
# is E2BIG before any host shell sees it. 100 KB is the DoD's assert bound;
# the script chunks at 96000 b64 bytes + fixed text, strictly inside it.
ARGV_WORD_MAX = 100 * 1024
GUEST_EXEC = ("sudo -u appsvc env -i HOME=/var/lib/vm106-app-liselott "
              "PATH=/usr/bin:/bin SHELL=/bin/sh "
              "/var/lib/vm106-venvs/liselott/bin/python3")
CLEANUP_LIT = ("rc=$?; rm -f /tmp/baktext_apply.py /tmp/baktext_pack.b64;"
               " exit $rc")

# The PATH fixture: the ONLY ssh this test may resolve. Records EVERY call's
# argv (one JSON list per line, order kept) to $SSH_ARGV_LOG — a missing log
# IS the evidence that ssh was never called. It never touches a network.
# With SSH_STAGE_DIR it additionally SIMULATES the guest: each recorded
# /bin/sh -c word is unquoted (as the proxmox host's shell would), the two
# fixed /tmp paths are rewritten into the stage dir, the §5 exec prefix is
# swapped for a fixture that only MARKS the exec, and the word runs through
# sh — the shipped verify/apply/cleanup code executes verbatim.
# SSH_CORRUPT_AFTER=<n> flips ONE byte mid-stream of the staged pack after
# the n-th stage call (the guest-side corruption the verify must catch).
SHIM = """#!/usr/bin/env python3
import json, os, subprocess, sys

args = sys.argv[1:]
with open(os.environ["SSH_ARGV_LOG"], "a") as f:
    f.write(json.dumps(args) + "\\n")
stage = os.environ.get("SSH_STAGE_DIR")
if not stage:
    sys.exit(0)
word = args[-1]
assert word.startswith("'") and word.endswith("'"), word[:20]
assert "'" not in word[1:-1], "guest word must ride as ONE pre-quoted word"
script = word[1:-1]
script = script.replace("/tmp/baktext_pack.b64", os.path.join(stage, "pack.b64"))
script = script.replace("/tmp/baktext_apply.py", os.path.join(stage, "apply.py"))
script = script.replace(
    "sudo -u appsvc env -i HOME=/var/lib/vm106-app-liselott"
    " PATH=/usr/bin:/bin SHELL=/bin/sh"
    " /var/lib/vm106-venvs/liselott/bin/python3",
    os.path.join(stage, "exec-fixture.sh"))
proc = subprocess.run(["sh", "-c", script])
n = os.environ.get("SSH_CORRUPT_AFTER")
if n and script.startswith("printf %s "):
    calls = [json.loads(ln) for ln in open(os.environ["SSH_ARGV_LOG"])]
    staged = sum(1 for c in calls if c[-1][1:-1].startswith("printf %s "))
    if staged == int(n):
        p = os.path.join(stage, "pack.b64")
        b = bytearray(open(p, "rb").read())
        i = min(len(b) - 8, 100000)      # inside chunk 2, never padding
        b[i] = 65 if b[i] != 65 else 66
        open(p, "wb").write(bytes(b))
sys.exit(proc.returncode)
"""


def _pack_rows(kb):
    """A valid pack of ~kb KB total (WET: one shape, padded text)."""
    if kb <= 4:
        return [{"id": 2, "book_key": "key-2", "isbn13": ISBN,
                 "text": "n" * (kb * 1000), "source": "adlibris",
                 "isbn_echoed": ISBN, "url": "u", "ts": "T",
                 "verdict": "ok", "format_proven": "bok"}]
    rows, size, rid = [], 0, 2
    while size < kb * 1024:
        row = {"id": rid, "book_key": f"key-{rid}", "isbn13": ISBN,
               "text": "n" * 5000, "source": "adlibris",
               "isbn_echoed": ISBN, "url": "u", "ts": "T",
               "verdict": "ok", "format_proven": "bok"}
        size += len(json.dumps(row, ensure_ascii=False)) + 1
        rows.append(row)
        rid += 1
    return rows


def _ship(tmp_path, *, dry=False, run="real", script=None, kb=None,
          simulate=False, corrupt_after=None):
    """ship.sh REAL (or --dry) with `ssh` resolved from the PATH shim.
    Each RUN gets its own dir (own shim, own argv log, own stage). The
    baked --db STRING is run-independent, so dry and real bake
    byte-identical payloads. BAKTEXT_SHIP_SH points the suite at a fixture
    copy (the red-transcript runner); None means the repo script."""
    if script is None:
        script = Path(os.environ.get("BAKTEXT_SHIP_SH") or SHIP)
    work = tmp_path / run
    work.mkdir()
    rows = _pack_rows(kb) if kb else [
        {"id": 2, "book_key": "key-2", "isbn13": ISBN, "text": SWED,
         "source": "adlibris", "isbn_echoed": ISBN, "url": "u", "ts": "T",
         "verdict": "ok", "format_proven": "bok"}]
    pack = work / "pack.jsonl"
    pack.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n"
                            for r in rows), encoding="utf-8")
    shim = work / "shim"
    shim.mkdir()
    (shim / "ssh").write_text(SHIM, encoding="utf-8")
    (shim / "ssh").chmod(0o755)
    log = work / "ssh-argv.txt"
    env = {**os.environ, "PATH": f"{shim}{os.pathsep}{os.environ['PATH']}",
           "SSH_ARGV_LOG": str(log)}
    if simulate:
        stage = work / "stage"
        stage.mkdir()
        env["SSH_STAGE_DIR"] = str(stage)
        fixture = stage / "exec-fixture.sh"
        fixture.write_text(f'#!/bin/sh\nprintf exec >> "{stage}/exec.log"\n'
                           "exit 0\n", encoding="utf-8")
        fixture.chmod(0o755)
    if corrupt_after is not None:
        env["SSH_CORRUPT_AFTER"] = str(corrupt_after)
    cmd = ["bash", str(script), "--lane", "adlibris", "--pack", str(pack),
           "--db", str(tmp_path / "liselott.db")]
    if dry:
        cmd.append("--dry")
    proc = subprocess.run(cmd, capture_output=True, text=True,
                          cwd=str(REPO), env=env, timeout=180)
    calls = ([json.loads(ln) for ln in log.read_text(encoding="utf-8").splitlines()]
             if log.exists() else [])
    return proc, calls, work


def _copy_ship(tmp_path, name, transform):
    """A planted fixture copy of ship.sh; the baktext_apply.py symlink makes
    HERE/ resolve like scripts/."""
    src = SHIP.read_text(encoding="utf-8")
    plant = transform(src)
    assert plant != src, f"{name}: plant found no target — the fix shape changed"
    (tmp_path / "baktext_apply.py").symlink_to(REPO / "scripts" / "baktext_apply.py")
    p = tmp_path / f"baktext_ship_{name}.sh"
    p.write_text(plant, encoding="utf-8")
    return p


def _stage_chunks(calls):
    """The b64 chunks reassembled from the recorded stage words, in wire
    order, exactly as the guest concatenates them."""
    chunks = []
    for argv in calls:
        body = argv[-1][1:-1]
        m = re.fullmatch(rf"printf %s (\S+) >>? {re.escape(STAGE_GUEST)}",
                         body)
        if m:
            chunks.append(m.group(1))
    return chunks


# ── (a) the REAL path runs on the host, calls ssh, and a 1 KB payload ────────
#    is exactly 2 calls: stage + exec
def test_real_run_exits_zero_and_calls_ssh(tmp_path):
    """(a) the live failure classes: set -u killed the host at eval before
    ssh, then the one-word transport died E2BIG — rc must be 0 here, the
    shim invoked, and the small (1 KB) payload = 2 calls, stage+exec."""
    proc, calls, _ = _ship(tmp_path, kb=1)
    assert proc.returncode == 0, proc.stderr
    assert "unbound variable" not in proc.stderr
    assert calls, "ssh was never called — the guest never ran"
    assert len(calls) == 2, [len(c) for c in calls]


# ── (b1) every call is the qm command with ONE pre-quoted guest word ────────
def test_every_call_is_the_qm_command_and_one_guest_word(tmp_path):
    """(b1) each argv real mode hands to ssh: qm guest exec 106 --timeout
    600 -- /bin/sh -c <ONE quoted word> — no host-shell splice, nothing to
    escape inside."""
    proc, calls, _ = _ship(tmp_path, kb=1)
    assert proc.returncode == 0, proc.stderr
    for argv in calls:
        assert argv[:10] == QM_PREFIX, argv[:10]
        assert len(argv) == 11, argv
        guest = argv[-1]
        assert guest.startswith("'") and guest.endswith("'")
        assert "'" not in guest[1:-1]        # quoted whole; nothing to escape


# ── (b2) round-trip identity dry == real, by the sha256 line ─────────────────
def test_dry_and_real_carry_the_identical_payload(tmp_path):
    """(b2) dry==real: --dry prints the whole chunk plan and the final
    decoded sha256; the chunks recorded on the REAL wire reassemble to the
    payload carrying exactly that sha."""
    proc_r, calls, _ = _ship(tmp_path, kb=80)     # multi-chunk both sides
    assert proc_r.returncode == 0, proc_r.stderr
    proc_d, calls_d, _ = _ship(tmp_path, dry=True, run="dry", kb=80)
    assert proc_d.returncode == 0, proc_d.stderr
    assert calls_d == []               # --dry only PRINTS the plan, never sends
    dry_sha = [ln.split()[1] for ln in proc_d.stdout.splitlines()
               if ln.startswith("sha256 ")]
    assert len(dry_sha) == 1, proc_d.stdout
    real_b64 = "".join(_stage_chunks(calls))
    payload = base64.b64decode(real_b64)
    assert hashlib.sha256(payload).hexdigest() == dry_sha[0]
    assert payload.decode("utf-8").startswith("LANE = 'adlibris'")
    dry_chunks = [m.group(1) for ln in proc_d.stdout.splitlines()
                  if ln.startswith("call ")
                  for m in [re.search(rf"printf %s (\S+) >>? {re.escape(STAGE_GUEST)}", ln)]
                  if m]
    assert "".join(dry_chunks) == real_b64     # the plan IS the wire


# ── (c) the final word: §5 exec shape + rc plumbing + the expected sha ───────
def test_final_word_carries_exec_shape_rc_plumbing_and_expected_sha(tmp_path):
    """(c) semantics UNCHANGED: the final word runs the §5 env -i appsvc
    venv shape, keeps `rc=$?`/`exit $rc` LITERAL (host-side expansion was
    the live eval killer), and carries the host-computed sha256 as its own
    literal — the value the reassembled payload actually hashes to."""
    proc, calls, _ = _ship(tmp_path, kb=4)
    assert proc.returncode == 0, proc.stderr
    final = calls[-1][-1]
    assert GUEST_EXEC in final and CLEANUP_LIT in final
    assert "base64 -d /tmp/baktext_pack.b64 > /tmp/baktext_apply.py" in final
    payload = base64.b64decode("".join(_stage_chunks(calls)))
    sha = hashlib.sha256(payload).hexdigest()
    assert f'= "{sha}"' in final               # its own literal, host-computed
    assert f'= "{sha}"' not in "".join(_stage_chunks(calls))  # final word only


# ── (d1) the plant: the eval form back in → the exec legs die again ──────────
def test_plant_eval_form_the_exec_leg_dies_again(tmp_path):
    """A gate that never ran red is not a gate: restore `eval "…'$w'…"`
    into a fixture copy and the REAL run dies host-side again — the guest's
    $rc expands UNDER SET -u on the host ("rc: unbound variable"), the final
    ssh call is never made. (The live 2026-12-17 shape, MC 13534.)"""
    p = _copy_ship(tmp_path, "eval", lambda s: s.replace(
        '        "${SSH[@]}" "\'$w\'"',
        '        eval "ssh root@192.168.5.22 \\"qm guest exec 106 '
        '--timeout 600 -- /bin/sh -c \'$w\'\\""'))
    proc, calls, _ = _ship(tmp_path, script=p)
    assert proc.returncode != 0
    assert "unbound variable" in proc.stderr
    assert calls and "sha-mismatch" not in calls[-1][-1]   # final word never sent


# ── (d2) the plant: the single-word transport back in → tonight's death ──────
def test_plant_single_word_transport_dies_argument_list_too_long(tmp_path):
    """The class that killed 2026-12-17: ONE /bin/sh -c word over
    MAX_ARG_STRLEN. Chunking off (CHUNK_BYTES raised) on a 200 KB payload
    puts the whole b64 in one word — execve answers E2BIG, bash prints
    "Argument list too long", and the shim is NEVER called (the guest
    stays untouched, exactly the live receipt)."""
    p = _copy_ship(tmp_path, "e2big",
                   lambda s: s.replace("CHUNK_BYTES=96000",
                                       "CHUNK_BYTES=1000000000"))
    proc, calls, _ = _ship(tmp_path, script=p, kb=200)
    assert proc.returncode != 0
    assert "Argument list too long" in proc.stderr, proc.stderr
    assert calls == []


# ── (e) chunking: 200 KB payload, >=4 calls, EVERY word <=100 KB ────────────
def test_200kb_payload_chunks_with_argv_under_100kb(tmp_path):
    """The DoD leg the real ship never had: a 200 KB payload stages across
    >=4 qga calls and NO single argv word anywhere on any call crosses
    100 KB — the per-word bound that keeps execve clear of MAX_ARG_STRLEN."""
    proc, calls, _ = _ship(tmp_path, kb=200)
    assert proc.returncode == 0, proc.stderr
    assert len(calls) >= 4, len(calls)
    assert max(len(a.encode("utf-8")) for c in calls for a in c) <= ARGV_WORD_MAX
    stage_words = [c[-1][1:-1] for c in calls[:-1]]
    assert stage_words[0].endswith(f"> {STAGE_GUEST}")
    assert all(w.endswith(f">> {STAGE_GUEST}") for w in stage_words[1:])
    assert calls[-1][-1].startswith('\'[ "$(')   # the verify-gated final call


# ── (f) corruption: one mutated byte of chunk 2 → verify aborts, no exec ─────
def test_corrupted_chunk_aborts_before_exec_with_sha_mismatch(tmp_path):
    """The guest-sim plant: the shim flips ONE byte of staged chunk 2; the
    FINAL call's verify (the shipped shell code, executed) hashes the
    decoded bytes, mismatches the host-carried literal, aborts BEFORE
    execute: rc!=0, the receipt says sha-mismatch, the exec fixture NEVER
    runs, apply.py is never written, and the half stage is rm'd."""
    proc, calls, work = _ship(tmp_path, kb=200, simulate=True,
                              corrupt_after=2)
    assert proc.returncode != 0
    assert "baktext: sha-mismatch" in proc.stderr, proc.stderr
    stage = work / "stage"
    assert not (stage / "exec.log").exists()     # exec NEVER happened
    assert not (stage / "apply.py").exists()     # never even decoded
    assert not (stage / "pack.b64").exists()     # the abort rm'd the half
    assert len(calls) >= 4


# ── (g) the clean simulated run: verify, exec ONCE, no stage left behind ─────
def test_clean_staged_run_verifies_executes_once_and_leaves_no_stage(tmp_path):
    """Same guest-sim rig, uncorrupted: every chunk stages, the verify
    passes, the §5 exec fixture runs EXACTLY once (ONE apply), and the
    cleanup leaves neither pack nor apply on the guest."""
    proc, calls, work = _ship(tmp_path, kb=200, simulate=True)
    assert proc.returncode == 0, proc.stderr
    stage = work / "stage"
    assert (stage / "exec.log").read_text() == "exec"
    assert not (stage / "pack.b64").exists()
    assert not (stage / "apply.py").exists()
    assert len(calls) >= 4
