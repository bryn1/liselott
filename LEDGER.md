# LEDGER — Liselotts bokhylla

One ledger, repo root (PLAN-c3 §14). One line per milestone; details live in
the evidence file each line cites (`.audits/20261112-phase2/.tmp/`, gitignored
— the product repo carries the ledger, the audit trail stays beside it).
A line is only as fresh as the commit that wrote it; three or more commits
postdating a line make that line STALE — de-stale before quoting it.

- **M0+M1 foundation** (schema, seed importer, factory, mount) — DONE.
  Evidence `s1-evidence.md` (VERIFY_EXIT=0).
- **M2 auth** (password door, session guard, CSRF, login throttle) — DONE.
  Evidence `s2-evidence.md` (VERIFY_EXIT=0).
- **M3 enrichment + covers** (Libris/OL/GB resolvers, the one cover
  normalizer, `scripts/enrich_backfill.py` + F-2 convergence loop) — DONE.
  Evidence `s3-evidence.md` (VERIFY_EXIT=0).
- **M4 browse + search** (shelf, book page, search, prefixes) — DONE.
  Evidence `s4-evidence.md` (VERIFY_EXIT=0).
- **M5 owner doors** (add-door, omslag upload, wishlist, POST /backfill
  pinned cursor) — DONE. Evidence `s5-evidence.md` (VERIFY_EXIT=0).
- **H1** split app/enrich.py (431 lines) into single-concern modules — DONE
  (pure refactor). Evidence `h1-evidence.md`.
- **H2** omslag-saknas.svg wording reconciliation — DONE. Evidence
  `h2-evidence.md`.
- **M6 recommendation engine** — DONE (stage s6, T6.1–T6.4):
  - T6.1 `recommend.py` scorer — DONE (commit a102d95).
  - T6.2 /rekommendationer + dismiss — DONE (commit a220f5c).
  - T6.3 candidate-pool builder over the T5.6 core + `--authors` CLI + LIVE
    build — DONE (this commit). Pool: `sqlite3 /home/claudecode/liselott-build/liselott.db
    "SELECT COUNT(*) FROM candidate"` → **284** (2026-11-13, live OpenLibrary;
    five consecutive full passes new_candidates=0, §8 cap-40 honoured — last
    pass line: `mode=candidates total=247 scanned=247 processed=247
    fetched=40 failures=0 new_candidates=0 candidate_total=284`).
  - T6.4 POST /seed + POST /bundle HTTP ingest — DONE (this commit; the
    upsert core + both doors in `app/bundle.py`, named deviation from the
    plan's File line per the file-hygiene law, as `app/backfill.py` in M5).
- **M7 calm design pass** — DONE (stage s7, T7.1–T7.4):
  - T7.1 `DESIGN.md` (§9 table + FORBIDDEN verbatim) + tokens test both
    directions — DONE (commit 1d0904b).
  - T7.2 `scripts/contrast_check.py` over DESIGN.md, WCAG AA, planted-red
    proven (#9A948C → 2.79:1 exit 1; clean tree exit 0) — DONE (commit
    2eebc11).
  - T7.3 self-hosted Lora 400/700 woff2 + served OFL, `@font-face` with
    `font-display: swap`, relative src rides the one mount mechanism — DONE
    (commit 98a27bd).
  - T7.4 1280+375 screenshots × 7 pages, 14 describe-image notes (no
    overlap/garble), one real 375px defect found+fixed (`input[type=file]`
    11px overflow on redigera) — DONE (this commit). Evidence
    `.audits/20261112-M7-design/` + `s7-evidence.md` in the phase2 `.tmp/`.
- **Cover waves S12 / S12b (MC 12466)** — S12 committed (d7f1ed3, bounded
  fleet-browser pass over the build DB). Build-DB state measured by this seat
  2026-11-13 12:22 UTC (live `sqlite3`, wave 2 still running — treat as a
  floor): covers 72/724 (72 files in `covers/`), re-measured 12:34 UTC:
  covers 74/724 (74 files), manual+manual-url 27,
  `enrich_fail=1` 47, isbn13 671/724, candidate pool 284. Wave 2 report
  `s12b-covers-pass-report.csv` lands in the phase2 `.tmp/` beside this ledger.
- **T3.5/T3.6 live artifacts** (measured by this seat 2026-11-13, build DB
  `LISELOTT_DATA_DIR=/home/claudecode/liselott-build`): book 724 = 706 read +
  18 wishlist, ratings 6, ljudbok 52 (plan §5.8 outcome, exact); seed file
  sha256 matches the plan pin `420259164605b1b9…55ec24dc` byte-for-byte.
  Bundle `/home/claudecode/liselott-bundle/`: 724 lines, 45 carrying a cover
  (the T3.6 export predates the S12 cover waves), 2 chunks (893 310 B +
  211 050 B, both ≤ 900 000). ⇒ Re-export + re-chunk immediately before the
  runbook's bundle loop so covers won after T3.6 travel — noted in README.
- **M8 publish** — DONE (2026-11-13, MC 12451). The pre-publish version of
  this row measured a clone that had no remote yet; the run then happened:
  `bryn1/liselott` PUBLIC on GitHub, `https://sibbamala.com/liselott` serving
  — fix wave c2 re-measured by GET 2026-11-13: `/` `/logga-in` `/healthz`
  200, `/satt-loesenord` 404 (owner password set, §6.1 forever),
  quarantined names 404. Production counts (724 books, 80 covers, 671 ISBN,
  candidate pool) are orchestrator rapport-measurements from the run — the
  rapport doors behind the login stay the authority, never this ledger.
  The publish chain it took, commit by commit, is the rows below this one:
  staging-gate public landing, window reopens, hotfix-2 quarantine 404s,
  hotfix-3 static-in-closed-state, hotfix-4 regression legs, and the
  live-500 hosting `mirror.cachebust=off` fix.
- **M9 docs (stage s9, MC 12448)** — T9.1 DONE (this commit): README.md
  written (Swedish usage section + English maintainer half, §4 env table, §13
  suite-location rule verbatim, CODE-ONLY statement, T8 runbook pointer,
  stale-seed-header warning, §11 backup story) + this LEDGER brought true.
  T9.1 DoD greps on this commit: the per-file placeholder count (plan T9.1's
  grep line, markers of the to-do family) is 0 for each file, and the two
  retired-mechanism greps that line names (the deleted seed token, the
  history-rewrite tool) are 0 on the README. Full suite on this tree: 403
  passed, exit 0 (measured 2026-11-13). Evidence `s9-evidence.md` in the
  phase2 `.tmp/`. Two stage findings, both outside the docs-only file
  ownership of this stage, filed for the orchestrator: (1) T9.2 NOT LANDED —
  `scripts/backup.sh`, `GET /backup` and `tests/test_backup.sh` are absent
  (grep-measured); it needs a code child; the README states the current truth
  meanwhile. CLOSED 2026-11-13 by the T9.2 row below. (2) T9.3's retired-string gate is RED in code files this docs
  stage may not edit: the shared 900 000-byte budget lives under a retired
  constant name with 15 measured hits (13 in `app/*.py`, 2 in
  `app/static/js/omslag-upp.js` comments — run T9.3's gate-2 grep for the
  exact list) and `scripts/enrich_backfill.py`'s header quotes a
  retired flag name (1 hit) — a rename pass (code profile) closes it, and it
  must keep LEDGER.md + README.md clean too (they are: measured 0 this
  session). CLOSED 2026-11-13 by the T9.3 gate-2 row below. The placeholder gate (plan's case-sensitive form) is GREEN
  (exit 1) on the whole tree; the only case-INsensitive substring hits are
  `todo` as a local variable name in `scripts/cover_pass.py` (lines
  241/250/259) and `tbd` inside opaque Libris record ids in a fixture —
  substring noise, not placeholders.
- **T9.3 gate-2 retired-name sweep (MC 12479)** — DONE (this commit): stage
  finding (2) closed. The ONE 900 000-byte budget is now named by each site's
  concern: `MAX_FETCH` (what the app reads back from an http response —
  providers + hitta-omslag), `MAX_UPLOAD` (uploads — the name §10 sanctions,
  unchanged), `MAX_BUNDLE_CHUNK` (`/bundle` — §10's other sanctioned name,
  unchanged). The invented skip-flag name is gone from
  `scripts/enrich_backfill.py`'s header and the two test docstrings that
  echoed it; the rule it recorded (P2-b) is unchanged. Gate-2 text hits on
  README.md + `app/` + `scripts/` went 16 → 0 (the `.pyc` echoes are stale
  gitignored caches and vanish on the next run); full suite on this tree: 403
  passed, exit 0. Stage finding (1) — T9.2 backup — lands in the same card.
- **T9.2 backup route + round-trip (MC 12479)** — DONE (this commit): stage
  finding (1) closed. `app/backup.py` is now the ONE mechanism (sqlite backup
  API + one `covers/` tar, dir 700 / files 600, keep-last-14);
  `scripts/backup.sh` (backup|list|restore [STEM]) and `GET /backup?kind=db|covers`
  both run it — the route streams a fresh snapshot from a temp dir it deletes
  as the response ends, the shell verb writes the pair it keeps. Plan DoD:
  `bash tests/test_backup.sh` exits 0 printing `BOOKS_RESTORED=724` — three
  consecutive green runs measured (corpus leg, §13). The gate went RED twice
  and both reds were real: the §11 file modes (planted: chmod removed → FAIL
  `db-filen ar inte 600`) and a genuine defect on the first draft — pruning by
  `stem*` glob ate the whole same-second `-NN` family, so retention kept 12
  pairs where it promised 14 (fixed to remove exactly each pair's two files).
  `tests/test_guard.py` adapted in the same commit: its logged-in sweep read
  `.text` on every protected path and `/backup` answers with a sqlite file —
  the gate-page claim now decodes leniently, the claim itself unchanged.
  README's backup story + the env table followed the implementation (the
  "NOT yet in this tree" claim is retired with this commit). Suite: 403
  passed, exit 0. Not covered here and unchanged: T9.3's `git log
  origin/main` leg lands with the M8 push, and the §11 weekly pull stays a
  named-actor runbook step, not a daemon.

- **M8 staging-gate fix — public root landing (MC 12451)** — DONE (this
  commit): the vm106 staging gate refused the product path (`GET /liselott/`
  → 302/235 B, floor 256 B; reconcile.log 2026-11-13T14:34:18Z) while the
  three live service apps answer 200 at their roots (fest40 1815 B, matapp
  12388 B, klartx 4056 B, measured 2026-11-13). §6.4's allow-list widened by
  EXACTLY one leg: the root, reads only (`_is_public_root` in `app/auth.py`)
  — `GET /` now answers 200 in every state: `templates/start.html` (fixed
  copy, zero book data, ONE state-legal door — window-open → "Välj ditt
  lösenord", configured → "Logga in") in the two open states, and the §6.1-
  pinned gate page in the closed one (already 200/>256 B — no second closed-
  state page added). Every data route keeps its guard. Sweep legs updated to
  assert `/` 200 + no-leak instead of 302 (`test_guard` three states,
  `test_no_leak` matrix with the >256 B floor pinned); the legs that proved
  a session by "/" answering 200 now prove it by the owner nav. Red-proven:
  the `/` assert planted to 302 → `assert 200 == 302` FAILED → reverted.
  Gate-equivalent curl on a seeded local server (configured state, both
  request shapes byte-identical): `200 577B`; six anonymous probes carry
  zero seed titles. Full suite on this tree: 403 passed, exit 0.

- **Gate fix wave c2 (MC 12451)** — DONE (this commit): both final gates
  returned verdicts on tree 7b1bc595 (HEAD 5429ce8): DA-verdict FIX
  (1×P1, 2×P2, 1×P3, seams), TEST-verdict FAIL (F-A P1; mutation 7/9, the
  two survivors the same shelf behaviour). Seven commits, one per fix,
  each test-first with its FAIL→PASS recorded in
  `.audits/20261112-phase2/.tmp/c2-fix-evidence.md`: FIX 0 the shelf
  groups keyed on read_year — one section per year, "Utan år" trailing,
  "Att läsa" last — and `tests/test_shelf_grouping.py` kills the corpus-
  shape blind spot (suite green over 583 headings before; RED on the
  one-section-per-book plant after); FIX 1 GET /byter-losenord + the nav
  door "Byt lösenord", happy path proven THROUGH the real server pages,
  not through a session shortcut (P1-1/F-C); FIX 2 this snapshot + the
  README brought true to the published reality (F-B/F-D/F-H; the venv
  line now names `virtualenv` — what actually runs on VM350); FIX 3 the
  ingest doors answer named 4xx — /seed 413 over 1 MiB, 400
  "otillräcklig kodning", 400 naming an unknown section, /bundle named-
  line 400s for domain errors with the WHOLE POST in one transaction
  (`store_cover commit=False`) and a rollback proof (P3-4); FIX 4 the
  dead duplicate `return rel` deleted (P4-5); FIX 5 the closed state 404s
  quarantined names AND /robots.txt — staging posture state-invariant
  (F-E/F-F); FIX 6 /.tmp/ ignored (F-J). Full suite on this tree:
  **436 passed, exit 0** (was 422 + 14 new legs). OUT of this wave,
  named: P2-3 golden corpus rows in the public tree await an OWNER ruling
  (untouched by dispatch); F-G mutmut layout is fleet-tooling; F-I file
  sizes stay debt — `app/seed.py` 342, `app/auth.py` 332, `app/bundle.py`
  ~310 after this wave, test files `test_seed_routes.py` ~530,
  `test_enrich_resolve.py` 536 — none past the 400/600 gates, all still
  split candidates per the clean-code doctrine.
- **Gate fix wave c3 (MC 12451)** — DONE (commits 07c2551..9d9d847, seven):
  both final gates came back GREEN on the c3 tree — TEST-verdict-c3 **PASS**
  (CONFIDENCE 0.88, suite 466 passed ×2) and DA-verdict-c3 **SHIP** (0.9),
  both pinning tree `# JUDGED: 6e7d5796e05395d5bf0adea4768f3a66e7d80f99a9ec6
  270cc101d65b451679a`. Six fixes + one hygiene note: F-A2 (P1) a non-int
  `read_year` 400s named at the door instead of killing the shelf on every
  read; F-B2 (P2) the /bundle rollback reaches the BYTES (a mid-loop cover
  write that fails now unlinks what it wrote); F-C2 (P2) `POST /seed` is
  atomic — one flagged row commits NOTHING; F-D2/F-G2 (P3) ONE value
  vocabulary pass, so no container reaches a bind and a bare string never
  becomes single-character garbage again; F-F2 (P3) `/VERSION` 404s
  anonymously like every other quarantined name; F-H2 (P3) the real-server UI
  leg stops flaking (per-run free port). The mutation pass scored **6/7
  killed** and named its survivor out loud: no test could reach the /bundle
  DB catch arm — which is exactly the finding c4 below was dispatched for.
- **Final fix wave c4 (MC 12451)** — DONE (this commit, four commits, one per
  fix, each test-first with its FAIL→PASS in
  `.audits/20261112-phase2/.tmp/c4-fix-evidence.md`): **FIX 1** F-L2 (P3) —
  the json-LEGAL lone surrogate. `"\ud800"` parsed, reached the strict-UTF-8
  TEXT bind and died there with a UnicodeEncodeError that is NOT a
  `sqlite3.Error`, so the door answered 500 past its own rollback AND past
  the cover unlink (verifier left `covers/1.jpg` on disk with zero rows). It
  was the M7 plant's live twin: the arm existed, nothing could reach it. Now
  refused in the vocabulary pass that already owns every other value shape,
  and the arm is `(sqlite3.Error, UnicodeEncodeError)` with three mid-loop
  plants (Integrity/Operational/UnicodeEncode) proving it unwinds to the
  named 400, the rolled-back count and the ZERO cover files. **FIX 2**
  F-L3/F-M (P3) — NUL and the C0/C1 bytes were STORED at both doors and rode
  into the markup of five served pages; one shared rule (`seed.unstoreable`)
  refuses them at /bundle's field pass and at /seed's row validator, naming
  line/field and printing the CODE POINT (a refusal that echoed the byte
  would serve what it refuses). §5.4's tab-form row is untouched — the flag
  path still routes it to `import_overrides.csv`. **FIX 3** F-L4 (P4) — the
  two numbers that lied: the header reason line said `FILE-SIZE 413` on a
  417-line file (number dropped, reason kept — a counted note stales the
  commit it is written in), and `POST /seed` answered the SHELF's row count
  as if it were the POST's (`parsed=1 stored=3`), now the rows that POST
  stored while the CLI keeps §5.9's audited whole-table meaning and says so
  on the run where they differ. **FIX 4** (this commit, the docs duty) — the
  README's two `436 passed` claims are true again, these two rows land, and
  every count in the older rows is read as what it is: a measurement of ITS
  OWN tree, never the current suite. Full suite on this tree: **494 passed,
  exit 0** (`466` at the c3 base + 28 legs this wave). File sizes this wave:
  `app/bundle.py` 449, `app/seed.py` 406 — both past the ceiling, both now
  carrying a numberless reason line that names the mechanism owning them, the
  split still the queued clean-code follow-up both dispatches named out of
  scope; `tests/test_seed_routes.py` 579, inside the 600 test gate. The
  reason lines sit in the gate's FIRST FIVE LINES (dod_hygiene rule (h1) reads
  `lines[:5]`, and the c3 note — line 47 of a 452-line file — was true prose
  but invisible to the instrument: `app/bundle.py` 452 and `app/seed.py` 407
  now open with the reason and point to the long note below. OUT of
  this wave, named: P2-3's golden corpus rows in the public tree still await
  an OWNER ruling, and the c3 verdict's F-L1 doc staleness is the class of
  finding this wave keeps having to sweep — a count in prose is a claim
  without an instrument behind it.
- **Test-suite wave c5 (MC 12451)** — DONE (this commit, two test-only commits
  + this docs duty; transcripts in
  `.audits/20261112-phase2/.tmp/c5-*-evidence`-set): knut's SEALED rerun died
  `7 failed, 462 passed, 25 errors` on a clean checkout because the corpus legs
  hard-required the personal export (§13: "a `pytest.skip` is FORBIDDEN"), so
  the suite ran ONLY on the host already holding her diary — path F made the
  clean-environment contract unmeetable and no commit-bound card here could
  ever PASS. `tests/conftest.py` is now the ONE locator (`LISELOTT_SEED_FILE` →
  the gitignored in-repo location → skip with a named reason) and the eight
  corpus files take the path from it, CLI legs included, so the suite and
  `import_seed.py`/`parse_digest.py` resolve the corpus through one mechanism.
  Both sides measured at this commit: **494 passed, exit 0** with the export
  (zero new skips — the pins still RUN here) and **462 passed, 32 skipped,
  exit 0** in a fresh clone without it (`tests/` and bare, same result). The
  gate's own red legs: a one-byte-mutated copy FAILS the pinned sha256
  (`1 failed`, the two digests printed side by side) and a
  `LISELOTT_SEED_FILE` naming no file ERRORS all five parse legs — absence
  skips, misconfiguration and drift do not. OUT of this wave, named: (a)
  `tests/test_backup.sh` still fails loudly on a missing export BY DESIGN (a
  hand-run round-trip runbook, not a collected leg); (b) `test_no_diary_in_git`
  legs 1+3 need a real `.git` — they fail in a git-ARCHIVE tree with no `.git`,
  VERIFIED pre-existing at base `1e65919` (`c5-archive-nogit-BASE-1e65919.txt`),
  so a rerun host that unpacks an archive instead of cloning needs an OWNER/
  verifier call: clone-based rerun, or a separate wave for that guard. (c)
  CORRECTION, measured 2026-11-14 (c7): the same no-`.git` `git archive` tree
  answered **3 failed + 1 skipped** across the two guard files together —
  (b)'s diary legs 1+3 plus the leg (b) never named, `test_static::
  test_app_version_is_the_current_head` (no `.git`: `APP_VERSION` answers the
  tree's VERSION file while the HEAD probe answers empty), the skip being leg
  2's corpus absence, not git; c6 (00a85e0) fixed the DIARY-guard class (the
  guard now walks the tree — measured green in the archive), while the
  version leg measures red in a 00a85e0 archive too (clone-only by
  construction) and rides the same clone-vs-archive rerun-host decision.

- **Docs fix wave c9 (MC 12451)** — DONE (four docs commits, one per concern,
  C-3+C-4 sharing one): the findings of the two S9 docs gates on MC 12448
  that the c6 test-only and c7 docs waves left standing — `DA-verdict.md` (FIX,
  CONFIDENCE 0.90, `# JUDGED: 1120d19e…`) and `DA-verdict-c2.md` (FIX,
  CONFIDENCE 0.86, `# JUDGED: 99417b7c…`), both under
  `~/.local/state/knut-dispatch/card-12448.out/` (c7's own corrections already
  ride inside the c5 row above; c6 and c8 were test-only). C-1: §CODE-ONLY now
  states the rule AND the exception that ships in the PUBLIC tree — the 18
  T1.3 goldens, `data-import/import_overrides.csv`, five title-named provider
  fixtures, three `app/` comments, 36 tracked files holding ≥1 whole diary
  title by the guard's own leg-2 parse (the 36th is README itself, via the
  word-shape class it documents) — with the guard's thresholds
  (K = 20 titles / 100 shape lines) and the OWNER RULING still PENDING (P2-3,
  MC 12440; recommendation synthetic-ize, no consent manufactured). C-2: the
  manual no longer sends her through a "Redigera" link `bok.html` emits only
  inside `{% if not bok.has_cover %}`; it says where editing/deleting actually
  runs, which link exists, that a covered book reaches the page by typed
  address, and the Known limits carry the gap plus MC 12493 (the card for the
  missing door — a PRODUCT finding, not a docs one). C-3: the lead line sells
  "real cover where one was found, calm fix-me placeholder where it was not"
  instead of 100 % covers. C-4: budgets are named by their owner — the export
  scripts' `LINE_BUDGET = 400_000` (refuses to write, pinned by
  `tests/test_bundle.py`) versus the doors' body caps 900 000 (/bundle) and
  1 048 576 (/seed); re-measured in-process: an 800 080-byte single line POSTs
  200 with `inserted=1`. README + LEDGER ONLY — no app, template, script or
  test touched, full suite on this tree **494 passed, exit 0**, byte-for-byte
  the base `5c6b420`'s count: ZERO test delta. Live site untouched (anonymous
  GETs were not even needed). Transcripts:
  `.audits/20261112-phase2/.tmp/c9-fix-evidence.md`.
