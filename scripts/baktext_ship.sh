#!/usr/bin/env bash
# MC 13529 (M13 W2) — the BAKTEXTEN ship: builds the §5 apply payload EXACTLY
# (scripts/baktext_apply.py + the wave's pack rows baked as literals), ships it
# base64 over the proven cover-program data lane (the wave15_ship.sh shape:
# no owner cookie, no owner form, no session anywhere in M13) and runs it
# INSIDE the vm106 guest as appsvc. Guarded WHERE id AND isbn13 AND baktext
# IS NULL + marker REPLACE live in the payload body, never here.
# W2 SHIPS BUT NEVER RUNS IT IN THE GUEST (--dry prints the command; W4–W7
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

# The §5 command, verbatim shape (raw OUT/ERR arrive as JSON strings,
# latin-1 — re-encode centrally, kb 667e3137).
CMD="ssh root@192.168.5.22 \"qm guest exec 106 --timeout 600 -- "
CMD+="/bin/sh -c 'printf %s ${B64} | base64 -d > /tmp/baktext_apply.py; "
CMD+="chmod 644 /tmp/baktext_apply.py; sudo -u appsvc env -i "
CMD+="HOME=/var/lib/vm106-app-liselott PATH=/usr/bin:/bin SHELL=/bin/sh "
CMD+="/var/lib/vm106-venvs/liselott/bin/python3 /tmp/baktext_apply.py; "
CMD+="rc=\$?; rm -f /tmp/baktext_apply.py; exit \$rc'\""

if [[ "$DRY" == 1 ]]; then
    printf '%s\n' "$CMD"
else
    eval "$CMD"
fi
