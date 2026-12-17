#!/usr/bin/env bash
# MC 13529 (M13 W2) — the BAKTEXTEN ship: builds the §5 apply payload EXACTLY
# (scripts/baktext_apply.py + the wave's pack rows baked as literals), ships it
# base64 over the proven cover-program data lane (the wave15_ship.sh shape:
# no owner cookie, no owner form, no session anywhere in M13) and runs it
# INSIDE the vm106 guest as appsvc. Guarded WHERE id AND isbn13 AND baktext
# IS NULL + marker REPLACE live in the payload body, never here.
# W2 SHIPS BUT NEVER RUNS IT IN THE GUEST (--dry prints the plan; W4–W7
# execute); the payload itself IS executed — locally, against a scratch
# sqlite, in the guest's exact shape (tests/test_baktext_ship.py). This
# script is therefore the ONLY place 192.168.5.22 is NAMED in W2 — as text.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LANE="" PACK="" DRY=0
GUEST_DB="/var/lib/vm106-app-liselott/liselott-state/liselott.db"

usage() {
    echo "usage: baktext_ship.sh --lane <adlibris|libris> --pack <pack.jsonl>" \
         "[--db <guest-db>] [--dry]" >&2
    exit 2
}
while [[ $# -gt 0 ]]; do
    case "$1" in
        --lane) LANE="${2:-}"; shift 2 ;;
        --pack) PACK="${2:-}"; shift 2 ;;
        --db) GUEST_DB="${2:-}"; shift 2 ;;
        --dry) DRY=1; shift ;;
        *) usage ;;
    esac
done
[[ "$LANE" == "adlibris" || "$LANE" == "libris" ]] || usage
[[ -n "$PACK" && -f "$PACK" ]] || usage

# /usr/bin/python3 is the runner runtime (§9 R9); the payload is one file:
# baked LANE/PACK/DB_PATH/LAWS_SRC literals ABOVE the apply body (§5's single
# b64). F-1a: PACK rides as repr() — a PYTHON literal, never json.dumps
# (whose null/true/false NameError-ed the payload at module exec). F-1b:
# LAWS_SRC rides as baktext_laws.py's anchored §5 section read by
# apply_laws_source() — ONE source for repo import and baked string; the
# payload resolves no `scripts.*` import in the guest. Both fates are proven
# by EXECUTION: tests/test_baktext_ship.py runs the extracted payload against
# a scratch sqlite in the guest shape (plain python3, stdlib only).
PAYLOAD="$(/usr/bin/python3 - "$LANE" "$PACK" "$GUEST_DB" \
              "$HERE/baktext_apply.py" "$HERE/.." <<'PY'
import json, sys
lane, pack, db, body, root = sys.argv[1:6]
sys.path.insert(0, root)
from scripts.baktext_laws import apply_laws_source
rows = [json.loads(ln) for ln in open(pack, encoding="utf-8") if ln.strip()]
header = (f"LANE = {lane!r}\nPACK = {rows!r}\nDB_PATH = {db!r}\n"
          f"LAWS_SRC = {apply_laws_source()!r}\n")
sys.stdout.write(header + open(body, encoding="utf-8").read())
PY
)"
B64="$(printf %s "$PAYLOAD" | base64 -w0)"