- SUPERSEDED 2026-11-14 (MC 12501): the row below stands as the trail of
  the wave that built the public-read machinery and its write posture — its
  WHOLE-site read scope (the shelf unfiltered, search and recs public too)
  was narrowed the same day to the PUBLIC SET; see the public-scope row at
  the end of this ledger. The quoted ruling stands; the implemented scope
  it describes is DO NOT USE as the contract any more.
- **Public-read wave (MC 12497)** — DONE (four commits, one per concern:
  guard+templates / tests / robots / this docs row): OWNER RULING 2026-11-14
  (web chat, verbatim): "The website sibbamala.com/liselott should be public.
  All rate books should be public. Rating and whishing is blocked behind
  liselotts password". Reading is public on a CONFIGURED site (shelf, bok
  page, search, recs, covers, the data-free landing, healthz, robots,
  static — anonymous GET/HEAD only), writing is every POST refused non-2xx
  (the guard's 302, never a 2xx), the SETUP-STATE exception holds (no
  password set → the choose-password gate wraps the whole site, robots says
  Disallow then too), quarantines untouched in all states, and the owner's
  write UI (betyg form, fixa-link, "Visa inte igen") paints only in her
  session. Owner surfaces `/onska /lagg-till /redigera /rapa /backup
  /byter-losenord /logga-ut` and the machine doors stay behind the session.
  The auth-wall tests were REWRITTEN to the new per-route matrix
  (`tests/test_public_read.py` NEW; guard/no_leak/browse/search/prefix/
  login/change_pw re-cut), and the guard's 501-stub helper now decides via
  the url_map matcher (its old string compare shadowed converter routes the
  moment anonymous reads reached routing — the flip surfaced a latent test
  defect, fixed here). Suite: 494 → **504 passed, exit 0** (build clone,
  corpus legs green) and 462+32skipped → **471 passed, 33 skipped, exit 0**
  (clean clone, `git archive` check). TEN planted-REDs pasted with executed
  restores (P1 reads-off, P2 method-rule, P3 fresh-wrap, P4/P5 owner-UI-on-
  public-pages, P6/P9 robots both directions, P7 anon Set-Cookie, P8 owner
  write dead, P10 owner-surface leak into the read set) — the campaign's
  FIRST P1 attempt echoed its plant/restore instead of executing them, that
  self-catch is recorded in the transcript header. Password machinery,
  doors' authenticated behaviour, data-import/ and golden rows: untouched.
  LIVE site untouched — it still answers the pre-wave code until the
  orchestrator re-publishes (the README Status row states that, no live
  claim manufactured). Transcripts:
  `.audits/20261112-phase2/.tmp/public-read-evidence.md` + `planted-red.md`
  (host-local, MC-linked).
- **SEC-WAVE p2 — security fixes (MC 12497)** — DONE (six commits: one per
  finding F-1..F-5 + this docs row), curing the security gate
  `.audits/20261112-phase2/out/SEC-verdict-12497.md` (SHIP 0.86 with
  F-1 P2 + F-2/F-3/F-4 P3 + F-5 P4-cluster; every finding re-run red before
  the wave, green after). F-1: the three dual-method views (`/logga-in`,
  `/satt-loesenord`, `/byter-losenord`) branch on `method == POST` — the
  GET-renders/else-processes split let HEAD execute every state change (5
  wrong HEADs drained §6.2 and 429-locked her NEXT real login; a HEAD+body
  logged in and changed the password with both CSRF defences bypassed) — and
  `_csrf_gate` no longer skips HEAD: the ORIGIN rule checks it as it checks
  POST; the token rule deliberately stays a CSRF_METHODS rule (HEAD is
  READ_METHODS; token-checking it would 400 the anonymous public reads — the
  reading used, stated in the evidence). F-2: `/bok` and `/cover` bound-check
  the id against sqlite's signed-64-bit INTEGER domain before the bind — an
  id `>= 2**63` matches werkzeug's unbounded `\d+` and answered the anonymous
  500 + traceback measured LIVE through the edge; the route's own 404 answers
  instead. F-3: `_is_public_read` tolerates the ONE trailing slash and the
  five public views register their slash spelling as an explicit rule on the
  SAME endpoint — werkzeug 3.1.9 REMOVED the strict-slash redirect (probed: no
  RequestRedirect on this pin), so guard-tolerance alone would trade the login
  wall for the router's 404; writes keep the 302 refuse, all three states keep
  their wall shape, `url_for` unchanged. F-4: `client_ip` = CF-Connecting-IP
  (edge-overwritten on the proxied zone) else the SOCKET PEER, XFF never —
  AND `server.py` runs uvicorn with `proxy_headers=False`, because the
  default rewrote REMOTE_ADDR from the spoofer's own XFF BELOW the app (the
  app-half alone stayed green on test_client while the raw stack still
  answered 302 — the raw-suite leg pins both halves; residual documented:
  port-direct CF-header rotation, accepted by the wave's trust order). F-5:
  `QUARANTINED_NAMESPACES` answers the bare `.git`'s 404 for its
  extension-less children in every state (sweep legs ride the QUARANTINED
  matrix), and the factory pins `Cache-Control: no-store` on owner-session
  text/html beside its `Vary: Cookie` — anonymous public HTML unpinned, the
  static immutable pin asserted untouched. Carried P4s DOCUMENTED not fixed:
  the CSRF-400 fingerprint on anonymous PUT/DELETE/PATCH at allow-listed
  paths, and the app-level body cap behind the edge caps. auth.py grew to 444
  lines — header carries the one-line reason; the one-concern split is
  SCHEDULED for the next hygiene pass, not smuggled into security work.
  Suite 504 → **537 passed, exit 0** (build clone) / **504 passed, 33
  skipped, exit 0** (clean `git archive` clone — corpus legs skip by name; the
  33 new legs are corpus-free and every finding carries a red-before
  transcript, raw-socket ones included). LIVE site untouched — one anonymous
  read-only overflow GET (still 500: live runs the pre-wave code until the
  orchestrator re-publishes); ZERO POSTs off loopback; production state
  untouched (scratch `LISELOTT_DATA_DIR` only); nothing pushed. Transcripts:
  `.audits/20261112-phase2/.tmp/secwave-p2-evidence.md` (host-local,
  MC-linked).
- **Public-scope narrowing (MC 12501)** — DONE (four commits, one per
  concern: guard+filter / tests / landing copy / this docs row): OWNER
  RULING 2026-11-14 (web chat, verbatim): "Rated books and their ratings as
  well as whishlist shall be public. The rest behind password" — the NEWER
  ruling supersedes the same-day broader public-read scope above (both
  quotes stand on their cards; the newer binds). The PUBLIC SET is the
  books with `rating IS NOT NULL` plus the wishlist rows — ONE predicate,
  `app/books.py::PUBLIC_SET_SQL`, applied at the data layer by
  `load_books(public_only=…)` (shelf + bok) and composed into the cover
  probe: no second gate, no new route. `/sok` and `/rekommendationer`
  rejoin the guard's uniform 302; a private `/bok`/`/cover` id answers the
  SAME 302, SAME Location, as a nonexistent id (equal-answer legs —
  id-enumeration learns nothing); unrated titles are absent from every
  anonymous response BY NAME, corpus-scale (all 700 unrated rows grepped
  out of the anon shelf, zero title collisions verified); the owner sees
  everything unfiltered everywhere — her view changed NOTHING; fresh-state
  wrap, write refusals, quarantines, robots state-dependence and the
  password machinery untouched. Tests: matrix flipped + planted-REDs per
  new leg (transcripts in the evidence file). Retired-claim sweep:
  landing copy rewritten, README exposure section + status bullets
  rewritten truthfully, the MC 12497 LEDGER row carries a SUPERSEDED
  marker line beside this one (replace, not erase). Suite: 537 → **546
  passed, exit 0** (build clone, corpus legs green) and **512 passed,
  34 skipped, exit 0** (clean clone, `git archive` check, exit 0). LIVE
  site untouched — one anonymous read-only GET of the live shelf, ZERO
  writes (scratch `LISELOTT_DATA_DIR` only); live still answers the
  pre-wave posture until the orchestrator re-publishes. Transcripts:
  `.audits/20261112-phase2/.tmp/public-scope-evidence.md` (host-local,
  MC-linked). F-1 CURE (same card, same concern, 2026-11-14): the scope
  gate (SEC-verdict-12501, VERDICT SHIP) found `book.notes` rendered
  UNGATED on public `/bok` pages (books.py SELECT + bok.html render) —
  latent, 0 of 53 live public pages carried note text; by the ruling's
  "rest" clause notes are owner-only. The cure is ONE place at the data
  layer: `load_books(public_only=…)` now projects `NULL AS notes` — no
  second gate in any template (bok.html untouched), the "Läst" date stays
  public (it rides the rated-book card by design), the owner's view is
  unchanged (she keeps her notes everywhere she sees the book). Tests:
  the stale "the note ships with the page" leg flipped to the new
  contract; one new leg plants a note on a rated AND on a wishlist public
  book and asserts the exact strings absent from anon `/bok` + anon shelf,
  present on the owner's; planted-RED both pre-cure and with the cure gate
  forced off (transcripts). Suite: base 546 re-measured at 0b8d801 →
  **547 passed, exit 0** (build clone, corpus legs green, 103.7s). LIVE
  untouched (scratch `LISELOTT_DATA_DIR` only); nothing pushed.
  Transcripts: `.audits/20261112-phase2/.tmp/notes-gate-evidence.md`
  (host-local, MC-linked).
- **MC 12522 public entrance at `/` — DONE (this commit):** OWNER REPORT
  2026-11-14 (web chat, verbatim): "I want you to do a browser test of the
  live website sibbamala.com/liselott. I only get to thr logga in page."
  Measured cause (orchestrator, real chromium 17:52Z, re-read here against
  HEAD): an anonymous `GET /` rendered `templates/start.html`'s intro copy and
  ONE "Logga in" link — no entrance to the public shelf — while `/bibliotek`
  anonymously served every public card. The public promise had no path from
  the door the owner actually opens. THE CURE IS REUSE, NOT A MECHANISM:
  `routes.rot()`'s anonymous configured branch hands the landing
  `_hyllgrupper()` — the ONE shelf read `/bibliotek` already ran (extracted
  out of `_hylla()`, which now calls it: the shelf page's read is unchanged,
  one caller gained) — and the shelf's section loop MOVED OUT of
  `bibliotek.html` into `templates/_hyllan.html`, which BOTH `/bibliotek` and
  the landing include (used twice → extracted, the `_bokkort.html` rule: one
  card markup, never a copy). Zero new query path, zero new filter
  (`books.PUBLIC_SET_SQL` stays the ONE gate, applied at the fetch by
  `load_books(public_only=…)`), zero new template mechanism, zero auth code
  touched. `app/auth.py` is BYTE-IDENTICAL (proven by this commit's
  `git diff HEAD~1 --name-only` — it does not appear; the root leg is MC
  12451's `_is_public_root`/`PUBLIC_READ_PATHS`) — the guard did not widen one
  path, one method or one id. The logged-in landing is MEASURED byte-identical,
  not merely asserted: HEAD~1's tree (git-archive'd) and this one rendered
  through ONE script on identical scratch DBs, with only the `?v=` cache key and
  the CSRF token normalised — the owner's `/`, `/bibliotek`, `/bok/2`,
  `/onska`, `/sok` and the anonymous shelf/book pages answer byte for byte the
  same in the seeded AND the empty state (`.audits/20261114-mc12522/`,
  host-local); only the anonymous `/` changed. The extraction is
  whitespace-neutral ON PURPOSE — `-%}` on the partial's import, the pages'
  `{% include … -%}` and one trailing-newline note in the partial: a stray
  newline is enough to change a served page — and one new leg pins her `/`
  equal to `/bibliotek` byte for byte, so drift in the shared include goes red.
  The WRAPPED setup state keeps its data-free landing and
  the "Välj ditt lösenord" door (no password → no public, the setup-state
  exception); the closed state still never reaches the view. The door stays:
  "Logga in" is now the landing's small footer line (`.landnings-dorr`, two
  rules in app.css, DESIGN.md's existing tokens only — the token gate and
  `scripts/contrast_check.py` stay green).
  TESTS: `tests/test_public_landing.py`, 8 legs — the entrance renders cards +
  the "Att läsa" section under the intro; its card links are EXACTLY the set
  `/bibliotek` emits (equality, not a sample); zero private rows, using TWO
  synthetic unrated wishlist-less fixtures seeded in the test's OWN temp DB
  (never real titles from `data-import/`), absent by title, author, year
  heading and id link; the door stays; the owner's landing is still her own
  full shelf; the wrapped setup landing shows no shelf; the CONFIGURED-but-
  empty public shelf still renders (the empty-page-import seam
  `test_empty_owner_surface` guards, now on the landing too); plus the
  corpus-scale private absence over the real export (path F). `tests/test_no_leak.py`
  strengthened, not weakened: its corpus absence sweep now runs over the
  landing too, and the landing's byte-silence leg gained the
  `class="bok-lank"` non-vacuity leg (the four golden corpus rows are all
  PRIVATE, so the silence claim still bites). Planted-REDs, one per contract
  half — entrance removed / landing reading the UNFILTERED shelf / door
  removed — each went red on its own legs
  (`.audits/20261114-mc12522/planted-red.md`, host-local, MC-linked).
  Retired-claim sweep: "the fixed-copy landing", "data-free landing", "zero
  app data" and "the landing is still ZERO data" rewritten in README (intro,
  status bullet, exposure section) + `routes.py` + `start.html` + the
  `test_no_leak`/`test_guard` comments — grep-to-zero over the tree, the
  M8/MC 12451 and MC 12497 LEDGER rows left standing as history (this row
  supersedes their landing SHAPE only: the root leg, the >256 B floor and the
  one-door rule all still hold). ONE stale line knowingly left: `app/auth.py`
  still describes the landing as "fixed copy with zero app data" — this card
  was bound to leave auth.py byte-identical, so that comment is a one-line
  doc follow-up for the next card, not a licence to touch the guard here.
  Suite: base 547 → **555 passed, exit 0** (VM350 build clone, corpus legs
  green, 97.9 s — the venv named on the card,
  `/var/lib/vm106-venvs/liselott/bin/python3`, does not exist on this host;
  the repo's own `.venv` ran it) and **520 passed, 35 skipped, exit 0** from
  a clean `git archive` clone (the corpus legs skip by name). LIVE untouched
  — no request left this session, ZERO writes, scratch `LISELOTT_DATA_DIR`
  only; live still answers the pre-wave posture until the orchestrator
  re-publishes. Nothing pushed.
- **MC 12523 P2-3 RESOLVED — public repo synthetic-ized — DONE (two commits,
  one per concern: fixtures/cases, then the CSV move + gate):** OWNER RULING
  2026-11-14 (web chat, verbatim, recing the P2-3 recommendation): "Do rec for
  p2-p3". SUPERSEDES the P2-3-PENDING notes carried in the MC 12440-era rows
  (rows above, left standing as history): the public repo's tracked test
  material carried real diary content — 40+ files, 35 unique real ISBN-13s,
  real titles/authors in goldens, fixtures and `app/` comments — measured at
  `97911ce` with the guard's leg-2 parse (36 tracked files ≥1 whole title;
  a substring instrument, its artifact class named generically in README per
  this card). **c1 (fixtures + suite):** every tracked title/author/publisher/
  ISBN/provider-fixture rewritten to Swedish-shaped SYNTHETIC data preserving
  each parse property (åäö folds, dupe-variants, multi-author splitters, the
  X-check-digit and ISBN-10 vectors, one intentionally-bad checksum kept bad;
  check-valid synthetic block `978-91-7371-…`); eight title-named fixture
  files renamed; new committed synthetic corpus `tests/fixtures/synthetic_seed.md`
  (43 entries, sha + digest + count pins computed at landing) and the corpus
  legs cut into TWO CASES (conftest `pytest_generate_tests`): `synthetic` runs
  everywhere (a clean clone runs the behaviour legs, it skips nothing),
  `personal` is ADDED wherever path F resolves the export — every personal pin
  (sha256 `420259…`, 725/724/1/6/52, digest `79ec15…`, dedupe tie-break,
  leak-matrix floors) stands unpinned-weak; legs that had to NAME rows (Evelyn
  override, Falska toner tie-break, search-e2e attach, no-leak probe) pin the
  mechanism on synthetic rows / DB-read probe titles instead, and the personal
  aliases CSV keeps a NAME-FREE pin (row count 15, every row resolving) where
  the file resolves. Suite: base 555 -> **577 passed, 0 skipped** (VM350).
  **c2 (this commit — CSVs off-repo + the gate):** `git rm
  data-import/author_aliases.csv data-import/import_overrides.csv` after
  byte-identical copies landed 0600 under `/home/claudecode/liselott-data/`;
  ONE resolver per CSV (`app/seed.py::aliases_file()/overrides_file()`, env
  `LISELOTT_ALIASES_FILE`/`LISELOTT_OVERRIDE_FILE` first, default off-repo
  home; no fallback pair) wired through the importer CLI, the /bundle door,
  `app_aliases()` and the tests; absent file = clean no-op, pinned by tests
  BOTH ways (tmp synthetic CSV applies; a fresh import with neither file
  stores every row, no alias rows, fel-år date stands). New committed
  `scripts/exposure_check.py`: reads the personal title/ISBN lists from
  OFF-REPO paths, `git grep -F -w` over the tracked universe, prints ONE
  number (tracked files with ≥1 hit), exit 0 only at 0 — measured **0** here;
  red-proofed by a planted real-title file in a throwaway `git archive` export
  (red, then green after removal — real tree never touched), transcript
  `.audits/20261114-mc12523/planted-red.md` (host-local, MC-linked). The
  whole-word instrument also retires the substring artifact class (one
  four-letter diary title hides inside robots.txt "Disallow" — class named,
  word not). CAVEATS, honestly: **git HISTORY keeps the old blobs** — this is
  a public repo and a history rewrite is a separate OWNER decision, NOT taken
  here; new clones and the current tree measure 0. `LISELOTT_REAL_TITLES`
  lists 734 titles (724 seed-parsed + 10 fixture-extracted extras, disclosed).
  Suite c2: **579 passed, 0 skipped, exit 0** on VM350; clean `git archive`
  clone **557 passed, 1 skipped, exit 0** — the single skip is the diary-in-git
  guard's leg 2, whose subject IS the personal export (loud reason; the 33 old
  corpus skips are gone, their shape-work now runs synthetic in every clone).
  The gate's own first RED run caught this card's committed script carrying
  the four-letter artifact word in its docstring — fixed, amended pre-push,
  transcript kept. Live untouched. Nothing pushed.
- **MC 12526 stale landing comment retired — DONE (this commit):** closes
  the ONE follow-up the MC 12522 row knowingly left open: `app/auth.py` §6.4
  still called the anonymous landing "fixed copy with zero app data" —
  CONTRADICTED since MC 12522 made the configured-state `/` render the
  PUBLIC shelf (rated + wishlist, `books.PUBLIC_SET_SQL` at the data layer)
  through the `PUBLIC_READ_*` rules in this file. COMMENT-ONLY fix: the
  sentence now states today's truth (public shelf via `PUBLIC_READ_*`; the
  setup-state landing stays data-free; everything else behind the password).
  Proof the guard is untouched: `git diff -w -- app/auth.py` — every changed
  line starts with `#`, zero logic lines, zero test files, `tests/conftest.py`
  untouched. Suite: **579 passed, exit 0** (base unchanged, VM350 `.venv`,
  `-p no:cacheprovider`, 110.45 s). Live untouched; nothing pushed.
- **MC 12532 sealed-env absence posture + suite CSV pins — DONE (this
  commit):** knut's sealed rerun died `48 failed, 18 errors` where the host
  run is green (verdict `.audits/20261114-sealedflake/`). Two causes, both
  runner-posture, no product behaviour change: (1) `app/seed.py` read CSV
  ABSENCE with `Path.is_file()`, which under a sealed runner (ProtectHome
  masks /home mode-000) RAISES OSError(EACCES) instead of answering False —
  `load_aliases` and the `read_overrides` twin now treat OSError as the
  absence their docstrings always promised (no-op `{}`); readable files
  behave identically. (2) `tests/conftest.py` pinned only `LISELOTT_DATA_DIR`
  — `LISELOTT_ALIASES_FILE`/`LISELOTT_OVERRIDE_FILE` rode UNPINNED, so on
  this host the REAL personal CSVs silently backed legs labelled synthetic;
  a session autouse fixture now pins BOTH to non-existent paths in pytest's
  tmp space (the synthetic posture), legs that build their own CSV keep
  setting their env per-test, and the personal-CSV pin leg lifts the suite
  pin to fall back to DATA_HOME — the pin doctrine still runs the real CSVs
  wherever they resolve (the 21 `[personal]` corpus legs unchanged, the
  15-row CSV leg still PASSES here). The `test_seed_aliases.py` skip-guard
  took the same unsafe `is_file()` (the sealed RED showed 1 skip where
  GREEN shows 2 — the guard itself raised); it answers skip, never error.
  Two new legs: the mode-000 EACCES-absence pin (real producer, uid-1000
  traversal, no mock — loaders answer `{}` AND /bundle still 200) and the
  synthetic-purity path-shape pin (both envs outside the personal home,
  name-free). Planted red proven: reverting the seed.py hunks makes the
  EACCES leg FAIL `PermissionError [Errno 13]` — both transcripts in
  `.audits/20261114-sealedflake/fix-red.md` (host-local). Suite: **581
  passed, exit 0** (579 base + the two new legs, 0 skipped both ways on
  this host; VM350 `.venv`, `-p no:cacheprovider`, 111.66 s). Live
  untouched; nothing pushed.