# W4FIX (MC 13534): the REAL path never evals — each word rides to ssh as a
# real argv array and no host shell ever parses the guest script (eval
# re-expanded the guest's \$?/\$rc HOST-SIDE under set -u and died pre-ssh).
# W4FIX-2 (MC 13535): but ONE word is also a hard wire limit — the real ship
# of 2026-12-17 died "Argument list too long": the 585 KB b64 rode as ONE
# /bin/sh -c word and execve enforces MAX_ARG_STRLEN = 128 KB per argv word
# (guest verified untouched, zero /tmp/baktext* files). The transport is
# therefore CHUNKED: per <=96 KB b64 chunk ONE qga call stages the pack
# (`>` first, `>>` the rest); the FINAL call VERIFIES the staged bytes
# against a sha256 computed HOST-SIDE pre-send and carried as its own
# literal in that word — mismatch aborts BEFORE execute and rm's the stage
# (never a half payload near the venv) — then decodes and runs the UNCHANGED
# §5 exec shape (same guest env -i appsvc venv) with the §5 cleanup.
# Semantics UNCHANGED: the payload still lands through ONE apply in ONE
# transaction; only how its bytes cross the wire changed. Proven by
# tests/test_baktext_ship_exec.py against a PATH-shim ssh (never the real
# binary): per-word <=100 KB, dry==real reassembly sha identity, and a
# corruption plant that must abort with sha-mismatch and NEVER exec.
STAGE="/tmp/baktext_pack.b64"
APPLY_PY="/tmp/baktext_apply.py"
CHUNK_BYTES=96000
EXPECTED_SHA="$(printf %s "$PAYLOAD" | sha256sum | cut -d" " -f1)"
mapfile -t CHUNKS < <(printf %s "$B64" | fold -w "$CHUNK_BYTES")
if [[ "${#CHUNKS[@]}" -eq 0 || -z "${CHUNKS[0]}" ]]; then
    printf 'baktext_ship: empty payload\n' >&2
    exit 3
fi

# The §5 command, verbatim shape (raw OUT/ERR arrive as JSON strings,
# latin-1 — re-encode centrally, kb 667e3137), split VERIFY | APPLY | CLEANUP
# so the verify gate is ONE plantable part (the exec legs' RED plant).
VERIFY='[ "$(base64 -d '"$STAGE"' | sha256sum | cut -d" " -f1)" = "'"$EXPECTED_SHA"'" ] || { rm -f '"$STAGE"'; echo "baktext: sha-mismatch" >&2; exit 1; }'
APPLY="base64 -d $STAGE > $APPLY_PY && chmod 644 $APPLY_PY && sudo -u appsvc env -i HOME=/var/lib/vm106-app-liselott PATH=/usr/bin:/bin SHELL=/bin/sh /var/lib/vm106-venvs/liselott/bin/python3 $APPLY_PY"
CLEANUP='rc=$?; rm -f /tmp/baktext_apply.py /tmp/baktext_pack.b64; exit $rc'

# One guest word per qga call, in order: stage chunks then the final word.
# The words are pre-quoted FOR THE REMOTE shell at send time (ssh joins
# argv; qm on the proxmox host must receive each script as ONE word,
# byte-identical to §5's single-quoted form). That needs quote-free words
# (b64 + fixed paths + literal $?/$rc); enforced before anything runs.
SSH=(ssh root@192.168.5.22 qm guest exec 106 --timeout 600 -- /bin/sh -c)
WORDS=()
for i in "${!CHUNKS[@]}"; do
    REDIR=">"
    if [[ "$i" -gt 0 ]]; then REDIR=">>"; fi
    WORDS+=("printf %s ${CHUNKS[$i]} $REDIR $STAGE")
done
WORDS+=("$VERIFY; $APPLY; $CLEANUP")
for w in "${WORDS[@]}"; do
    case "$w" in
        *"'"*) printf 'baktext_ship: guest script holds a single quote\n' >&2
               exit 3 ;;
    esac
done

if [[ "$DRY" == 1 ]]; then
    # The WHOLE chunk plan, human readable (each call printed as the §5
    # wire form it will send), machine-pinned tail: the final decoded
    # sha256 the last word verifies against — the reassembled plan and the
    # real wire must carry this exact payload (dry==real, exec legs (b2)).
    printf 'plan: %d qga call(s), <=%d b64 bytes each, staged to %s\n' \
        "${#WORDS[@]}" "$CHUNK_BYTES" "$STAGE"
    n=0
    for w in "${WORDS[@]}"; do
        n=$((n + 1))
        printf 'call %d: %s\n' "$n" \
            "ssh root@192.168.5.22 \"qm guest exec 106 --timeout 600 -- /bin/sh -c '${w}'\""
    done
    printf 'sha256 %s\n' "$EXPECTED_SHA"
else
    for w in "${WORDS[@]}"; do
        "${SSH[@]}" "'$w'"
    done
fi