- **MC 12533 sealed-shape pre-push smoke — DONE (this commit):**
  `scripts/sealed_smoke.sh [SHA]` runs knut's vm100 verify seal over this
  repo's suite FROM THE BUILD HOST before any push — git-archive of the SHA
  into `vm100:/var/tmp/sealed-smoke/<sha8>`, non-sealed pip fetch unit, then
  `systemd-run --wait --collect --pipe` with the flag pairs copied VERBATIM
  from `sandbox.py` `verify_argv` (source + date named in the script; flags
  literal, nothing parsed off vm100 at run time). The sealed pytest exit is
  the script's exit. Measured at landing, both legs clean single attempts:
  HEAD **558 passed, 2 skipped, exit 0** (107 s on vm100); bug commit
  2dbeed7 **48 failed, 491 passed, 1 skipped, 18 errors**, exit 1 — the
  gate's red case IS the historical bug (1 skip vs GREEN's 2 reproduces the
  raising skip-guard of MC 12532 above). When to run + honest limit (the
  flag list is a MIRROR of vm100's seal; knut stays the authority): README
  §Sealed-shape pre-push smoke.
- **MC 12542 M9a-1 — the price door, the FLOOR/badge engine and the public
  wishlist price line — DONE (this commit):** `POST /pris`
  (`app/pris.py`, DESIGN-prisbevakning-v2 §6e) takes a JSON array of
  `{isbn, retailer, price, currency, checked_at}` and owns everything else —
  body ≤ `MAX_PRIS_BODY` 65 536 B (named 413) and ≤ `MAX_PRIS_ROWS` 500 rows
  (named 400) both judged before a row is parsed, a POST whose envelope carries
  no `Content-Length` is the 411 the other machine doors already answer, `isbn`
  exactly 13 ASCII digits resolving to a WISHLIST row, `bokus`/`SEK`/integer
  1..20000, `checked_at` inside the CLAMPED window [now − 2 d, now + 5 min]
  (§4 rule 5), a same-day re-ask UPSERTs into ONE history point via the §1 day
  index `ux_price_isbn_day` (schema.sql carries that DDL verbatim — it was the
  one thing M8 could not add without this card), a single-step drop past 60 % is
  STORED FLAGGED (`suspect=1`, G1 computed before the upsert against the latest
  observation strictly before that row's DAY and made payload-aware so restating
  a day inside one POST cannot smuggle the drop past it), one 730-day prune per
  accepted POST, and the response is seven counters that echo no book data.
  AUTHZ EXPOSURE, NAMED: `/pris` joins `auth.TOKENLESS_POSTS` — tokenless (no
  CSRF token, foreign Origin 400), NEVER guardless: an anonymous POST meets the
  guard's uniform 302, the route joins no read allow-list, and it was added to
  all three exhaustive sweeps (`test_guard.OWNER_ONLY`,
  `test_public_read.WRITE_ROUTES`, `test_ingest_vocab`'s 411 door loop). Its
  credential is the owner's own site password until M9a-2 hands it to a unit's
  0600 env file. `app/priskort.py` is the ONE price read plus the §4 FLOOR-EVENT
  walk — FRESH (current row = today's UTC date), DEPTH ≥ 8 distinct days inside
  90, FLOOR = min over ACCEPTED rows strictly earlier, STRICTLY-BELOW, and the
  badge identity is the EVENT's fixed floor: opens on a new low, persists under
  it, closes at or above it, re-arms only from the confirmed low — so 100→30→105
  →30 is ONE badge and not two, and a suspect ghost price enters no floor.
  §8's two legs are `tests/test_pris_badge.py` as the lit-string walks
  `".........BBB."` and `"..........BB..B"`. The DISPLAY (§5 + the owner's
  public-scope ruling of 2026-11-15, quoted verbatim in README) rides the ONE
  `bokkort` macro: `/bibliotek`'s wishlist cards and the owner's `/onska` rows
  show `99 kr · Bokus` + `REA` + the worded check date, a price not seen today
  shows its date and "kan ha ändrats" and NEVER a badge, and no observation
  renders NO element at all; the deep-link is derived by the server from the
  stored isbn (no stored URL column, no query param), and read-year cards are
  never handed price data — measured byte-identical to the pre-M9a page
  (`/bibliotek` and `/` anonymous and logged in, 2 621 / 2 911 / 3 518 B).
  Suite **647 passed, exit 0** (VM350 `.venv`, `-p no:cacheprovider`, 138 s):
  41 door legs, 13 badge legs, 12 display legs, 66 new in all. PLANTED RED, one
  per gate this card added — the date clamp, the price bounds, the wishlist
  resolve, the byte budget, the row budget, the Content-Length rule, the
  TOKENLESS membership itself (red as the CSRF 400), the G1 flag, the
  floor-skips-suspect rule, the badge CLOSE (`lit = True`: day 13 of leg 2
  stayed lit, `..........BBB.B` where the contract says `..........BB..B`), the
  template's badge/stale/no-observation gates, both read-scope filters and the
  `/onska` duplicate branch — every one red on its own leg first; transcripts on
  the card. Two of those reds are the reason to plant: the first ghost-price leg
  stayed GREEN under the mutation (the ghost's own event kept the simpler series
  lit) and was rewritten with a closing 200 in it; and the full-suite run caught
  a fourth `/onska` render that had no price map at all.
  A THIRD red came from OUTSIDE the suite and is the one worth carrying: the
  card's own `scripts/exposure_check.py` run printed 0 and looked green, because
  the gate greps the TRACKED universe (`git grep`) and the new test files were
  still untracked — after the commit it went red on ONE literal, a plausible
  978-91 isbn in `tests/test_pris_door.py`'s unknown-isbn leg that was in fact a
  REAL wishlist ISBN off `liselott-data/real-isbns.txt` (read by instrument only,
  never echoed). Cured here: that isbn is now an instrument-chosen 979-prefixed
  synthetic (a prefix this diary never carries), the leg re-proved red-capable
  against a build that lands any isbn, and the rule is in the leg's docstring —
  "synthetic-looking" is not synthetic, the list is the oracle, and the exposure
  gate must be run STAGED, never on an untracked tree.
  HONEST LIMITS: no fetcher ships with this card, so `price` is empty on a fresh
  site and production cards render exactly the price-less page until M9a-2
  installs the daily pass (README §Known limits); a holder of the credential can
  still backdate by ≤ 2 days — §6e's window is the mitigation, the residual is
  named, not fixed here; §6e's response envelope names no key for an isbn that
  matches several rows, so the door resolves MIN(id) of the wishlist rows and
  counts it accepted (the ambiguity has no home in the pinned shape, inventing a
  counter would be inventing contract); the display legs are anchored to today's
  UTC date and a run straddling midnight needs a re-run (stated in the file); and
  the design-pinned subtitle shipped verbatim under a named open question —
  the owner ruled the wording the next day (MC 12546 below: the pinned
  string carried a typo; the fix and its marker are there).
  Nothing pushed; the live DB and `liselott-data` untouched.
- **MC 12546 M9a-1b — the dedicated price-door token + the badge wording —
  DONE (this commit):** two owner rulings of 2026-11-15. (a) The `/pris`
  door's credential is no longer the owner's site session: `POST /pris`
  reaches its route WITHOUT a session (the guard's door allow is
  method-exact, `auth._is_pris_door` — every other method keeps the uniform
  302 and no other route joins any allow-list), and THE DOOR does its own
  credential check FIRST, before the envelope rules and before any body
  parse: header `X-Pris-Token` vs env `PRIS_DOOR_TOKEN` (read per request,
  the app's env idiom) under `hmac.compare_digest` over UTF-8 bytes —
  constant-time, byte-exact; env unset or empty ⇒ 503 fail-closed for EVERY
  POST, the owner's session included (unset never means open — the shipped
  default until M9a-2 wires the runner env); wrong or absent ⇒ 401, ONE
  uniform copy, no absent-vs-wrong oracle. A valid owner session still
  posts WITHOUT the token (her own tools ride the session she already
  holds). Her password is copied nowhere and rotating the door key is set
  new env + restart. Foreign Origin still 400s AT THE GUARD with a valid
  token; CSRF-tokenless posture, budgets, windows, UPSERT, suspect flag and
  counters unchanged (docs §6e re-ruled for the credential leg only, marker
  inline). The three exhaustive sweeps keep sweeping `/pris` under the NEW
  posture: `test_guard` (GET 302 in OWNER_ONLY + the disarmed POST answered
  503 in the configured sweep), `test_public_read.WRITE_ROUTES` (`/pris`
  now 503 disarmed), `test_ingest_vocab` (the 411 door loop, reached through
  an armed door + owner session). (b) The REA badge subtitle is "Lägsta
  pris på 90 dagar" (the v2.4 design pin carried a typo; owner string quoted
  in README) — `_bokkort.html`, the two display legs and both docs lines
  updated, the docs PINNED notes kept with dated owner-ruling markers,
  repo grep for the retired string = 0. Suite **653 passed** exit 0 (VM350
  `.venv`, `-p no:cacheprovider`, 149 s): 47 door legs — the 40 kept from
  M9a-1 all MIGRATED to the runner posture (token stamped, no session)
  beside 7 new credential legs (the retired anonymous-POST-302 leg became
  the GET-uniform-302 leg; 651 was the DoD floor). PLANTED RED, one per new gate (`.tmp/m9a1b-planted-red.md`):
  the 503 fail-closed, the 401 refusal, the byte-exact compare
  (`startswith` mutant), the session carve, the POST-only guard allow and
  the disarmed-owner leg. `scripts/exposure_check.py` run STAGED: 0, exit 0
  (tracked universe; the instrument-checked 979-prefix rule held — no new
  13-digit fixture value entered the tree). Nothing pushed; live DB and
  `liselott-data` untouched.

- **MC 12547 M9a-2a — the daily pris-vakt RUNNER (Bokus-only, the tick's
  mechanics) — DONE (this commit):** `scripts/pris_vakt.py` (stdlib +
  playwright only) drives the tick exactly as the MC 12540 sweep MEASURED it:
  scope from the app's OWN public `/bibliotek` "Att läsa" section (§2, ALARM
  + non-zero on `section_missing`/`empty_section`/`isbn_shape`/`fetch_failed`
  — a failed scope read is never a silent green), per-id ISBN GETs at the
  0.5 s own-origin courtesy (302/404 = the benign `gone`, no dt = the legit
  `no_isbn`), ≤ 250 asks with the excess FIFO-CARRIED by wish age (§3 v2.4),
  then per book one reused browser: goto ≤ 15 000 ms, the SELECTOR WAIT
  `text=Lägg i varukorg` ≤ 15 s (never a sleep), the serialized hydrated DOM
  through the PURE parser, ≥ 5 s + jitter before EVERY Bokus visit, and the
  door POST flushes every `PRIS_FLUSH_EVERY = 25` rows AND once at tick end
  (§6e's 500 cap never approached; door 503/401/unreachable = ONE try then
  loud, no retry loop). `PRIS_DOOR_TOKEN` + `LISELOTT_URL` are the ONLY env
  names (values never here — MC 12546: her password is copied nowhere), the
  pin boots `~/.cache/ms-playwright/chromium-1243/chrome-linux64/chrome` by
  explicit `executable_path` and a launched version not starting `153.` is
  ALARM + non-zero with ZERO asks, and the elapsed-budget stop exits
  non-zero at 6 600 s — 10 min BEFORE §6a's TimeoutStartSec=7200, whose
  printed math (250 × (5 s + 15 s) ≈ 5 100 s) rides in the header.
  `scripts/pris_parse.py` is the pure five-class parser (bytes in, class +
  price out, no I/O): PRICE = identity-OK + cart leaf + EXACTLY one token
  1..20000 in the FIRST token-bearing ancestor (measured `div.mt-5.flex.
  flex-col.gap-5`; NBSP normalized BEFORE tokenizing; script/style text
  never visible), TWO+ tokens = AMBIGUOUS (the named campaign expected-miss,
  never a posted price), no leaf + identity OK = FORMAT (e-bok/ljudbok — no
  fallback-to-another-number path), identity fails = NOT-CARRIED (the title
  tail `| Bokus` + `/bok/` URL are the ONLY gates — measured: not-found
  answers HTTP 200, a status branch is dead code), and NO-PRICE is the one
  unexpected-parse class. THE READING THIS CARD FIXED (from the sweep's 0/6):
  the N=3 consecutive stop AND the 7-day chronic escalator key on NO-PRICE
  ONLY — the measured shelf answers NOT-CARRIED/FORMAT for 5 of its 6 books
  PERMANENTLY, and any wider key cools the watch down every single day.
  `scripts/pris_state.py` owns the four StateDirectory files: `watch_state`
  (N=3 auto-stop reason self-clears when its cooldown passes; §6c's
  owner-stop stands until she resumes), `cooldown_until` = now + 24 h
  (a resting tick asks NOTHING, exits 0, `vilar=` in the summary), the
  FIFO `carry_over`, and `parse_fails.json` (3 distinct NO-PRICE days in 7
  ⇒ ESCALATE naming the isbn); `tree_rss_kib` is the runner's own-tree peak
  line — §6a's first-tick CGROUP row stays OWED by the real tick (M9a-2b).
  `tests/test_pris_vakt.py` adds 43 legs over synthetic fragments and faked
  seams (zero network — the first REAL Bokus visit is M9a-2b's): the five
  classes each named + NBSP + bounds (0 / 20001 reject, 20 000 accept with
  the thousands space) + title-tail-only gate catching a planted 200-page,
  and flush-at-25, budget stop (banks + carries), N=3 writes+honors+
  self-clears the cooldown, scope-empty ALARMs with ZERO boots, FIFO carry
  past 250 (carried 10 asked FIRST next tick), version-ALARM (fake 148 ⇒
  zero asks), pacing ≥ 5 s on the injected clock. PLANTED RED: 28/28 gates
  went red on their own named leg, one mutant at a time with sha-verified
  restore (`.tmp/m9a2a-planted-red.md`; one belt-not-a-gate annotated GREEN
  honestly). Suite **696 passed** exit 0 (VM350 `.venv`,
  `-p no:cacheprovider`, 146 s): 653 kept + 43 new. The real network leg
  is NOT this card — conftest.py untouched, no live DB, `liselott-data`
  untouched. `scripts/exposure_check.py` run STAGED: 0, exit 0 (tracked
  universe; every fixture isbn is 979-prefix synthetic). Nothing pushed;
  the sweep DOMs under `.audits/` never entered the repo or a fixture.


- **MC 12549 M9a-2a-fix — the healthy zero-price run is a SUMMARY fact, not
  an ALARM (owner ruling 2026-11-15, option 1 verbatim: "alarm only for
  real failures").** The shelf legitimately holds ~0 readable Bokus prices
  and a nightly alarm trains everyone to ignore real alarms, so
  `scripts/pris_vakt.py` drops the zero-store red clause and the
  `ALARM noll prisrad` line: a healthy complete tick exits 0 (journald
  INFO) and the summary carries the fact visibly — `stored 0 av N kollade`
  replaces the `stored=N` token. EVERY true-failure ALARM stays VERBATIM:
  scope errors (section_missing/empty/fetch_failed/isbn_shape), pin and
  version mismatch, door 503 + the rejected_* counters (a flush that
  delivered real rows without acceptance stays red — §6e counts every
  non-accepted row), the N=3 stop and the chronic escalator; an uncaught
  crash is still a traceback + non-zero exit. Tests: the zero-store leg
  re-written as `test_healthy_zero_price_run_is_summary_not_alarm`
  (summary shows `stored 0 av 2 kollade`, no ALARM line, exit 0), the
  chronic-blind-proof leg now asserts the whole tick green, the two
  `stored=` token pins re-aimed at the Swedish clause — every other alarm
  leg untouched. PLANTED REDS 3/3 (.tmp/m9a2a-fix-planted-red.md, one
  mutant at a time, sha-verified restore): muting the stored clause from
  the summary ⇒ healthy-zero RED; empty_section slipping the scope check ⇒
  its alarm leg RED; the rejected_* accumulation muted ⇒ door-rejected
  RED. Suite **696 passed** exit 0. `scripts/exposure_check.py` run
  STAGED: 0, exit 0; secret_scan --range clean. Nothing pushed; docs/ §3
  zero-price line + rule-4 pointer carry the dated ruling marker
  (host-local, untracked); conftest untouched, no real data, no network.
- **MC 12551 M10 — the public shelf's filter row + search (owner 2026-11-15,
  verbatim: "The public page needs filter by score, year, search by author,
  title and year").** `GET /bibliotek` gains `?betyg=1..5&ar=YYYY&q=<text>` for
  the ANONYMOUS reader — ONE calm GET-form row above the shelf
  (`app/templates/_publik-filtrering.html`: two selects + a search box + a
  submit, plain HTML, no JavaScript, no new design tokens, `contrast_check`
  PASS) — and `app/filtrering.py` owns the rules: the params combine with AND,
  an INVALID value is the ABSENT value (the calm public shelf, never a 500),
  and every narrowing is a SUBTRACTION from the rows the ONE public filter
  already returned (`books.load_books(public_only=True)` under
  `books.PUBLIC_SET_SQL`, MC 12501) — the module runs NO query of its own, not
  even for the year list the form offers, so a filtered page can never be
  wider than the public set. `ar` is the shelf's own year (the `read_year` the
  section heading shows — `books.shelf_year`, F-A2's guarded int, extracted from
  `group_for_shelf` so grouping and filter read the SAME year); `q` is TITLE OR
  AUTHOR with §7's `text.fold` on both sides (åäö- and case-safe), a substring
  test over rows in hand and NOT a SQL LIKE, so `%`, `_`, `*`, `?`, a quote and
  the word ESCAPE are literal characters by construction; the wishlist is
  narrowed by `q` ONLY (it carries no rating and no read year — the ruling made
  it public as it is, so no `betyg`/`ar` speaks for it and none can leak it).
  The OWNER is never filtered: `_publik_filtrering()` returns None for a
  session, her params are inert, so MC 12501's "her view changed NOTHING" and
  MC 12522's landing==shelf byte equality both still hold.
  BYTE IDENTITY, measured on `6d4d576` BEFORE the first edit and pinned (the
  MC 12522 idiom): anonymous `/` unchanged (raw 2911 B, normalized 2874 B /
  sha 56780752…), owner `/` and `/bibliotek` unchanged (raw 4313 B, normalized
  4276 B / sha fedfe610…), and anonymous `/bibliotek` is the pinned base page
  (normalized 2584 B / sha fb5269d1…) plus EXACTLY one 822-byte form row —
  deleting that `<form>` reproduces the base bytes byte for byte. The
  stylesheet's `?v=<APP_VERSION>` cache key IS the commit (T4.4), so the pins
  normalize that one token and pin everything else literally; the pins are
  whitespace-exact by construction (`bibliotek.html` gained one include line,
  its prose folded into the pre-existing comment, and the partial's TRUE render
  ends at `</form>` so the strip-leg is clean).
  Tests: 18 new legs in `tests/test_public_filter.py` — the three byte pins
  (landing, shelf-plus-form-row, owner-inert), the params one at a time, the
  AND-combination, the calm "Inga träffar" state without the owner's empty-diary
  chrome, the wishlist rule, the year-`<option>` list read off the public rows
  only, no-private-name-under-any-param (typed/folded/cased, non-vacuity
  pinned), the betyg×year×q FUZZ asserting every rendered card is a public id
  (≥20 cards painted, so the loop cannot pass vacuously), the wildcard/quote
  literals over BOTH metacharacter dialects + the escaped q-echo, the
  invalid-param calm legs, HEAD/write sweeps with params on, and the owner's
  `/sok` untouched. PLANTED REDS 7/7 (.tmp/mc12551-planted-red.md, one mutant
  at a time, sha-verified restore, green pair after each): matcher turned
  fnmatch wildcard ⇒ wildcards leg RED (the first attempt at that leg named only
  SQL-LIKE metacharacters, which fnmatch treats as literals — it stayed GREEN,
  so the leg was strengthened before it counted); `public_only` dropped on the
  q path ⇒ leak legs RED; `public_only` dropped on the ar path ⇒ year legs RED;
  wishlist-q dropped ⇒ wishlist/empty-state legs RED; year list from a
  table-wide query ⇒ year-option leg RED; the landing's shelf include removed ⇒
  landing pin + MC 12522 legs RED; betyg clamp widened to `\d+` ⇒ invalid-param
  leg RED. Suite **714 passed** exit 0 (696 before + 18 new).
  `scripts/exposure_check.py` run STAGED: 0 findings, exit 0;
  `secret_scan.sh --range origin/main..main` clean. Nothing pushed.
  conftest untouched, `liselott-data` untouched (synthetic fixtures only, the
  979-isbn rule), no network, routes.py back to 400 lines.
- **MC 12570 pris-vakt transport — curl-subprocess, urllib RETIRED (measured
  live, first manual tick 2026-11-16 06:19: scope GET "bibliotek 403" —
  Cloudflare refuses python-urllib, curl's default UA passes the edge; the
  fleet's known CF fact).** The two plain legs (scope GET §2 + door POST §6e)
  now ride the new `scripts/pris_vakt.py::_curl`: argv list, never
  `shell=True`, curl's DEFAULT UA, `--max-time` 15 (GET) / 30 (POST) with a
  hard subprocess watchdog at ceiling + 5 s, POST body `--data-binary @-` on
  stdin, status off `--write-out`, body to a temp file. Return shape and
  exception mapping byte-for-byte unchanged (non-2xx rides an empty body /
  `{}` like the old HTTPError, transport failure is status 0), so the alarm
  path PROVED by that 06:19 tick (`scope_error=fetch_failed ... (bibliotek
  403)`, exit=1) stands — a new leg pins the exact line. urllib is deleted
  whole (no caller would remain — the unit's transport surface is the
  `run_tick` get/post seams, untouched); the browser leg is unaffected. The
  docstring line that named the urllib era now names the measured CF fact +
  date; a header comment carries the >400-line reason (the card's diff scope
  pinned the transport beside its two mapping legs). New legs
  `test_default_transports_ride_curl_argv` (argv shape: curl first, url
  last, no shell, max-time 15/30, watchdog, body on stdin) and
  `test_curl_403_keeps_the_fetch_failed_alarm`; PLANTED REDS 3/3
  (.tmp/mc12570-planted-red.md, sha-verified restore): max-time pinned 30 =>
  argv leg RED, `@-` broken => argv leg RED, status flattened to 200 => 403
  leg RED. Seam-leg rewrites ZERO — all 24 runner legs flow through the
  seams unchanged. Reading stated: the card pins the GET ceiling at 15 s
  (urllib ran 30) — GET tightens per the card's explicit ceiling. Suite
  **715 passed, 1 failed** (716 collected, 714 before + 2 new): the one RED
  is the PRE-EXISTING clock-window leg
  `test_pris_door::test_g1_compares_the_day_before_never_the_same_day` —
  module-level `NU - timedelta(hours=8)` is only "today" when the wall clock
  is ≥ 08:00 UTC, so it goes RED 00:00–08:00 UTC; measured RED at 06:3x UTC
  on the UNTOUCHED base (07fb9c4) and GREEN in the afternoon — out of this
  card's diff scope, reported not silently fixed. `scripts/exposure_check.py`
  run STAGED: 0 findings, exit 0; `secret_scan.sh --range origin/main..main`
  clean. Nothing pushed. conftest untouched, `liselott-data` untouched,
  no real data, no network in any leg.
- **MC 12571 de-time-bomb — the G1 day-pair leg, green at every hour.**
  The clock-window leg MC 12570 reported is FIXED: its earlier half was
  stamped eight hours off the module `NU`, which the door read as YESTERDAY
  every 00:00–08:00 UTC, turning the same-day re-ask into a real G1
  comparison (inserted+flagged where updated+clean is the contract). The
  leg's day pair now comes from ONE clock read at leg start, the earlier
  half anchored by the new `tidigare_samma_dag` helper — same UTC date at
  its earliest second, `replace` cannot cross the date boundary. The same
  bomb class sat in `test_door_upserts_a_same_day_re_ask_into_one_point`
  (`NU − 6 h`, red before 06:00 UTC) — same file, same anchor, fixed in
  this commit. `app/pris.py` UNTOUCHED: the freeze seam `ingest(now=…)`
  already exists, but these legs ride the HTTP door, which never passes
  `now`, and the card's first reading (single clock read) wins — zero
  production change, no new seam, so no default-unchanged leg is owed.
  Measured RED at 06:5x UTC on the untouched tree, GREEN at the SAME wall
  clock after. Door file 47/47 green under TZ=UTC AND TZ=Europe/Stockholm;
  suite **716 passed** exit 0. `scripts/exposure_check.py` run STAGED:
  0 findings, exit 0; `secret_scan.sh --range origin/main..main` clean.
  Nothing pushed. conftest untouched, synthetic 979-isbn data only,
  `scripts/pris_vakt.py` untouched (the live tick's file).
- **MC 12597 M11-N4 — the app side of "AI rekommenderar" (design MC 12590
  PLAN).** DONE (this commit): `ai_rek` table (idempotent CREATE, the price
  idiom, rec_key UNIQUE = isbn13-else-seed.book_key, state new/accept/
  decline CHECK + declined_at); `app/ai_rek.py` = the fifth machine door
  POST /ai-rek (the /pris posture verbatim + AI_REC_DOOR_TOKEN 64-hex
  ENFORCED — a malformed armed env is the DISARMED door 503; one uniform
  401; owner session rides tokenless; GET keeps the uniform 302; auth joins
  TOKENLESS_POSTS + `_is_ai_rek_door` POST-only) + accept/decline owner
  POSTs (guard+CSRF, the /djem pattern) + `onska.skapa_onska` — ONE wish
  writer, two callers, the lagg-till POST contract byte-identical; the
  upsert NEVER touches accept/decline rows (kept_* counters — declines
  never resurface, door-side); the page gains the "AI rekommenderar"
  section (fit DESC, empty-state line). MOVED OUT of routes.py: the rec
  page + /djem (pure move, endpoint names stand) — routes.py 376 lines
  (<=400), and the F-3 slash rule for /rekommendationer MOVED with the
  view because url_for builds the FIRST rule of an endpoint: registered
  beside the old loop it flipped every rendered nav URL to the slash
  spelling and the MC 12551 byte pins went red (measured +1 byte on the
  owner pages); with the rule under the view the owner landing re-dumped
  BYTE-IDENTICAL against a HEAD worktree. PLAN deviations, each named:
  schema columns per the card (isbn13/author_name/fit REAL [0,1] enforced
  door-side + declined_at, not PLAN's isbn/author/rank); fit DESC not rank;
  one test file (tests/test_ai_rek.py, 20 legs) not PLAN's two, and
  test_no_leak.py untouched (the leak legs ride the new file: zero
  "AI rekommenderar" bytes in every anonymous answer, positive owner-page
  leg, both lists, fit DESC); the §d full-replacement sweep NOT built (the
  card's ingest DoD names upsert-only — a DELETE no caller of this card
  issues is a mechanism waiting for a spec); no app.css lines (existing
  classes cover the section); accept COMMITS the state flip BEFORE the
  writer (the writer owns its commit/rollback — flipping inside its txn
  would let the UNIQUE rollback undo the flip); runner scripts (§e) are
  another card, app side only here. PLANTED-RED: the kept_* branch, the
  accept state-guard, the writer's "redan" collision, the 64-hex arming and
  the guard's door term each went RED on its named leg and green after
  restore (map in the test file's docstring). Suite baseline BEFORE the
  work: **716 passed** (`pytest -q`, the repo .venv; system python3
  carries 4 pre-existing raw-socket failures — not this card's tree
  state); after: **736 passed** exit 0 (716 + 20 new, zero regressions),
  incl. the MC 12551 byte pins. `scripts/exposure_check.py` run STAGED:
  0 findings exit 0. Nothing pushed. docs/ left untracked (untouched).

- **MC 12597 fix-wave — the MC 12602 DA-gate verdict FIX, repaired in one
  commit (2026-11-16).** All six shipped-side findings, each with new legs
  (tests/test_ai_rek.py 20→29, tests/test_no_leak.py +1 × 2 corpus cases)
  and a planted-red run per new gate (map in the test file's docstring):
  F-P1-1 (decline-permanence was keyed on the INGEST identity) — the upsert
  now matches the whole BOOK identity via `_bok_rad`: the UNIQUE rec_key,
  the isbn lane, and the §5.3 title+author key through the new
  `onska.wish_key` (split_authors + app_aliases + seed.book_key — the
  normalization seed.py §5.3 names, cited; ONE identity implementation, two
  callers, the door's "same book" IS the wish's); a decided row wins the
  match on any lane and stays untouched, later `new` twins merge.
  F-P2-2 — `skapa_onska` runs THE §7 mechanism `search.normalize_isbn` on
  the accept path's isbn (check-digit failure = NO isbn = NULL, never the
  machine's token into book identity); /lagg-till byte-identical (it never
  passed an isbn to the writer). F-P2-3 — accept runs the writer FIRST, a
  raise is a named 400 with state 'new' and the retry works, the flip (own
  `state='new'` guard) lands only after the writer succeeded. F-P3-6 — the
  disarmed-door copy is generic; the leak leg asserts zero `ai[- ]?rek`
  bytes in the anonymous 503. F-P3-7 — the INSERT rides
  `ON CONFLICT(rec_key) DO NOTHING` + re-ask (the /pris race posture); the
  leg forces the check-then-act interleave with a barrier and pins one row,
  two 200s, zero exceptions. F-P4-1 — schema bakes
  `fit REAL CHECK (fit BETWEEN 0 AND 1)` + `kategori TEXT CHECK IN
  (nyhet,klassiker,blandad)` (the table has never been live → baked fresh,
  no migrate.py entry owed), kategori rides the ingest door-gated by
  KATEGORIER; README gained the AI_REC_DOOR_TOKEN env row, the machine-door
  bullet and the guard-paragraph pair; the `.ai-rek` classes KEPT and given
  three calm palette-var rules (decision stated, VERSION 2026.11-4).
  Interpretation: for a DECIDED matched row "update" reads as count kept_*
  and leave untouched — the card's own DoD line "NEVER overwrites an
  accept/decline row"; only `new` matches refresh. Runner-side findings
  F-P2-4/F-P2-5 are MC 12601's, untouched here. Suite: before **736**,
  after **747 passed** exit 0, zero regressions (incl. the MC 12551 byte
  pins). `scripts/exposure_check.py` run STAGED: exit 0. Nothing pushed.
  docs/ left untouched.

- **M11-N5R generation runner** (MC 12601, 2026-11-17) —
  `scripts/ai_rek_pass.py` + the shared `scripts/curl_transport.py`:
  MC 12570's `_curl` moved VERBATIM (AST-slice byte-diff vs HEAD: identical)
  into the ONE transport both door runners now ride; `pris_vakt` rebinds to
  import it (382 lines — the >400 header reason retired with it; its test
  patch-surface moved with the function, all pris legs green). The runner:
  `--corpus` loads the 13-column N1 corpus.tsv (header/isbn/year/category
  shape pinned; duplicate-isbn ACROSS books refused at load — the N3 merge
  lane can never run on its input; C0/C1 control chars kill the corpus at
  load — carry N5), `--library` GETs the PUBLIC shelf through the shared
  transport and grades it with the NEW `pris_parse.read_graded` (221 graded
  cards measured off the served page = the owner-scope count exactly), joins
  via the app's ONE identity (`onska.wish_key` = the §5.3 seed.book_key
  chain; the shelf's cards carry no isbn, the wish_key lane is what bites),
  asks Lane E ONE cover_pass-shaped call (one model id, temp 0, reasoning
  low both layers; max_tokens 12000 after the measured 6000 reasoning-death:
  empty content, gate refused, zero POST), strict-parses (prose / fence /
  dict / truncated = refused, exit 3, ZERO door calls), and gates IN CODE:
  returned isbn outside the loaded corpus => row REJECTED (carry N3 cited),
  fit bool/non-finite/outside [0,1] => REJECTED, never clamped (`_obs`
  parity), best-row-wins dedupe by isbn ∪ wish_key BEFORE POST (carry N1 —
  fired on a real corpus twin in the demo), control-char belt on the
  payload (N5), kategori (nyhet|klassiker|blandad, mapped from the corpus'
  classic/new_release/mix) on EVERY row, <20 accepted => refuse loud (a
  thin generation is a failed generation), ZERO graded rows => refuse
  BEFORE the lane (MC 12602 scope row 2). Delivery POST {base}/ai-rek on
  the shared transport, `X-Ai-Rek-Token` from AI_REC_DOOR_TOKEN asserted
  against the DOOR's own `TOKEN_SHAPE` (64-hex; the value never echoed —
  pinned by its leg); `--dry-run` prints and POSTS NOTHING (socket-guarded
  leg). DOCUMENTED, NOT BUILT: MC 12602 scope row 1's full-replacement
  sweep — the door has NO delete verb (`ingest` is upsert-only, no route
  retires a state='new' row), so rows absent from this generation survive
  on the page; DELETE-by-absence needs a door route that does not exist,
  and this card forbids app code (gap named to the orchestrator). Carries:
  N2 decline-flip is app-side P3, unreachable from the single-writer
  runner; known limit MEASURED live — the corpus' subtitle-tailed titles do
  not unify with the shelf's plain titles through wish_key (the alias table
  is the app's ONLY spelling mechanism; NO second normalizer added). LIVE
  dry-run demo 2026-11-16 (printed in the card result): real corpus.tsv vs
  REAL public shelf + REAL Lane E — 26 rows, 1 owned book dropped by
  wish_key, 25 candidates ranked to 24 (one twin deduped), fits descending
  in [0,1], all three kategorier riding, INGET POSTAT (dry-run guard +
  token env absent, belt on top of braces). Tests:
  `tests/test_ai_rek_pass.py` 16 offline legs (join-drop / hallucination /
  hostile-JSON×5 / fit-domain / dry-run-socket-guard / taste-empty /
  twin-dedupe / control-chars×2 / isbn-dup / floor / door-argv-shape /
  token-echo) + ONE live-optional skipped by default;
  `tests/test_pris_parse.py` +2 `read_graded` legs. Planted-red: 9 mutants
  (one gate condition forced off at a time) each went RED on its named leg,
  green on sha-verified restore. Suite: before **747**, after **765 passed
  + 1 skipped** exit 0, zero regressions (pris legs included).
  `scripts/exposure_check.py`: **0 findings exit 0** — it CAUGHT a real-
  book collision in the first synthetic isbn lane; the lane now rides the
  invalid ISBN group 9999 (the gate's red-proof, in passing). Nothing
  pushed. docs/ left untouched.

- **MC 12601 c3 FIX-WAVE (DA-verdict-c3) — EVIDENCE CORRECTION + mix gate +
  belt (2026-11-17).** CORRECTION (DA F-P2-1, re-verified by this seat's
  own run before writing it): the M11-N5R line above claims the live demo's
  25->24 was `one twin deduped by identity` / `fired on a real corpus twin`
  — **CONTRADICTED, retired by this line**: the pinned corpus.tsv carries
  ZERO identity twins (26 distinct wish_keys AND 26 distinct isbns; dedupe
  over all 26 rows drops 0 — DA probe6 reproduced here), so the `REK
  DUBLETT bort` the demo printed was the MODEL ECHOING one candidate row
  twice inside its own answer, caught by the OUTPUT dedupe — the N1 guard
  works (fixture legs green), the ATTRIBUTION was false; the c3 re-run of
  the live demo echoed the same row again (same REK DUBLETT line), fitting
  the correction exactly. SUPERSEDED with it: the `alias table is the app's
  ONLY spelling mechanism` repair sentence (DA F-P2-2c) — seed.book_key
  alias-resolves AUTHOR names only, titel is never looked up (probe3), so
  it can never repair a title misspelling, and the table is NOT empty (15
  off-repo entries); the working repair is data-side (MC 12617 shelf-exact
  corpus rebase). The old line is kept as versioned truth, never rewritten.
  ADDED by this wave (same commit): (2) the MIX GATE — output without >=1
  nyhet AND >=1 klassiker REFUSES the generation, exit 6, ZERO POSTs (owner
  scope, the owner's own words: `newly released books as well as classics`);
  legs nyhet-only-refuses / klassiker-only-refuses / mixed-rides; live demo
  re-run: real output 10 nyhet + 9 klassiker + 5 blandad rides, exit 0,
  INGET POSTAT. (3) belt F-C3-1 (tester's L11): `by_isbn` is now the
  OFFERED set — an isbn naming a corpus row the join DROPPED as owned is
  refused post-parse even when the model names it back (leg
  test_owned_book_named_back_is_refused; planted-red: gate forced off =>
  2/2 mix legs + the belt leg go RED, sha-verified restores). (4) hygiene:
  ai_rek_pass.py carries the proper header size reason (468 > 400, one-
  gate-chain rationale) — stated call: REASON, not split (splitting would
  scatter the one-path guarantee; tests file 443 lines <= 600). The
  token/`--config` argv finding is NOT this wave's (moved to MC 12616,
  both callers). Suite: before 765+1skip, after **769 passed + 1 skipped**
  exit 0, zero regressions. exposure_check 0 findings exit 0. Nothing
  pushed. docs/ left untouched.
- **MC 12616 M11-N8a — the /ai-rek door full-swap + the token out of
  argv (2026-11-17)** — `POST /ai-rek` gains the OPTIONAL full-swap
  envelope `{"generation": [ …rows… ]}` (PLAN §d completion): the POSTed
  list IS the complete new generation and `_sweepa` deletes the
  state='new' rows whose identity is ABSENT from it — identity is THE
  SAME union the fix-wave matcher `_bok_rad` matches on, extracted
  verbatim as `_samma_bock` (ONE mechanism, two callers — no second
  "same book" rule was written). accept/decline rows are NEVER deleted:
  two belts, the sweep SELECT scopes to `state='new'` AND the DELETE
  re-guards it (each single removal stayed GREEN — the red mutant had to
  take BOTH out, `test_full_swap_never_deletes_accept_or_decline_incl_identity_variants`
  then goes red). An EMPTY generation is REFUSED fail-loud (400
  `EMPTY_GENERATION`, rows kept) and the belt stands inside ingest too:
  zero VALID identities sweep nothing (500 shape-garbage rows retire
  nothing, `rejected_shape` answers loudly). The answer gains `deleted_n`
  ONLY in full mode; mode-off is byte-identical (all 29 existing door
  legs green UNTOUCHED). Runner: `--full` (DEFAULT off) sends the
  envelope; the door posture is unchanged behind the envelope (disarmed
  503 / uniform 401 / uniform 302 legs ride both payload shapes).
  TOKEN OUT OF ARGV (DA c3 P2, the reproduced /proc/<curl>/cmdline
  leak): `curl_transport._curl_config` writes the secret headers to a
  per-call `mkstemp` 0600 file, curl reads them via `--config @<path>`,
  the file is unlinked in the finally and the content is never echoed;
  the AI-rec door post rides it — ZERO token bytes (not even the header
  NAME) reach the child's argv, leg-proved against the LIVE
  /proc/<curl-pid>/cmdline of the execed child (the leg first
  reproduced the leak verbatim RED on the old shape, then gated it
  GREEN). pris_vakt keeps its header-as-argv path byte-identical —
  `_curl`'s signature is unchanged (stated reading: the card pins that
  caller's behaviour; the shared mechanism is the transport MODULE, one
  transport with two call shapes, its legs green). BONUS (DA c4 P3):
  lane ask budget default 300 → 600 s + `--lane-timeout` flag. RETIRED
  CLAIM rewritten the same commit: the runner's "the door supports NO
  delete verb" KNOWN-LIMITS paragraph (grep-to-zero). Docs: README door
  section carries envelope + deleted_n + `--full` + `--lane-timeout` +
  transport lines. Suite: before 769+1skip, after **782 passed +
  1 skipped** exit 0 (+13 net legs: 8 `tests/test_ai_rek_sweep.py`,
  3 `tests/test_door_transport.py` — split out at the 600-line test
  ceiling, fixtures imported — 3 `tests/test_ai_rek_pass.py`);
  planted-red map in the commit body. exposure_check 0 findings.
  Nothing pushed. docs/ left untouched.
- **MC 12616 c5 FIX WAVE (DA-verdict-c5, 2026-11-17, commit on top of
  `b7b5a86` — not amended, the verdicts pin that hash)** — CORRECTION,
  versioned truth (the row above stands, unrewritten): its
  "STATED READING: … the card pins that caller's [pris_vakt] behaviour"
  is VOID — DA c5 F-P2-1 read the board and the LEDGER: the card's 01:23
  append says "owns token-argv fix (DA c3 P2)" and LEDGER:1079 moved the
  finding to MC 12616 "both callers"; no ruling ever pinned pris, and
  fleet law is a shared fix reaches EVERY caller. FIXED in this commit:
  `pris_vakt.door_post` now rides `_curl_config` too — byte-identical ON
  THE WIRE (same header name, same value), ZERO token bytes on the
  nightly tick's /proc/<curl>/cmdline; its weld leg was UPDATED RED-FIRST
  (`test_default_transports_ride_curl_argv`, the old `X-Pris-Token: <cred>`
  in-argv assert replaced by the config-file assertions) and the PRIS
  door got its own live-curl-cmdline leg
  (`test_pris_door_post_token_absent_from_the_live_curl_cmdline`, RED
  first with the token VERBATIM on the old shape). Minimal by design:
  N4b (MC 12606) retires pris_vakt wholesale per owner ruling — this
  closes the interval. F-P3-1: `_curl_config` now validates EVERY pair
  BEFORE any file exists — header name `[A-Za-z0-9:-]+`, value free of
  `"`, BACKSLASH (real curl expands `\`-escapes in quoted config values —
  DA measured a genuine wire-newline injection from a literal `\n`) and
  any non-printable; legs parametrized ×6 values + ×5 names with the
  mkstemp-boomer (a created file fails the leg). F-P4-2 (P4): the
  unlink is best-effort TWICE, a transient first failure neither raises
  nor strands the 0600 file (leg `test_config_unlink_is_best_effort_twice`);
  README names the config-file mechanism for BOTH doors (receipt hygiene,
  no paths with secrets). Retired reading grep-to-zero in LIVE prose
  (module docstrings rewritten; LEDGER/commit text keeps the history per
  the append-only convention). Mutants red→green sha-verified: pris back
  to argv-header → pris weld + pris /proc RED; guard backslash dropped →
  the two backslash legs RED; second unlink removed → residue leg RED
  (propagates); ai-rec door reverted → its /proc leg RED. Suite: before
  782+1skip, after **795 passed + 1 skipped** exit 0 (+13 net c5 legs:
  1 pris weld UPDATE + 12 new). exposure_check 0 findings. Nothing
  pushed. docs/ left untouched.
- **MC 12616 FIX-WAVE 2 (DA-verdict-c6 F-P1-1 P1, 2026-11-17, commit on
  top of `13a50b2` — not amended, the verdicts pin that hash)** —
  CORRECTION, versioned truth (the c5 rows above stand, unrewritten):
  their "byte-identical ON THE WIRE" — and the module docstring, both
  runner docstrings and the two test docstrings that repeated it — was
  asserted on FABRICATED curl results and was FALSE (DA c6 F-P1-1,
  measured): curl 7.81 silently IGNORES `--config @<path>` (the `@` form
  is include-syntax for INSIDE config files only), WARNs once and posts
  WITHOUT the header — 297 → 217 wire bytes on pris, ZERO header
  occurrences live on both doors; the /ai-rek door had been broken since
  b7b5a86, pris since 13a50b2. Doors failed CLOSED (uniform 401, exit
  5/1 loud, no leak, no data loss) — P1, not P0. THE FIX: the ONE site
  `build_args("@" + path)` → PLAIN `build_args(path)`; DA's own A/B
  proved the plain-form capture byte-identical (port-normalized) to the
  header-as-argv parent — the claim is TRUE of the fix and now held by
  the class the suite LACKED: REAL-WIRE delivery legs (local listener,
  raw capture, no fabricated curl): 
  `test_pris_door_delivers_the_token_header_on_the_wire`,
  `test_ai_rek_door_delivers_the_token_header_on_the_wire`,
  `test_config_delivery_is_wire_identical_to_the_argv_header_form`.
  RED-FIRST against the broken tree (raw capture printed tokenless),
  GREEN on the plain form; re-planted `@` after the fix turns both wire
  legs RED again. All five false claims REWRITTEN truthfully in live
  prose (curl_transport module+function docstrings, pris_vakt.door_post,
  ai_rek_pass delivery paragraph, both test-file docstrings + the weld
  comments — in-process legs now say SHAPE, wire legs carry ARRIVAL).
  F-P4-6: value guard gains `isascii()` BEFORE mkstemp (printable
  non-ASCII passed isprintable, created the file and wrote header #1's
  secret bytes before UnicodeEncodeError); parametrized legs `café` +
  the emoji refuse with mkstemp boomed (ZERO bytes). F-P4-7 honesty:
  the docstring now NAMED the crash class the double unlink cannot
  cover (SIGKILL between mkstemp and finally strands the 0600 file —
  HOUSEKEEPING: 5 pre-fix 0600 token tmpfiles sit in /tmp, stat-only
  observed by the DA and by me; the ORCHESTRATOR clears them separately,
  NOT this commit; signal-safe cleanup is a future runner card).
  F-P4-8a LANDED (carried twice): README names that `deleted_n` counts
  SWEEP deletions only, duppar-merge rows not counted. The THREE wire
  legs run the REAL production curl binary against a local listener —
  host evidence, not a fixture (the two guard params prove the zero-byte
  refuse with a boomed mkstemp). Mutants: `@` re-inserted → ALL THREE wire
  legs RED (sha-verified restore); suite: before 795+1skip, after
  **800 passed + 1 skipped** exit 0 (+5: 3 wire legs + 2 guard params).
  EXPOSURE CATCH PRE-COMMIT: the gate went RED on the test file — the
  DA probe3 template's dummy ISBN (prefix 978 + ten zeros — described by
  shape, never quoted, the value itself is a real line in the private
  real-ISBN list and stays out of tracked text) was carried into the two
  copied wire fixtures; swapped to `9781234567890` (gate-verified NOT on
  the list — no list content ever echoed), the legs re-green, exposure
  back to 0 findings. Then THIS row's own first draft quoted the value
  and the gate caught the LEDGER too — the gate caught exposures INSIDE
  MC 12616's own wave twice, pre-commit; that is the instrument working.
  Nothing pushed. docs/ left untouched.
- **MC 12606 (M11-N4b) — the price/sale feature RETIRED (2026-11-17, one
  commit on top of 52b87c4; base HEAD verified before touching anything).**
  OWNER RULINGS, verbatim: "Books on sale can be removed. No interest in
  buying books." + the selected option (the price line and the REA badge
  disappear; the wishlist rows ALL STAY; the nightly pris-vakt runner/timer is
  retired) + the older "rea, om inte nu så sen". UI: the price line, the REA
  badge, the "Lägsta pris på 90 dagar" copy and the "pris kollat" date are OUT
  of `app/templates/_bokkort.html` (the ONE card macro) and its four CSS rules
  out of `app/static/css/app.css`; `{%-` made the deletion byte-neutral, so
  every card that never had a price renders the SAME bytes. Route+door OUT:
  `app/pris.py`, its read model `app/priskort.py`, the guard's POST-method word
  for it and `PRIS_DOOR_TOKEN` out of `app/auth.py`, its mount out of
  `app/__init__.py`. READINGS STATED, not hidden: `/pris` is not special any
  more — the guard answers before routing, so it is EXACTLY today's unknown
  extension-less path (anonymous 302 to `/logga-in`, owner 404), pinned by
  `tests/test_pris_retired.py` against a control path, and a still-exported
  `PRIS_DOOR_TOKEN` is INERT. Runner OUT: `scripts/pris_vakt.py` +
  `scripts/pris_state.py` (state had exactly ONE importer — the runner — so the
  runner going orphaned it; no LEDGER or README row ever pinned either as
  installed: MC 12616 c5 already reads "N4b (MC 12606) retires pris_vakt
  wholesale", README's own Known limits said the door "stays dark until M9a-2
  wires" the runner, and MC 12549's first REAL Bokus visit never ran).
  `scripts/pris_parse.py` and `scripts/curl_transport.py` STAY: the /ai-rek
  runner imports `pris_parse.read_graded` (`scripts/ai_rek_pass.py:224`) and
  delivers through `_curl_config`; `dead_code.py --lib app --live server.py
  --live scripts/ai_rek_pass.py …` reads 26/27 reached, 11 findings BEFORE→AFTER
  minus exactly the one `app/pris.py init_pris` finding this commit removed, and
  names NEITHER kept module as orphaned (name-based reach caveat: the same run
  on a HEAD snapshot is the comparison, /tmp/mc12606-head). Its dead half went
  with the feature: the Bokus buy-box classifier + §2 scope/isbn readers are
  deleted, the graded-shelf reader stays. DB: NO destructive migration — the
  `price` table, its columns and its indexes stay, with a RETIRED block in
  `app/schema.sql` quoting both rulings. Tests: 119 legs removed, 98 named test
  functions (every name in the commit body), 10 new legs in
  `tests/test_pris_retired.py`; suite 800+1skip → **691 passed + 1 skipped**,
  exit 0. THE GATES PROVED RED: 5 mutants (price line back; the guard's door
  word + a 503/401 /pris door back; DROP TABLE after the indexes; the runner
  file re-created; the price map wired back into the shelf read) reddened
  ALL TEN new legs — 10/10 coverage, byte-copy sha-verified restores
  (`.tmp/mc12606-planted-red*.py`). The ai_rek/ai-rek legs are UNTOUCHED green
  and `tests/test_public_filter.py`'s byte pins are UNTOUCHED green (its inert
  `PRIS_DOOR_TOKEN` delenv went, nothing measured did). Docs swept in the same
  commit: README's env row, public-set bullet, machine-route bullet, Known
  limits bullet and the "BOTH door runners" transport claim are REWRITTEN as
  retired-with-ruling (versioned truth, no silent deletion), `VERSION` bumped
  2026.11-4 → 2026.11-5 (app.css bytes changed, deploy rule). NOT DONE HERE,
  named as follow-ups: the vm106 systemd unit/timer + 0600 token-file teardown
  (orchestrator), the two host-side `docs/DESIGN-prisbevakning*.md` SUPERSEDED
  banners (untracked — never in git, bannered in place, NOT added), the
  `pris_parse` rename/naming hygiene row, and MC 12616's /tmp 0600 tmpfile
  clearing. Exposure gate 0 findings pre-commit. NOTHING pushed.

- **MC 12617 (M11-N8b) — corpus rebase + the FIRST LIVE generation wave
  (2026-11-17, this commit on top of `157fb93`)** —
  RUNNER HARDENING, three gates + one suite class, all legs seen RED on
  mutants (battery + sha-verified restores logged at
  `.audits/202611161817-aae834ce-n1/out/.tmp/n8b/mut/`):
  (a) the PROMPT SPLIT — `build_prompt` returns a (SYSTEM, USER) pair
  (instructions + the answer contract in system, her graded cards + the
  review quotes as data in user), `lane_ask` rides both messages to Lane
  E; the OUTPUT CONTRACT is byte-pinned (sha256 `79ac40b5…`, the
  leg asserts the pinned sha of its own literal first) — DA c3 F-P3-4;
  (b) the DRY-REHEARSAL BELT (`scripts/ai_rek_belt.py`: a completed
  `--dry-run` writes a 0600 stamp keyed by base+library carrying
  corpus-sha256+accepted+ts; `--full` refuses — ZERO POST — without a
  fresh stamp for THIS corpus+library inside the window, checked BOTH
  before the lane ask and again before the POST; DA c5 F-P4-1) and the
  NEAR-MISS GATE (the same belt module: a candidate that folded-title
  LOOKS like a graded shelf card but cannot join via `wish_key` refuses
  the WHOLE generation before the lane ask — ownership is unresolvable
  because `seed.book_key` aliases AUTHORS only (DA probe3); fail-closed,
  counts in the ALARM, refused titles never ride stdout; DA c3 F-P2-2c);
  (c) the PERMANENT E2E SUITE CLASS (`tests/test_ai_rek_e2e.py`): the
  runner module over a REAL socket (`make_server` port 0, `rp.door_post`
  AND a whole `run_pass` with only the library/lane seams faked) against
  the REAL door — receipt read, DB rows read back, wrong-token lands
  NOTHING (the DA c7 probe adopted as law). Mutants: gate-off,
  pair-collapse, contract-word-drift, both rehearsal belts off
  simultaneously, stamp-always-held, config-header-never-written — all
  RED. Suite **702 passed + 1 skipped** (the 691+1 base + 11 new legs);
  the new legs split to `tests/test_ai_rek_gates.py` under the 600-line
  test ceiling. Exposure gate 0 findings pre-commit.
  CORPUS REBASE (fleet-side, `out/lane/n8b_rebase.py` importing the
  belt classifier + `read_corpus` — ONE mechanism, two callers): shelf
  fetched over curl from BOTH public faces, graded SETS equal (221=221),
  26→**24 rows** (sha `a5e1f4a2…` → `a060baef…`), kept lines
  byte-identical to the base, 24/24 fresh Libris isbn+title+author
  confirmations; DROPPED fail-closed: the EXACT-JOIN owned row and the
  NON-JOIN near-miss row (CORPUS.md REBASE section names them; no title
  alias, no second normalizer — the corrected rule). DA c3 probe re-run:
  0 near-miss of 24.
  FIRST LIVE WAVE (sequence: dry-run → rehearsal stamp → `--full`):
  production door answered **200** `{"accepted":23,"deleted_n":0,
  "inserted":23,"updated":0,"kept_accept":0,"kept_decline":0,
  "rejected_shape":0}` — zero deletions (first wave, table was empty),
  the live twin-dedupe belt dropped one duplicated lane-answer row
  (23≥floor 20, mix nyhet+klassiker held); NO generated covers, isbns
  only; owner page untouched. PLAN §e carries the SYNC addendum:
  pris_vakt RETIRED (MC 12606), `ai_rek_pass` is THE standing runner,
  every other pris citation is dated precedent.
  NOT DONE HERE, named: the `ai-rek-liselott.{service,timer}` owner-gated
  schedule (the wave was manual by scope), the corpus-growth row count
  toward 24→30+ (rebase costs a row per ownership ambiguity). NOTHING
  pushed. `docs/` left untouched.

- **MC 12643 (M11-N9a) — the read-title door + the OFFER-SIDE read
  exclusion (closes DA c9 F-P1-1)**. Owner ruling verbatim (chat 2026-11-17,
  the single letter "A" accepting the option presented): "A" — the generator
  gets the COMPLETE read-title list through the existing machine door;
  public scope UNCHANGED (graded + wishlist only); read books never
  re-recommended; the 3 read books of the live wave drop on the RE-RUN —
  the live re-run is the ORCHESTRATOR's job after deploy; this row is the
  mechanism, fixture-legs only, no live host and no door-over-the-network
  was touched here. APP: `GET /ai-rek/library-keys` IN `app/ai_rek.py` (the
  door's ONE module — extend, never a sibling mechanism): `_door_refused`
  FIRST, the POST's posture family verbatim (un-armed env ⇒ the generic 503
  with zero ai-rek bytes; empty-or-wrong header ⇒ the ONE uniform 401 copy;
  the owner's session rides WITHOUT the token); the guard term
  `auth._is_ai_rek_keys` lets the GET reach the door ONLY with the
  `X-Ai-Rek-Token` header RIDING — presence opens the way, correctness is
  answered in the door — so the no-header face is the guard's uniform 302,
  status AND Location identical to today's anonymous GET /ai-rek; HEAD and
  the other methods keep the unknown-path answer. NO public allow-list
  joins (public scope UNCHANGED). 200 ⇒ `läs_nycklar`: {titel, forfattare,
  status} for EVERY bok row, all statuses — the unrated `read` class that
  F-P1-1 measured IS in the list; authors ", "-joined = the delimiter
  `seed.split_authors` splits on, so the list re-keys through THE SAME
  `onska.wish_key` chain `_samma_bock` matches on (alias table authors-only
  — one identity law, never a second normalizer); zero secret bytes, zero
  writes. RUNNER: `scripts/ai_rek_belt.read_library_keys` fetches through
  the SAME door + token (the GET variant of `_curl_config` — zero token
  bytes on argv); `run_pass` reads it FIRST (before the shelf read, before
  the lane ask; the 64-hex token-shape assert moved up WITH it, so a
  malformed env never touches a door and a --dry-run now rehearses over the
  SAME join), builds the exclusion keyset by `wish_key`, and drops every
  candidate matching a read-list key BEFORE the Lane E ask (counter
  `dropped_read`); fail-closed: an unreadable keys list ⇒ exit 5, zero
  network, an UNfiltered generation is NEVER posted. TESTS:
  `tests/test_ai_rek_keys.py` 14 legs — anon-302, disarmed-503,
  401-uniform, payload-shape+count, exclusion×2 (read AND wishlist,
  wish_key-normalized spellings), fail-closed, reader-shape×6 + reader-
  accepts — ALL red-first on mutants: auth disjunct removed ⇒
  `assert 302 == 503`/`assert 302 == 401`; header condition removed ⇒
  `assert 401 == 302` (the door answers the street); route's door check
  removed ⇒ `assert 200 == 401`; payload filtered to status='read' ⇒ the
  wishlist rows missing from the list; exclusion removed ⇒ `dropped_read`
  never reaches 1; exclusion moved AFTER the ask ⇒
  `assert '9999100000000' not in 'Du är rekom…'` (the offered prompt — the
  F-P4 near-miss face, author-blank-adjacent same-module, does NOT stay
  green); keys refusal swallowed ⇒ `assert 0 == 5` (a POST landed);
  reader shape-check removed ⇒ 3 garbage answers accepted — every mutant
  restored sha-verified. Existing seams updated for the new injectable
  (kör + the direct gates/transport/dedupe calls); public pins green;
  grep: the new route appears in NO public-scope test's lists (0 hits).
  README + curl_transport caller rows updated with the change. Suite
  **716 passed + 1 skipped** (the 702+1 base + 14 new legs), exposure gate
  run pre-commit. File hygiene: `ai_rek_pass.py` 599 < 600 (history prose
  compacted — the LEDGER and CORPUS.md carry the full detail), `ai_rek.py`
  529, `auth.py` 498 (their >400 REASON headers stand, splits scheduled),
  belt 174. NOTHING pushed.

- **MC 12643 FIX WAVE (DA-verdict-c10, 2026-11-17, commit on top of
  `668a81d` — not amended, the verdict pins that hash)** — the owner's
  fix-wave brief item by item. **F-P1-1 (P1, the live pair):** the DA's
  EXACT pair — her READ card's accent-free "Viva <n-class>" spelling vs
  the corpus row carrying the tilde (Åsa Hellberg, rating NULL; the full
  strings live in the verdict file, never here: the exposure gate counts
  this file) — slipped BOTH guards because `book_key._norm` keeps the
  tilde: the wish_keys differ and the belt never saw read-unrated cards.
  The fix is one widened mechanism, no second normalizer: (a) the belt's
  shelf side is now GRADED ∪ EVERY door row (`run_pass` feeds both, the
  classifier's math untouched) — a DA face D fixture (the "…: en roman"
  subtitle-tail pair against a read card) now REFUSES the generation,
  exit 2, zero POST: the fail-closed posture awaiting the data lane, not
  papered over; (b) the exclusion gains the FOLD LANE
  (`ai_rek_belt.fallhyll/falltraffar` — the belt's own `seed._fold`,
  NFD strip-marks + casefold, alias-canonical authors, multi-author
  rows per author): fold equality DROPS the candidate OFFER-SIDE with a
  loud per-row counter `dropped_fold`, and the owner's safety direction
  is the law: over-dropping costs a recommendation, it NEVER recommends
  a read book — fold equality therefore never joins the near-miss
  REFUSAL class, whose strict-key semantics are UNCHANGED (the named
  reading of the brief); (c) the corpus row Viva <tilde-spelling> STAYS —
  the fold catches it live, no corpus rebase needed for that row (the
  DA's rebase proposal superseded by the fold ruling).
  **F-DA10-2 (P2):** the keys reader caps its answer — 2 MB body, 5000
  rows (her whole shelf ~700: headroom, never a silent truncation) +
  curl `--max-filesize`; over-cap is the same unreadable-answer exit-5
  family, zero POST (legs: the 75k-row body, the 5001-row body, and the
  over-cap pass through the DEFAULT reader). **F-DA10-4 (P4 doc):** the
  README door section now NAMES the owner-session-rides-tokenless face
  as documented risk (her cookie, her own rows, SameSite=Lax, zero CORS,
  JSON non-executable; the stricter generator-only reading is a one-line
  `_door_refused` change and an OWNER decision). **F-DA10-6 (P4):** the
  reader refuses a non-string/non-null `forfattare` — the int-author
  door row used to crash the pass with a TypeError; it is now an ALARM
  and exit 5 (reader legs + the crash-face leg through the default
  reader). F-DA10-8b: the `ai_rek.py` header count re-synced (531).
  TESTS: `tests/test_ai_rek_keys.py` 14 → 24 legs — live-pair (the DA's
  exact pair assembled from fragments: a real diary title is never
  carried whole in a tracked file, the values byte-exact at runtime; the
  wish_key difference asserted FIRST, then the drop: loud line,
  dropped_fold=1/dropped_read=0, exit 0 = never a refuse, lane never
  sees the isbn), near-vs-read refusal, caps ×3, reader-shape ×3 +
  crash face, fold-unit law. All red-first on named mutants, each
  restored sha-verified: fold drop removed → live-pair red
  (`assert 2 == 0` — without the drop the pair REFUSES, the exact
  drop-vs-refuse proof); `falltraffar` title-only → fold-unit author
  assert red; caps removed → 3 caps legs red; `forfattare` check
  removed → 4 legs red; belt fed graded-only again → near-vs-read red
  (`assert 0 == 2`). Suite **726 passed + 1 skipped** (the 716+1 base +
  10 new legs) with every public pin green. `ai_rek_pass.py` at 600
  (the docstring's provenance prose compacted, LEDGER carries it; the
  header count re-synced), belt 236. README door section updated (caps,
  fold lane, documented risk). NOTHING pushed; exposure gate run
  pre-commit.

- **MC 12646 (M11-N10) — the typo lane: the DB-title spelling class RE-DERIVED
  against Libris identity, NINE fixes applied live (2026-11-17).** Owner rulings
  (chat 2026-11-17, verbatim): "fix typos." + "Editions irrelevant". The working
  list died in the 2026-11-17 tmp cleanup, so the class was re-derived
  mechanically: a sha-verified ro-copy of the live DB (QGA base64 pull, mode=ro
  the whole way), xsearch Libris by isbn13 for EVERY bok row with one (683 rows,
  one request per isbn, 0.35 s politeness, zero fetch errors), DB titel vs
  Libris title aligned tail-aware — the prior count of FOUR was the equal-length
  lane only; rows 91/271/702 carry the SAME accent/letter deltas behind series
  tails the old matcher dropped, and a different count IS the finding. Handoff
  OUT/TYPO-WAVE15.md consumed: 231 FIXED via Libris title+author search (the row
  has no isbn13), 431 FIXED café→kafé (her subtitle stays — a subtitle tail is
  not a typo), 701 LEFT UNTOUCHED — Libris itself carries "Rosengädda" on the
  row's own isbn13 carrier AND on the print record's mainTitle (the Hamberg
  series toponym; the "Rosengård" reading was vision-glyph variance).
  FIXED ids 74, 91, 231, 237, 247, 271, 427, 431, 702 (N=9: eight isbn-lane +
  handoff 231); per-row before/after + the Libris record id proving each live in
  OUT/TYPO-FIX.md (personal titles, OUT-only). APPLY: backup
  liselott.db.bak-typos-20261117T192705Z FIRST (integrity ok, 724 books), then
  ONE transaction as appsvc on the app's own venv — per-id title + isbn13-freeze
  asserts, book_key REKEYED by the app's OWN seed law (stored key == the
  recomputed old-title key asserted before any write, new-key UNIQUE-collision
  assert), abort-all on any mismatch (dry-run passed untouched first). Fresh ro
  read-back: 9/9 fixed strings, ZERO old-string survivors, isbn13 diff {} vs
  the backup, integrity ok, count 724. Public before/after landing fetch: fixed
  forms present on the rendered cards (247/271/427/702), old word-forms absent
  (standalone "café" gone; "Strandcaféet" id 615 untouched — a substring in
  another title, never the suspect), the 701 cards unchanged (LEFT). Ambiguous
  rows EXCLUDED per the LAW, named by id: 189 (Libris itself carries "lovit"),
  382 (a Danish word-form, lev>2), 408 (conjunction), 481+534 (hyphen/spacing
  variance), 61+661 (leading-word variance), 70/76/210/240/281 (series-numbering
  renderings = editions, "Editions irrelevant"); rows 163, 272, 520, 559, 597,
  641, 670, 703 carry isbn13s NO Libris record carries (identity gap, not a
  spelling delta). NO app/schema changes; suite 726 passed + 1 skipped AT this
  commit (unchanged from base). NOTHING pushed.

- **MC 12647 (M11-N11) — the REFRESH TRIGGER: the AI list re-runs each 20
  graded books (2026-11-17).** Owner ruling (chat 2026-11-17, verbatim):
  "Ai list refreshes each 20 books graded". Build, ONE mechanism extended
  (no new daemon family): runner mode `--check-refresh`
  (`scripts/ai_rek_refresh.py` — the state + the decision; the wave runner
  arrives as a seam, no import cycle): delta = (graded cards on the PUBLIC
  shelf now) − (graded_count in the LAST ACCEPTED-wave record); delta >= 20
  => dry-run REHEARSAL + FULL WAVE in the SAME invocation (the MC 12617
  rehearsal belt unchanged — the wave it authorizes is the one it would
  refuse un-rehearsed); delta < 20 (negative included) AND no record at all
  => exit 0 LOUD not-due (never a surprise wave); record drift (unreadable
  / shape-invalid / foreign base-library) => ALARM exit 2 with ZERO seam
  calls, proven BEFORE the shelf read. The accepted-wave record
  {base, library, graded_count, accepted, ts} is written ONLY by a
  door-ACCEPTED full wave and REBASES the baseline; state is fleet-side,
  NEVER the repo: $AI_REK_STATE_DIR, default /home/claudecode/.liselott-rek
  (0700 dir, 0600 files, counts + ts only; README machine-routes row
  documents the path; the wrapper points the rehearsal stamps there too).
  The rehearsal stamp additionally CARRIES graded_count — the shelf size
  the rehearsal actually saw (optional field, pre-12647 stamps stay valid;
  belt window+sha+library law untouched). Tick wrapper
  `scripts/ai_rek_refresh_tick.sh`: flock one-at-a-time, the door
  credential read from /home/claudecode/.secrets/ai-rec-door.env via the
  env file and NEVER echoed, tick.log rotated at 1 MB; the systemd unit +
  timer FILES land agent-town-side infra/services/ai-rek/ with the
  systemd-analyze verify output beside them — INSTALLING the timer stays
  the orchestrator's. THE SCHEDULED SPLIT RAN (DA c11 F-DA11-3 closed):
  ai_rek_pass.py 600 -> 455 lines with the REASON clause moved INTO the
  gate's first-5-line window (the F-DA11-3 two-line stopgap, applied); the
  Lane E ask + its answer gates moved VERBATIM to scripts/ai_rek_lane.py
  (210 lines; shape belts ISBN_FULL/_har_kontrolltecken defined once —
  load gate and answer gate can never drift); the runner RE-EXPORTS every
  name — `scripts.ai_rek_pass.<name>` stays the ONE import surface, every
  existing leg UNTOUCHED and green. Tests RED-first
  (`tests/test_ai_rek_refresh.py`, 24 legs): owner's number pinned == 20;
  delta 19/0/−5 not-due zero wave; delta 20 and 25 => dry-run-then-full
  ORDER proved; refused rehearsal => wave never runs, exit rides; wave exit
  rides; 7 drift faces exit !=0 with zero seam calls; record written ONLY
  by accepted full waves (0600 file, 0700 dir), NEVER by dry-run/upsert/
  refused door; stamp carries graded_count; end-to-end delta-20 => ONE
  full POST + record rebased 1→21; main `--check-refresh` leg with sockets
  patched to raise; wrapper bash -n weld. Planted-red mutants, sha-
  verified restore: M1 threshold `<=` kills 4 delta-20 legs; M2 removing
  the full-guard on the record write kills the upsert face; M3 disarming
  the drift check kills all 7 drift faces. Fleet hygiene gate measured
  (dod_hygiene.check_project_hygiene, base 302a5c0): UNMET [], NOTES [] —
  VERIFY_EXIT=0. Suite 750 passed + 1 skipped AT this commit (baseline
  726+1, +24 new; tests/conftest.py gains the session pin of
  AI_REK_STATE_DIR into pytest tmp — a suite run can never write the fleet
  state dir). Exposure gate: the single held file (LEDGER.md) PRE-EXISTS
  at base 302a5c0 (byte-identical there); every file this commit adds or
  edits greps CLEAN against the real-titles/real-isbns lists (zero new
  hits). NOTHING pushed.

- **MC 12647 (M11-N11) c12 FIX WAVE — DA verdict FIX, all ten items, one
  commit on 706e028 (no amend) (2026-11-17).** (1) F-DA12-1 P1: the tick
  wrapper now EXITS with the runner's code (`rc=$?` captured immediately
  after the runner, log echo kept, `exit ${rc:-0}`) — the c1 wrapper ended
  in `echo`, so drift/door/refusal/crash all rode out as systemd
  `Succeeded`, contradicting its own header. Legs: a stub runner at 2/5/6
  makes the WRAPPER exit identical, the ok face 0, the missing-env face 2,
  log lines asserted. (2) F-DA12-2: a missing/unreadable corpus is NAMED
  at load (`read_corpus` OSError -> "korpusfilen saknas..." -> the runner's
  existing `ALARM korpus avvisad: ... — noll POST` exit 2) — the default
  `$AI_REK_STATE_DIR/corpus.tsv` is not staged on a fresh box, and the
  first DUE tick must never be a bare FileNotFoundError (which F-DA12-1
  then painted green). Two legs. (3) F-DA12-3: `--check-refresh` with
  `--dry-run` or `--full` is now `ap.error` exit 2 — the README's
  POSTS-NOTHING --dry-run row is TRUE at the CLI (c1 silently ran the
  refresh incl. the wave). Two legs. (4) F-DA12-4: check_refresh has the
  empty-shelf floor — ZERO parsed graded cards is ALARM exit 2 reusing the
  runner's "smakprofil tom" wording (a CF interstitial / template break
  read as a benign "delta -221 not-due"; never a fake not-due). Leg pins
  exit 2 + no INTE-DUE line. (5) F-DA12-5: the 1 MB rotation runs ONLY
  under the flock. (6) F-DA12-6: docs fixed to TRUTH at all three sites
  (state_dir docstring, README row, agent-town infra/services/ai-rek/
  README — landed agent-town-side 94076065..73c1d1f7): rehearsal stamps are NOT
  state-dir files; they live in the belt's own rehearsal dir — system tmp,
  and under systemd the tick's PRIVATE tmp, which is the better property
  (a stale stamp never authorizes a later --full); chose the doc-fix over
  the wrapper export. (7) F-DA12-8: import surface RESTORED by RE-EXPORT —
  LANE_URL/LANE_MODEL/LANE_MAX_TOKENS/smakprov ride on the runner again
  (chose the re-export over amending the claim; leg pins the four names
  AND object identity vs the lane module). Named: math/re/unicodedata
  leaked into the pre-split namespace as stdlib aliases — never contract,
  not resurrected. (8) F-DA12-9 WORDING CORRECTED here (c1's sentence
  stands as history): "every existing leg UNTOUCHED" was true of LEGS but
  tests/conftest.py was ADDED-TO — an additive protective session pin
  (_suite_refresh_state_pin), zero legs edited, zero sealed files touched.
  (9) F-DA12-7 ACCEPT-AND-RECORDED: one-wave-at-a-time is the wrapper's
  flock (the residual window is a manual --check-refresh beside the timer);
  concurrent full-swaps are legal door-side — the later wave wins, never a
  mixed generation — now stated in the ai_rek_refresh module docstring.
  (10) F-DA12-10 ACCEPTED: refresh_record_skriv is non-atomic (O_TRUNC); a
  torn write reads back as DRIFT — fail-closed, loud, cannot silently
  mis-baseline; tmp+rename noted for the convention lane, not this card.
  RED-first again: all 11 new legs ran RED on the c1 code first (the five
  wrapper legs failed for the real assert, not the harness — an `os`
  import slip in the test file was fixed before reading the reds). Suite
  761 passed + 1 skipped AT this commit (750+1 c1, +11);
  dod_hygiene.check_project_hygiene (base 302a5c0): UNMET [] VERIFY_EXIT=0;
  exposure gate: held list UNCHANGED vs base (LEDGER.md pre-exists; every
  file this wave adds/edits greps zero-hit). NOTHING pushed.

- **MC 12649 (M11-N12c) — vision-gate HYPHEN FIX: the MC 12648 wave-15 law
  brought INTO cover_gates — DONE (this commit):** the hyphen class: wave-1
  refused right-book covers whose printed title the transcription split
  across a line hyphen or a line break (5/5 own-isbn samples failed
  identically, correct author printed); wave-15b rescued 6/12 rows with a
  wave-side patch (Hemsidor audit OUT/.tmp/wave15/compare2.py) under the
  ruling "do NOT weaken app/cover_gates … repo fix is a separate card" —
  THIS is that card: cover_confirms now retries the title tokens in the
  transcription with hyphens joined and whitespace stripped WHEN the strict
  reading falls short. The law rides the kb laws EXACTLY: TITLES ONLY
  artifact tolerance — the author-token check stays STRICT in token space
  (a wrong author must still FAIL; compacting the author side hides
  boundary collisions, proven by mutant); the abstain class (title without
  distinctive tokens) is UNCHANGED — row 684 note: compare2 passed it on
  author-only evidence, the repo gate still abstains, that is the ruling;
  the gate's own 60 % ratio is the SAME number in either space. The refusal
  string keeps the STRICT count so every word cover_pass writes into a wave
  report stays byte-identical for cases the tolerance does not rescue.
  Future waves need NO wave-side compare2 patch. Tests (5 new legs,
  tests/test_cover_pass.py — fixtures SYNTHETIC in the DESC_TRUE/BOOK style,
  the real wave strings live ONLY in OUT evidence (MC 12523 exposure law:
  gate re-run, held list UNCHANGED vs base {LEDGER.md})): the two RESCUE
  legs ran RED on the pre-change
  gate first, their refusals byte-identical to wave-1's own class
  ("bara 0/1 titelord tryckta i bilden"); wrong-author-still-
  FAIL and abstain-still-abstains are preservation legs made honest by
  MUTANTS — author-relaxation plant (author checked in compacted space) went
  RED on the wrong-author leg incl. a boundary row where the right surname
  appears only once whitespace is deleted ("STR ANDERSSON"), and on the
  byte-pin; abstain-bypass plant went RED on the abstain leg and the pin;
  both plants reverted byte-clean. BYTE-PIN battery: 12-case verdict table
  (ok + exact refusal string) incl. the wrong-author set, PIN generated
  against cover_confirms AT 859457f BEFORE the change, green pre AND post.
  Real-corpus diff (the 56 stored wave-15 transcriptions, pre-gate vs
  post-gate): 45 identical, 9 rescued (all the line-split artifact class —
  ids 12,14,27,38,68,113,164,175,245), ZERO regressions, 2 refusal-string
  changes both still FAIL and MORE true (494,110: title rescued, the real
  remaining blocker is the missing printed author — 494's desc is cap-culled,
  110's cover prints other names). Row 455's jsonl desc is a reasoning-
  preamble pollution (lane-side record, both gates fail it identically —
  noted for the recorder lane, not this card). Suite 766 passed + 1 skipped
  AT this commit (761+1 base, +5). NOTHING pushed.

- **MC 12649 (M11-N12c) FIX WAVE — DA-verdict-c14 FIX — DONE (this commit):**
  (1) F-DA14-1 (P1) FIXED: the c1 whitespace-stripped retry is replaced by
  seam_space() — LINE-SEAM-ONLY transparency (drop "-" and newline at line
  seams; ordinary spaces and sentence punctuation stay word walls). This is
  the belt DA-verdict-c14 pre-executed (OUT/.tmp/da-c14/fixbelt2.py);
  reproduced here against the REPO gate byte-for-byte: seam_space parity and
  verdict parity over all 56 stored corpus descs VERIFIED. The wave rescue
  survives EXACTLY — 9/9 {12,14,27,38,68,113,164,175,245}, zero regressions,
  and the 12-case byte-pin table stays byte-identical (rerun, green) — while
  all FOUR false-accept faces close: blurb period-glue (Sommarregn), the
  two-word wrong title "Sommar regn" (same series author), the glued sibling
  "Fyr, kvarnen och Skagen" vs "Fyrkvarnen på Skagen", and "natt öppet" prose
  vs "Nattöppet". Five boundary fixtures ride as FAIL legs in
  tests/test_cover_pass.py (the four fire RED-first on the c1 gate — they
  ACCEPTED there — plus the always-refused kärlek-romanen control); the four
  line-hyphen/line-split PASS legs stay green under the tighter belt. New
  replay leg pins the whole corpus fact: over the 56 stored wave-15
  transcriptions the gate's pass-set == OLD_PASS(859457f) ∪ the 9 rescued ids
  exactly, and 231/701 still refuse on title; the leg is skipif-guarded (the
  corpus is personal data OUTSIDE the public repo — runs on the fleet seat,
  skips on a clean clone). Mutation re-proof on the new belt: author-
  relaxation plants (author checked in fully-stripped space; author lane
  removed) both go RED on the wrong-author leg + byte-pin; a seam-side-only
  author check alone no longer bites (belt walls it) — noted.
  (2) F-DA14-2 (P2) RECORDED — NOT FIXED (no ruling changes the abstain
  class): standing gate limit — the author lane is VACUOUS when the DB
  author field is empty (2/56 real rows today: ids 1, 14); executed pair
  VERIFIED still true under the belt: row 12's title + row 175's
  transcription + author "" ACCEPTS (the base gate refused it) — the repo
  gate cannot distinguish a vacuous author from a confirmed one. WAVE LAW
  REMINDER (binding future waves, this is the doc F-DA14-2 rides): a wave
  must NOT apply an author-vacuous row on a tolerance pass alone — those
  rows need the personal screenshot confirm (the MC 12648 §13-15 shape) —
  the gate's PASS is not the apply decision.
  (3) F-DA14-3 (P4): stray repo-root artifact dir `$S/` (unexpanded $S from
  a test-run's state path, holding one ai-rek wave stamp) deleted.
  Named divergence: the fix brief's corpus path OUT/.tmp/scout2/wave15/
  vision.jsonl does NOT exist (scout2/ holds candidate/pull artifacts with no
  desc field) — the stored-56 corpus is OUT/.tmp/wave15/vision.jsonl, named
  so by DA-verdict-c14 too; the replay leg points there.
  Suite 768 passed + 1 skipped AT this commit (766+1 c1, +2 legs — the replay
  leg RUNS here, corpus present; a clean clone reports 745+2 with it and 21 further personal-corpus-case legs dropping — re-measured on git-archive clones by two seats, the earlier 767+2 figure miscounted the corpus surface);
  exposure gate held list UNCHANGED vs base {LEDGER.md}. NOTHING pushed.

- **MC 12493 (M9e) EDIT-PATH FIX — DONE (this commit):** her entry into
  `/redigera/<id>` is ALWAYS painted on the bok page when `inloggad()`. The
  defect: that ONE link lived inside
  `{% if inloggad() and not bok.has_cover %}`, so once W16 covered 723/724
  books the branch stopped painting and Edit / Inställningar / Ta bort were
  unreachable except by typing the address — and the rating she must reach
  every 20 graded books (owner ruling, verbatim: "Ai list refreshes each 20
  books graded") opens from that same page. FIX = a COPY switch in the ONE
  figcaption slot §9 already owned: no widget beside it, no new route, no
  authz change — covered → the quiet "Redigera", coverless → §9's
  "Omslag saknas — fixa" unchanged, `inloggad()` the only gate (MC 12497
  stands: a public page paints no write door). Docs swept in the same commit
  (README owner manual + its "No edit door for a book that HAS a cover"
  known-limit bullet, now CURED; DESIGN.md §9 placeholder row; test_browse's
  renamed leg + docstring) — grep for the retired claim returns zero outside
  .audits/ — this record row's own quotation of the retired wording is the sole exempted
  hit (DA c16 named it). New `tests/test_edit_path.py`, 4 named legs:
  `test_owner_bok_page_with_cover_carries_the_edit_entry` RED at 3dfe2b4 on
  `assert SLOT_COVERED in html` (test_edit_path.py:81 — her covered page
  carried no link at all), green here;
  `test_owner_bok_page_without_cover_keeps_the_action_copy`,
  `test_anonymous_bok_page_is_the_pinned_page` (anon /bok/1 = 919 B d2be624b…,
  /bok/2 = 1011 B 264eb655…, MEASURED at 3dfe2b4 before one line was edited,
  `?v=` normalized) and `test_public_shelf_and_landing_pins_are_untouched`
  (PIN_LANDING/PIN_SHELF/PIN_OWNER IMPORTED; tests/test_public_filter.py
  carries a ZERO diff) green pre AND post. MUTATION PLANTS: link-shown-for-anon
  (gate → `{% if true %}`) goes RED on the anon byte-pin leg —
  (1021, 42cf8…) against the pinned (919, d2be62…); link-dropped-for-covered
  (the old `and not bok.has_cover` restored) goes RED on leg 1; both reverted
  byte-clean (template diff hash equal before/after). PUBLIC PIN PROOF: the
  anon bok bytes AND the sealed shelf/landing/owner pins are green at this
  commit, and `test_public_pages_paint_no_owner_door` holds. Suite 772 passed
  + 1 skipped AT this commit (768+1 base, +4 legs) — run on the PINNED venv;
  the seat's system interpreter carries uvicorn 0.52.4 and fails 4
  server-spawning legs at intake BEFORE this change (named, not fixed here).
  A clean clone of 3dfe2b4 measures 745+2, which CONTRADICTS the row above's
  "a clean clone reports 767+2" — 22 personal-corpus-case legs drop out, not
  1; reported for its owner, not restated. Exposure gate held list UNCHANGED
  vs base {LEDGER.md}. NOTHING pushed.

- **MC 12733 (M12 W1) STATUS DOMAIN — `Läser nu` + `Avbruten`, one wave,
  DONE (this commit):** the diary learns two statuses. `schema.sql` widens
  the book CHECK to `('read','wishlist','reading','aborted')`; live DBs ride
  the EXISTING migrate.py entry mechanism with one added entry
  (`STATUS_CHECK_WIDENING`, representative literal `"'aborted'"` — a future
  widening must bump it), and per DA F-F the schema.sql re-run moved OUT of
  `if migrated:` to run UNCONDITIONALLY (the rebuild commits inside
  `_rebuild`; the re-run is CREATE-idempotent by contract, so it is the
  crash-gap self-heal — its leg drives `migrate.apply` directly, the unit
  whose skip the finding named: `init_db`'s own unconditional executescript
  already healed the whole-entry-point path, this closes the step itself).
  The wish law is ONE test everywhere — `status == 'wishlist'` (F-A) at the
  three `/onska` sites (from ONE read, `onskelistan`), in filtrering.narrow,
  and in `PUBLIC_SET_SQL`, now an ENUMERATION
  (`rating IS NOT NULL OR status = 'wishlist'`); the wide `!= 'read'` is
  retired — with the widened domain it would publish every unread row. The
  F-E ruling ships as ruled: a RATED aborted row is a plain public card
  (no status word in anon bytes), unrated new-status rows are private, and
  they face the params like any data row. FIX ROUND (DA-verdict-w1 c2, F2):
  §1's "a rated READING row is unreachable by construction" was FALSE — the
  machine door takes a RATED wishlist line (bundle.py validates rating 1–5
  and its refuse-list KEEPS 'wishlist') and las-nu flips that very row to
  'reading' with its rating; the class ships as the MC 12501 ruling already
  rules — a plain, wordless public card — now PINNED end-to-end through the
  real doors by `test_the_rated_reading_row_is_a_plain_public_card`. The
  same machine class can leave a RATED wishlist row that the ratified
  wishlist exemption keeps q-only under `?betyg=`/`?ar=`: over-inclusive
  only (the row is public anyway), stated truthfully, behaviour unchanged.
  Four doors, all owner-posture,
  csrf by the standing gate (R6): las-nu (wishlist|aborted→reading), avbryt
  (reading→aborted), /las widened to admit reading (the dated door stays
  ONE; `read → read` never happens), grading unchanged — `read → anything`
  never happens anywhere (§5.11), and the bundle refuse-list still refuses
  to transition (PIN re-measured green at base). mark_read narrowed WHICH
  rows flip (R4) while the read-row year-0 back-fill KEEPS running (F-B
  PIN). `group_for_shelf(books, owner_view=False)` — the DEFAULT is the
  public posture, so a forgetful caller cannot leak a word; the owner shelf
  reads [Läser nu][year][Utan år][Avbruten][Att läsa] (flag passed at the
  ONE view point, routes._hylldata); F1 fix round: the status words are
  held ONCE in `STATUS_WORDS` and group_for_shelf reads its section labels
  THROUGH the map — the duplicate section constants are retired with it,
  and `test_the_status_words_map_is_the_rendered_copy` pins map↔rendered
  copy (bok.html's action-row buttons are §9's fixed action copy, pinned
  beside it); `shelf_month` born with shelf_year's
  guarded idiom (W2's primitive). bok.html carries the status action row
  inside the existing inloggad posture, and NOTHING on read rows. README
  swept to grep-zero on the retired claims (public-set + ai-rek-lines;
  DESIGN.md carries no status claim).
  Suite 798 passed + 1 skipped (base 772+1, +26 legs: 23
  tests/test_status_model.py + 3 test_schema_migrate.py; red-first
  transcripts AND the plant transcripts — leak/year-repair/bundle-refuse/
  guard-csrf/wish-law×2 — under the wave's .tmp dir; the two fix-round legs
  are green at the cycle-1 tree `1b0b4cb` (the MC 12734 W2 wording carry,
  DA-verdict-w1-c2 G1 — at base `55f19ce` the file does not exist) — pins,
  named mutants under .tmp-w1-c2/). P4 note
  (DA-verdict-w1 F6): bok.html's `class="status-val"` carries no CSS rule —
  kept as the owner-side styling hook until a CSS wave. Anon pins zero-diff
  UNCHANGED (PIN_LANDING/PIN_SHELF/PIN_ANON_BOK_1/2 re-measure green; the
  fixture carries no new-status rows, PIN_OWNER's bytes cannot move —
  §7's schema-proven equivalence). seed.py's dedupe_read (`!= 'read'`,
  R7) LEFT as planned — it dedupes READ rows by key, not a wish site.
  Exposure gate held list UNCHANGED vs base {LEDGER.md}. NOTHING pushed.

- **MC 12734 (M12 W2) ÅRET — F3 annual recap + F5 quiet stats, ONE owner
  page, DONE (this commit):** PLAN-M12 REV 2 §2+§3 ride `/aret` (R2: ONE
  page, ONE new nav link "Året" inside the inloggad-gated header;
  `current="aret"`). Pure read model, zero new columns: `app/aret.py`
  computes everything from the ONE loader over the OWNER's rows — the
  recap ("Årets läsning <år>") counts READ rows only (aborted/reading
  never enter a year's numbers, §2's exclusion, baited in the fixture with
  a RATED aborted row so the named recap-math mutant bites), snitt one
  decimal with the comma, toppar rating-5 in fold-title order, ljudbok and
  notes counts; "Genom åren" carries the per-year lines newest first,
  yearless READ rows as "Utan år: N", wishlist/reading/aborted as their
  own non-zero tails — the F-I CLOSING SUMS assert from the RENDERED page
  against SQL (per-year + Utan år == read count; + tails == the table;
  the 724-total equality is the live-DB property, the fixture computes its
  own closure per the W2 row). Per-month lines count through W1's
  `books.shelf_month`, monthless rows as ONE "Utan datum" count. ?ar=
  REUSES `filtrering.parse` (R5: invalid == absent byte-identical; a valid
  empty year is ONE quiet line, never a zero scoreboard). Owner-only BY
  GUARD — /aret rides NO auth.PUBLIC_READ list; the anon 302 posture leg
  mirrors /sok's and is byte-identical to it (green-at-base PIN named per
  §7: PUBLIC_READ inclusion mutant reddens it). Calm contract pinned:
  "förra året"/"mål"/"streak"/"prestige" and chart markup never render
  (NEVER-DO §3-8/9). THE SLASH RULE rides the ai_rek.py precedent,
  registered after the view so url_for keeps building the canonical URL.
  Suite 814 passed + 1 skipped (base 798+1, +16 legs all in
  tests/test_aret.py; red-first at `48abe41` + both plants + the guard-PIN
  mutant under .tmp-w2/; the empty-shelf leg holds the first-login state).
  PIN_OWNER RE-MEASURED IN THIS COMMIT with truthful history at the value
  (one new nav link, plan §6 W2; old (4276, fedfe610…) held 6d4d576→
  48abe41); anon pins PIN_LANDING/PIN_SHELF (+ PIN_ANON_BOK_1/2 in
  tests/test_edit_path.py) UNTOUCHED and re-measure green — the header is
  inloggad-gated, anon bytes cannot move, and the nav-outside-inloggad
  plant goes RED on exactly that law. Carried the DA-verdict-w1-c2 P4
  wording nits that touch this wave's files: G1 "green at base" now names
  the cycle-1 tree `1b0b4cb` in the LEDGER line above AND the fix-round
  leg's docstring (LEDGER:1727's PIN phrase stays — it IS true at base);
  G2/G3/G4 untouched by this wave's files (recorded, not re-litigated).
  README owner manual gained the ONE calm "Året" section — public claims
  UNCHANGED (the page is owner-side; test_public_read's law stands by
  construction). Exposure gate held list UNCHANGED vs base {LEDGER.md}.
  NOTHING pushed.
- **MC 12735 (M12 W3) SLUMPA FRAM EN BOK — the quiet draw, owner-only, on
  the ONE wish law** (PLAN-M12 REV 2 §4 + §6 W3 row + §7 law; R3: the draw
  is NOT annual → not on /aret; it lives in `app/onska.py`, the wishlist's
  own read-face module — ONE module for the wishlist's UI, R6's reasoning
  carried). `GET /slump` + the explicit slash rule (the ai_rek/aret
  precedent, registered AFTER the view so url_for keeps building the
  canonical URL): pool = `status == 'wishlist'` rows through the ONE loader
  `books.load_books`, ID order (the loader's own order law — a draw is
  reproducible only over a deterministic pool; the named-draw leg pins it:
  the fixture's fold-title order differs from id order there); the draw
  calls `random.choice` on the MODULE NAME — the house monkeypatch seam (test_add's
  `pacer`, test_ai_rek's `skapa_onska`: no new mechanism, no new seam
  kind); ZERO state — no dismissal bookkeeping, no history (§4). ONE calm
  `_bokkort` card (the shelf's own macro) + the quiet "Smaka på en annan"
  redraw link + the way back to /onska; an EMPTY pool answers ONE quiet
  line ("Önskelistan är tom."), never a dead card, never a redraw link
  drawing at nothing. `/onska` gained its ONE head link — "N bok/böcker i
  listan · Slumpa fram en bok", the word agreeing through the house
  `number_and_word`, and NO link at count 0 (a 0-count link would promise a
  draw answering "tom" — F-A's failure inverted). THE F-A LAW MEASURED:
  link count == pool size == rendered list length == SQL wishlist count,
  one predicate at all four sites; the fixture CARRIES the reading+aborted
  bait (§7's law — or the wide-pool mutant is invisible), and the fold-
  title-vs-id order divergence pins the sort. Owner-only BY GUARD — /slump
  rides NO auth.PUBLIC_READ list; the anon 302 posture leg mirrors /sok's
  and is byte-identical to it (green-at-base PIN named per §7: the
  PUBLIC_READ inclusion mutant reddens it AND the test_prefix
  ANON_PROTECTED leg — .tmp-w3/mutant-slump-public.txt). Suite 821 passed +
  1 skipped (base 814+1, +7 legs all in the new tests/test_slump.py;
  red-first at `1930ea8` — 6 failed, the 1 passing IS the named PIN — plus
  the pool mutant (`status != 'read'` → containment RED and the empty-copy
  leg RED: the wide pool finds bait rows beside an EMPTY wishlist) and the
  count mutant (the /onska list widened to `!= 'read'` beside the narrow
  pool → the F-A equality RED), both in copy trees, repo untouched).
  `tests/test_prefix.py`: /slump in SWEEP + ANON_PROTECTED (the house
  real-page idiom). PIN_LANDING/PIN_SHELF (+ PIN_ANON_BOK_1/2) UNTOUCHED
  and re-measure green — NO pinned page carries the head link or the draw
  (§6 W3 row); PIN_OWNER UNMOVED: the nav gained NO link — the shape leg
  pins the word "Slumpa" absent from every nav page, and the draw marks
  the EXISTING "Önskelista" nav link current (the bok-page idiom, not a
  new shape). README owner manual: ONE calm line under "Önskelistan" —
  public claims UNCHANGED (the page is owner-side; test_public_read's law
  stands by construction). Exposure gate held list UNCHANGED vs base
  {LEDGER.md}. NOTHING pushed.
- **MC 12745 (M12.1) THE FILTER ROW ENTERS THE LANDING — same partial,
  parametrized action, owner branch byte-frozen** (owner 2026-11-21,
  verbatim: "The public page needs a filter and search function" + the phone
  answer "The page im watching on my phone has no filters" — the SECOND
  owner report of ONE root: MC 12551 (2026-11-15, the same ask) fixed the
  page WE looked at — /bibliotek, an orphan no link points to — not the page
  he opens; the landing IS the public entrance (MC 12522), and this wave
  completes that fix). ONE concern, ZERO new mechanisms: the configured-anon
  branch of `routes.rot()` stops discarding what it already computed
  (`_hylldata(_publik_filtrering())` was narrowing those very rows and
  returning the year list; both are handed over now, with
  `filtreringsmal="rot"`), start.html gains ONE include line — the SAME
  _publik-filtrering.html bibliotek.html includes, no copy — and the partial
  learns ONE word: `url_for(filtreringsmal|default('bibliotek'))`, so the
  landing's form posts to the LANDING (no surprise jump) while /bibliotek
  keeps posting to itself, byte for byte (the default). The setup branch
  hands over nothing: a wrapped site has no rows to filter and gets no dead
  control (the partial's `{%- if %}` closes over whitespace — the setup page
  stays byte-for-byte itself). The owner branch touches NOTHING (her
  zero-byte law, MC 12551 note). RED-FIRST at `bd2a257` with tests only
  (audit .tmp-ld/red-first.txt): 5 failed — the landing pin, the form row,
  the year list, the narrowing parity, the calm invalid-param leg; the legs
  green at base are NAMED PINS (the landing already RAN the narrow on its
  rows — only the form was missing), each naming its mutant. TESTS: the
  landing's behaviour legs (7) live in NEW tests/test_landing_filter.py —
  the file-hygiene split at the ≤600 ceiling moved no rule, only proof —
  and the byte-pin family stays in tests/test_public_filter.py (fixtures
  deduplicated through _seed/_insert_rows helpers, konfigurerad imported by
  the new file). PIN_LANDING RE-MEASURED IN-COMMIT (3686, 52751cf…) with
  truthful history; the replaced value (2874, 5678075…) is NOT retired — it
  lives as PIN_LANDING_ROW_FREE, the strip proof that the page gained
  EXACTLY the one form row (measured byte for byte, not a phrase). PIN_SHELF,
  PIN_OWNER and PIN_ANON_BOK UNMOVED and re-measure green; owner landing ==
  owner shelf still byte-equal (the equality leg). PLANTS (§7 law, .tmp-ld/,
  each restore byte-verified): owner-branch leak → RED on exactly the two
  owner legs; setup-branch leak → RED on exactly the setup leg;
  action-jump (partial constant) → RED on the three landing-action legs;
  params-discard (_hylldata(None)) → RED on the five narrowing legs. README:
  the owner manual gained the ONE calm "Filter." line (filtret finns på
  första sidan nu, samma rad på båda ställena, "Filtrera" stannar på sidan
  du öppnade) and the public-claim bullet + the intro line were de-staled
  the SAME commit — the bullet had claimed "the landing carries no form row",
  a claim this change retires (grep-zero for that phrasing; the LEDGER's
  dated 12551 line stands as the history it is). Suite 828 passed + 1
  skipped (base 821+1, +7 legs, the split moves none; .tmp-ld/green-full.txt).
  NOTHING pushed.

- **MC 13491 (M13 W1) BAKTEXTEN — six columns, the calm render, the ONE
  anon pin re-measured BY OWNER ORDER (PLAN-M13 REV 3 §2; owner ruling
  2026-12-16, verbatim: "when clicking on a book i want what is written on
  the back of its cover to be there. all in swedish copied from the actual
  cover of the book." — the text is the Swedish blurb harvested by isbn;
  ruling 3: where no real Swedish blurb exists the page renders NOTHING,
  AI-written text NEVER; ruling 2: "Everyone — public pages too", quoted at
  the new pin in tests/test_baktext.py).** `app/schema.sql`'s book table
  gains SIX plain additive nullable columns — baktext, baktext_source,
  baktext_isbn, baktext_url, baktext_ts and the fleet-internal
  baktext_checked (the L1 marker CSV, NOT loaded by books.load_books) — no
  CHECK (the lane vocabulary is enforced in the writer), Trap 1 honored (no
  semicolon-after-paren in the block). `migrate.COLUMN_ADDITIONS` is the
  new additive pass and it runs FIRST inside apply(), before the
  CHECK_WIDENINGS loop — THE ORDER LAW (Trap 2): _rebuild copies TODAY's
  full column list, so with the loops swapped a pre-baktext DB that still
  needs a widening dies "no such column: baktext"; plant P8 proved the leg
  can go RED (test_add_columns_run_before_a_check_rebuild). Idempotent by
  PRAGMA table_info, db.init_db stays the ONE schema entry.
  `books.load_books` carries baktext in BOTH postures (ruling 2) while the
  F-1 notes-stripping stands EXACTLY (the public projection NULLs nothing
  but notes); `redigera.spara_redigera` nulls all six columns in the SAME
  UPDATE when the posted isbn13 differs from the stored one — a new isbn
  is a new identity, the lanes may re-attack — and a title-only edit keeps
  the text (F-6 read). `bok.html` renders the calm
  `<section class="baktext">` between the facts and her note, guarded by
  truthiness AND |trim (F-7) with whitespace-control on both tags and the
  comment (the MC 12606 law): a text-free page stays byte-identical — the
  six UNMOVED pins (PIN_ANON_BOK_1/2, PIN_LANDING, PIN_LANDING_ROW_FREE,
  PIN_SHELF, PIN_OWNER) are that proof and re-ran green at this commit.
  `app.css` gained EXACTLY the 74-byte LIT74 literal and nothing else —
  removal-proof: deleting it returns 2ce5a43's 12 270 B sha256
  e7fd5758…d36e06 byte for byte (shipped 12 344 B, test_the_css_gains_only_
  the_two_baktext_rules). PIN_BOK_2_TEXT MEASURED IN THIS COMMIT on the
  with-text anon /bok/2; the BAKTEXT_ROW strip of the ONE section returns
  PIN_ANON_BOK_2 (len AND sha) — the page gained exactly one element and
  the old pin lives on as proof (the PIN_LANDING_ROW_FREE idiom). TESTS:
  tests/test_baktext.py NEW (the eleven §2 legs) plus three §8 legs in
  tests/test_schema_migrate.py; RED-FIRST plants P1, P2, P3, P8, P11 each
  went RED on their named leg and restored byte-verified
  (.audits/202612161330-baktext-m13/.tmp/W1-red-p*.txt; P11's writer-half
  rides with the W2 runner). README untouched here — the retired-claim
  sweep names the two real strings and lands in W8 (§7 N-10). Suite
  842 passed + 1 skipped (base 828+1, +14 legs; .tmp/W1-green-full.txt).
  NOTHING pushed.
- **MC 13529 (M13 W2) BAKTEXTEN runner — the wave that never calls live
  (PLAN-M13 REV 3 §3/§5/§8/§9).** FIVE sources: `scripts/baktext_pass.py`
  (scope = L1 VERBATIM — the missing-field set read fresh, never a row
  count, never an OFFSET; the L1 status map — 404/410 terminal `notfound`,
  429/5xx/timeout/checkpoint-200 `wall1`→`wall3`, a walled host is
  BLOCKLISTED for the wave (the cover_pass blocked-key posture: no retry,
  no proxy, no UA rotation), ≥1.2 s pacing per host (L10), 60-min budget +
  `--limit` leave the rest UNMARKED `unattempted`; `--offline` runs the
  WHOLE pipeline against a scratch copy, `writes=0`, and never builds a
  live client; the `requests` import is LAZY — /usr/bin/python3 is the
  runner runtime, the repo .venv has none and requirements*.txt never
  grows one), `baktext_lanes.py` (L2 exact-keyed URLs from the row's own
  isbn13; L3 identity is the NODE FIELD of the node carrying the
  description — a workExample subtree stands in ONLY when it carries both,
  a page-wide bytes-scan never binds; the libris arm selects the xsearch
  hit whose OWN isbn matches — never the top hit — and refuses `no-hit`/
  `ambiguous` on 0/many; the record must ECHO via identifiedBy@type ISBN;
  L9 fetches ONCE per isbn yet every row re-runs its OWN L4/L5 gates —
  the shared-isbn twin with a contradicting format gets its own terminal
  refusal, P18), `baktext_laws.py` (pure gates: L6 fold-INDEPENDENT
  casefold tokens, ACCEPT ⟺ hard≥2 ∧ en≤hard−2 ∧ hard≥3·en — the N-3
  bound that refuses the mixed-text flip; L8 strips a leading quote+glued
  citation as ONE unit, a quote-OPTIONAL trailing signature, `[Bokinfo]`/
  `[WeDoBooks]` anywhere, mid-text citations refuse `btj-unstrippable`;
  L7 caps 80–5000 AFTER cleanup, empty-after-strip never stores, the byte
  ceiling is the IMPORTED enrich_http.MAX_FETCH; `token_merge` is REPLACE
  — the REV-2 TRIM-append is DEAD law), `baktext_apply.py` (§5: in-guest
  backup + integrity FIRST, ONE transaction, per-row mark-then-guarded-
  store BOTH keyed `id + isbn13 + baktext IS NULL` — never `updated`/
  `book_key` (F-6/R7: a title edit mid-window never aborts a wave), any
  mismatch aborts ALL, read-back asserts run INSIDE the transaction BEFORE
  commit (gate F-2: a poisoned `ok` row — null/whitespace text — rolls the
  whole wave back, mark included, the db byte-unchanged; the fresh mode=ro
  pass after commit audits again and names LandedDrift, never a rollback
  lie),
  `baktext_ship.sh` (payload = baked LANE/PACK/DB_PATH/LAWS_SRC PYTHON
  literals above the apply body — repr, never json.dumps whose `null`
  NameError-ed the guest (gate F-1a); LAWS_SRC = baktext_laws.py's anchored
  §5 section via apply_laws_source, ONE source, payload self-contained in
  the stdlib-only guest (gate F-1b); base64 over the `qm guest exec 106` data lane — W2 only PRINTS it
  `--dry`; 192.168.5.22 appears as text only, NOTHING executed remotely in
  W2). SEVEN fixtures sealed in tests/fixtures: btj-plants.json VERBATIM
  from the audit dir; the raw probe captures are NOT committable (real
  diary titles/isbns through the exposure gate + L13 keeps publisher copy
  out of git history), so their RED-capable decision shapes ride as
  house-shape synthetic stand-ins (libris-xsearch-*, nextory-payload-
  negative, libris_record_baktext_residues) and the captures' L8 numbers
  (873→705 / 1043→990 / 1104→1095) stay W5's LIVE DoD row;
  language-plants.json materializes watch-item W-2 (gate corpus VERBATIM
  incl. the zeroHARD known-limit pair, ruling 3 sanctioned). TESTS:
  tests/test_baktext_harvest.py + tests/test_baktext_ship.py NEW — the 27
  §3-named legs exact, a
  transport spy + a booby-trapped live-client factory prove ZERO live
  calls; pins the N-3 flip itself (P-mixed-text hard=4 en=2 → refuse).
  FIX cycle (gate DA-verdict-w2 FIX): tests/test_baktext_ship.py EXECUTES
  the extracted --dry payload against a scratch sqlite in the GUEST shape
  (plain python3, -I -S: stdlib-only, cwd outside the repo) — lands the
  pack for real (receipt + tokens + backup FIRST), and a poisoned pack
  leaves the db byte-unchanged incl. the mark; a drift leg proves the
  baked LAWS_SRC section IS the repo's grammar; harvest gains the
  poisoned-row, protected-out-dir and checkpoint-case legs. Plants
  P4,P5,P6,P7,P9,P10,P11(writer-half),P12,P13,P14,P15,P16,P17,P18
  each went RED on their named legs and restored byte-verified
  (.audits/202612161330-baktext-m13/.tmp/W2-red-p*.txt; fix-cycle plants:
  W2-red-fixcycle.txt + W2-red-shipexec.txt — both payload plants RED the
  EXEC legs). The six sealed
  pins + PIN_BOK_2_TEXT + app.css are DIFF-ZERO here (no tracked file
  touched but LEDGER.md). Suite 875 passed + 1 skipped (base 842+1, +33
  legs; .tmp/W2-green-full.txt). NOTHING pushed.
- **MC 13534 (M13 W4FIX) BAKTEXTEN ship — the REAL path is a real argv,
  EXECUTED.** The live 2026-12-17 wave died fail-closed: `eval "$CMD"`
  (baktext_ship.sh:69) re-expanded the guest's $?/$rc HOST-SIDE under
  set -u ("rc: unbound variable") — the guest never ran, the DB untouched
  (live-verified: withtext 0, marked 0); --dry printed fine because it
  never evals — third occurrence of the untested-criterion class, so the
  fix makes the exec path testable AS IT IS. GUEST_SH is built by printf
  (single-quoted arg: `rc=$?`/`exit $rc` ride LITERAL, expanded only by
  /bin/sh inside the guest) and rides to ssh as a real argv array, the
  guest word pre-quoted FOR THE REMOTE shell (ssh joins argv; qm must see
  the §5 script as ONE word); a single quote in GUEST_SH exits 3 before
  anything runs; --dry prints the unchanged human §5 form. NEW
  tests/test_baktext_ship_exec.py (5 legs) runs ship.sh REAL against a
  PATH-shim `ssh` (a PATH fixture, NEVER a call to 192.168.5.22): rc 0 +
  ssh called; the captured argv is root@192.168.5.22 qm guest exec 106
  --timeout 600 -- /bin/sh -c <ONE quoted word>; round-trip identity
  dry==real (the same b64 decodes to the SAME sha256, the whole guest
  script byte-identical to what --dry showed the wave applies); the
  rc-plumbing arrives literal; the plant — eval form restored into a
  fixture copy — REDS the 4 exec legs in-suite AND externally
  (.audits/202612161330-baktext-m13/.tmp/W4-red-eval.txt: line 91
  `rc: unbound variable`, ssh never called, VERIFY_EXIT=1). Suite 880
  passed + 1 skipped (base 875+1, +5 legs; .tmp/W4-green-full.txt). The
  six sealed pins + PIN_BOK_2_TEXT + app.css are DIFF-ZERO here (tracked
  diff: scripts/baktext_ship.sh, the new test file, LEDGER.md).
  NOTHING pushed.
- **MC 13535 (M13 W4FIX2) BAKTEXTEN ship — the REAL transport is CHUNKED,
  ONE apply kept.** The re-based real ship died again, this time on the
  WIRE: the 585 KB b64 rode as ONE `/bin/sh -c` word and execve allows
  MAX_ARG_STRLEN = 128 KB per argv word → "Argument list too long"; guest
  verified untouched (withtext 0, zero /tmp/baktext* files — orchestrator-
  measured). W4FIX's argv-array fix was correct but incomplete: a real argv
  still cannot carry a >128 KB word. FIX: the inbound transport stages the
  b64 in `<=96 KB` chunks — per chunk ONE qga call appends to
  `/tmp/baktext_pack.b64` (`>` first, `>>` rest) — and the FINAL call
  VERIFIES the decoded bytes against a sha256 computed HOST-SIDE pre-send
  and carried as its own literal in that word; a mismatch aborts BEFORE
  execute and rm's the half stage (never a partial payload near the venv),
  then decodes and runs the UNCHANGED §5 exec shape + cleanup. Semantics
  UNCHANGED: still ONE apply in ONE transaction; only how bytes cross.
  --dry now prints the whole chunk plan (human §5-per-call form + a machine
  `sha256 <hex>` line). tests/test_baktext_ship_exec.py EXTENDED (5→9 legs,
  the PATH-shim ssh fixture records EVERY call and, with SSH_STAGE_DIR,
  SIMULATES the guest by rewriting the fixed /tmp paths and executing the
  shipped verify/apply/cleanup through sh — the wire code IS the code under
  test): 1 KB payload = 2 calls (stage+exec); every call is the qm command
  with ONE pre-quoted word; dry==real by the reassembled chunks decoding to
  --dry's printed sha256; the final word carries the §5 exec shape, the
  literal `rc=$?`/`exit $rc`, and the expected sha as its own literal; the
  eval plant (MC 13534's class) still REDS it host-side ("rc: unbound
  variable"); NEW E2BIG plant — chunking off, 200 KB payload, one word →
  "Argument list too long", ssh NEVER called (tonight's receipt, reproduced);
  200 KB payload → >=4 calls with EVERY single argv word <=100 KB (the DoD
  assert); the corruption plant — shim flips ONE byte of staged chunk 2 →
  the shipped verify aborts BEFORE exec, rc!=0, receipt says sha-mismatch,
  apply.py never written, half stage rm'd; the clean simulated run verifies,
  execs EXACTLY once, leaves no stage files. The verify-NEUTERED plant (sed
  VERIFY := ":") of the corruption leg goes RED — exec proceeds, leg fails
  (.tmp/W4-red-transport.txt, VERIFY_EXIT=1); the gate proved it can fail.
  test_baktext_ship.py's `_dry_payload` reads the new plan (reassembled
  chunks + sha256 line, ONE final apply asserted). Suite 884 passed + 1
  skipped (base 880+1, +4 legs, none lost; .tmp/W4FIX2-green-full.txt — run
  under .venv, which holds uvicorn; the 4 server legs need it). The six
  sealed pins + PIN_BOK_2_TEXT + app.css are DIFF-ZERO here (tracked diff:
  scripts/baktext_ship.sh, the two test files, LEDGER.md). NOTHING pushed.
