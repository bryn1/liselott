#!/usr/bin/env python3
"""MC 13529 (M13 W2) — the BAKTEXTEN harvest gates, PURE laws.

PLAN-M13 REV 3 §3 L3..L9 + the §5 marker grammar, transcribed as pure
functions so every law has legs (`tests/test_baktext_harvest.py`): no I/O, no
sqlite, no network, no clock here — the runner (`scripts/baktext_pass.py`)
supplies those seams. Identity is a NODE FIELD, never a page scan (F-1/F-2);
the language gate never folds (F-3); cleanup happens before the size caps
(F-4/F-7); every shared isbn is gated PER ROW (N-7).

Reuse law (§9 R9): L4 folds through app.text.fold — the ONE §7 fold — never a
second one; the byte ceiling is the imported enrich_http.MAX_FETCH (L7), never
a re-declared one (that import lives in the runner; this file only names it).
"""
import html as _html
import json
import re
from pathlib import Path

from app.text import fold                      # the ONE §7 fold (L4)

# ── L1/§5 marker grammar: <lane>:<verdict>, at most ONE token per lane ──────
# >>> 5-apply-laws BEGIN — baktext_ship.sh bakes this section VERBATIM ───────
# The §5 payload seam (gate F-1b): the vm106 guest has NO `scripts` package,
# so baktext_apply.py gets this grammar as the baked LAWS_SRC string. Anchor
# contract: the section is SELF-CONTAINED and STDLIB-ONLY (its own imports);
# apply_laws_source() below reads these two lines out of THIS file — ONE
# source for both shapes; the drift leg is
# tests/test_baktext_ship.py::test_the_baked_laws_section_...
import re                                                     # stdlib, self

LANES = ("adlibris", "libris", "bokus-vm120")
TOKEN_RE = re.compile(r"^(adlibris|libris|bokus-vm120):[a-z0-9-]+$")
# The ONLY non-terminals (L1, verbatim): everything else excludes the lane.
NON_TERMINAL = ("wall1", "wall2")


def parse_checked(csv_value):
    """baktext_checked -> token list; a token outside the L1 grammar is a
    loud ValueError (the grammar is `^<lane>:[a-z0-9-]+$`, not a hint)."""
    if csv_value is None or str(csv_value).strip() == "":
        return []
    tokens = [t.strip() for t in str(csv_value).split(",")]
    for tok in tokens:
        if not TOKEN_RE.match(tok):
            raise ValueError(f"token utanför L1-grammatiken: {tok!r}")
    return tokens


def lane_token(checked, lane):
    """The row's own token for THIS lane (last wins defensively; apply keeps
    the set at ≤1 per lane — leg test_a_reapplied_pack_replaces_...)."""
    owned = [t for t in parse_checked(checked) if t.split(":", 1)[0] == lane]
    return owned[-1] if owned else None


def lane_keeps(checked, lane):
    """L1 exclusion: a lane keeps the row iff it has NO token for its own
    lane or only a non-terminal one (wall1/wall2). wall3 and every gate
    refusal are TERMINAL; a foreign lane's tokens never exclude this one."""
    tok = lane_token(checked, lane)
    return tok is None or tok.split(":", 1)[1] in NON_TERMINAL


def token_merge(checked, lane, verdict):
    """§5 REPLACE, never append (N-9): existing tokens MINUS every
    `<lane>:` token PLUS this wave's ONE `<lane>:<verdict>` token. The REV-2
    TRIM-append grew `adlibris,libris` to `adlibris,libris,adlibris` on a
    re-apply with rowcount 1 and no guard fired — that law is DEAD."""
    tok = f"{lane}:{verdict}"
    if not TOKEN_RE.match(tok):
        raise ValueError(f"verdict utanför L1-grammatiken: {verdict!r}")
    rest = [t for t in parse_checked(checked) if not t.startswith(lane + ":")]
    return ",".join(rest + [tok])


def next_wall_token(checked, lane):
    """L1 wall counter lives IN the token: none→wall1, wall1→wall2, any
    further wall→wall3 (TERMINAL after the third wall wave)."""
    tok = lane_token(checked, lane)
    verdict = tok.split(":", 1)[1] if tok else None
    return {None: "wall1", "wall1": "wall2"}.get(verdict, "wall3")
# <<< 5-apply-laws END <<<


# Anchor texts built BY CONCATENATION: the constants' own source lines must
# never contain a literal anchor, or the slice below would cut at itself.
_LAWS_BEGIN = "# >>> 5-apply-laws " "BEGIN"
_LAWS_END = "# <<< 5-apply-laws " "END <<<"


def apply_laws_source():
    """The §5 payload seam (gate F-1b): the anchored section above, read out
    of THIS file — baktext_ship.sh bakes it verbatim as LAWS_SRC, and the
    guest execs it where no `scripts` package exists. ONE source for both
    shapes (repo import, baked string); missing anchors fail LOUD, and the
    self-check below refuses a section that is not self-contained."""
    src = Path(__file__).read_text(encoding="utf-8")
    try:
        head = src.index(_LAWS_BEGIN)
        start = head + src[head:].index("\n") + 1
        stop = src.index(_LAWS_END)
    except ValueError as e:
        raise RuntimeError("5-apply-laws-ankarna saknas — matcha om") from e
    section = src[start:stop]
    exec(compile(section, "5-apply-laws", "exec"), {})       # self-contained?
    return section


# ── L3 identity: the isbn FIELD OF THE NODE THAT CARRIES the description ────
def isbn_norm(value):
    """String equality after stripping hyphens/spaces (L3, verbatim);
    None/empty normalizes to None, never to ''."""
    if value is None:
        return None
    s = re.sub(r"[-\s]", "", str(value))
    return s or None


def iter_ldjson(html_text):
    """Every PARSEABLE application/ld+json block of a page (unparseable
    blocks are skipped — a broken sibling block must not blind the gate)."""
    docs = []
    for block in re.findall(
            r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>",
            str(html_text or ""), re.S | re.I):
        try:
            docs.append(json.loads(block))
        except ValueError:
            continue
    return docs


AUDIO_TOKENS = ("audiobook", "audio", "ljudbok")


def _format_from_node(node):
    """L5's format read from the SAME node L3 bound — schema.org bookFormat
    / @type only (a node that names no format proves nothing, None)."""
    atypes = node.get("@type")
    atypes = atypes if isinstance(atypes, list) else [atypes]
    blob = " ".join(str(a or "").lower() for a in atypes)
    blob += " " + str(node.get("bookFormat") or "").lower()
    if any(tok in blob for tok in AUDIO_TOKENS):
        return "ljudbok"
    if any(tok in blob for tok in ("ebook", "hardcover", "paperback",
                                   "book", "product")):
        return "bok"
    return None


def _node_bound(node, want):
    """A node stands ONLY on its OWN description + OWN isbn (L3)."""
    return (isinstance(node, dict) and node.get("description")
            and isbn_norm(node.get("isbn")) == want)


def bind_desc_node(docs, isbn):
    """The page-arm identity binding (adlibris passes it; a nextory-class
    page NEVER does): the node whose OWN isbn field equals the requested
    isbn and which CARRIES the description; a subtree (workExample) may
    stand in ONLY when it itself carries BOTH. No page-wide substring scan
    exists in this function — that is the hole P12 keeps shut."""
    want = isbn_norm(isbn)
    if not want:
        return None
    for doc in docs:
        items = doc if isinstance(doc, list) else [doc]
        for item in items:
            nodes = item.get("@graph", [item]) if isinstance(item, dict) \
                else []
            for node in nodes:
                if not isinstance(node, dict):
                    continue
                if _node_bound(node, want):
                    return _bound(node, "node")
                examples = node.get("workExample") or []
                examples = examples if isinstance(examples, list) \
                    else [examples]
                for we in examples:
                    if _node_bound(we, want):
                        return _bound(we, "workExample")
    return None


def _bound(node, path):
    return {"text": str(node["description"]),
            "title": str(node.get("name") or node.get("title") or ""),
            "format": _format_from_node(node),
            "isbn_echoed": isbn_norm(node.get("isbn")),
            "path": path}


# ── L3 libris arm: exact-hit selection, positional top-hit is FORBIDDEN ─────
HIT_TYPE = {"bok": "book", "ljudbok": "sound recording"}
TYPE_PROVEN = {v: k for k, v in HIT_TYPE.items()}


def libris_select(doc, isbn, row_format):
    """(hit, None) on exactly ONE hit whose OWN isbn equals the row isbn AND
    language == "swe" AND type matches the row's format; (None, "no-hit"/
    "ambiguous") otherwise — the pile is NEVER resolved positionally."""
    want = isbn_norm(isbn)
    wanted_type = HIT_TYPE.get(row_format)
    hits = [h for h in ((doc or {}).get("xsearch") or {}).get("list") or []
            if isinstance(h, dict)
            and isbn_norm(h.get("isbn")) == want
            and h.get("language") == "swe"
            and h.get("type") == wanted_type]
    if len(hits) == 1:
        return hits[0], None
    return None, ("no-hit" if not hits else "ambiguous")


def libris_record_echo(record, isbn):
    """The record must echo: an identifiedBy[] entry @type "ISBN" whose
    value equals the requested isbn, under mainEntity (VERIFIED path)."""
    want = isbn_norm(isbn)
    for ib in ((record or {}).get("mainEntity") or {}).get(
            "identifiedBy") or []:
        if isinstance(ib, dict) and ib.get("@type") == "ISBN" \
                and isbn_norm(ib.get("value")) == want:
            return True
    return False


def libris_label(record):
    """mainEntity.summary[0].label — str, or LIST → join " " (the LABEL
    itself may be a list; capture 08 proves it)."""
    summaries = ((record or {}).get("mainEntity") or {}).get("summary") or []
    if not summaries or not isinstance(summaries[0], dict):
        return None
    label = summaries[0].get("label")
    if isinstance(label, list):
        label = " ".join(str(part) for part in label)
    return str(label) if label else None


def libris_record_title(record):
    titles = ((record or {}).get("mainEntity") or {}).get("hasTitle") or []
    for t in titles:
        if isinstance(t, dict) and t.get("title"):
            return str(t["title"])
    return ""


# ── L4 title sanity / L5 edition sanity ──────────────────────────────────────
def title_ok(row_title, page_title):
    """fold(row.title) must OCCUR in fold(page title) — subtitle/series tails
    allowed (the MC 12646 lesson) — through THE ONE fold, never a re-derive."""
    needle = fold(row_title)
    return bool(needle) and needle in fold(page_title or "")


def format_ok(row_format, format_proven):
    """A format the payload NAMES must not contradict the row (probe 02's
    audio workExample is the plant); a payload that names NO format
    contradicts nothing."""
    return format_proven is None or row_format == format_proven


# ── L6 language gate — fold-INDEPENDENT, exact algorithm (F-3/N-3) ──────────
HARD_SV = frozenset("och att den det denna detta inte ej med som eller har "
                    "han hon de sig sitt deras dess honom henne oss vilken "
                    "vilket mycket redan mellan bland utan mot hos".split())
EN_STOPP = frozenset(
    "the and with this that for from about was were you your they their "
    "them she he his her when what which into over after before there who "
    "whom would could should have has had been than then very more most "
    "book".split())


def language_check(text):
    """(accepted, hard, en): casefold-only whole tokens (NO diacritic
    stripping — fold would false-accept English); ACCEPT ⟺ hard ≥ 2 AND
    en ≤ hard − 2 AND hard ≥ 3·en (the N-3 bound)."""
    tokens = [t.casefold() for t in re.findall(r"(?u)\b\w+\b", text or "")]
    hard = sum(1 for t in tokens if t in HARD_SV)
    en = sum(1 for t in tokens if t in EN_STOPP)
    return (hard >= 2 and en <= hard - 2 and hard >= 3 * en), hard, en


# ── L8 cleanup (THE only edit the text ever gets), then L7 re-check ─────────
RE_LEAD_CIT = re.compile(r'^["“][^“”"]*["”]\s*BTJ-h[aä]ftet\s+nr\s*\d{1,3}'
                         r"\s*,\s*\d{4}", re.I)
RE_TRAILSIG = re.compile(r'\s*["”]?\s*Helhetsbetyg\s*:.*$', re.S)
RE_CIT = re.compile(r"BTJ-h[aä]ftet\s+nr\s*\d{1,3}\s*,\s*\d{4}", re.I)
UI_TAIL_RE = re.compile(r"(?:\s*(?:Visa mer|Visa mindre))+\s*$", re.I)
TAGS = ("[Bokinfo]", "[WeDoBooks]")


def plain_text(raw):
    """L8 HTML→plain text: unescape entities, tags to spaces."""
    return _html.unescape(re.sub(r"<[^>]+>", " ", str(raw)))


def l8_clean(raw):
    """(cleaned, refuse|None) — the REV-3 law verbatim: plain text, UI tails
    dropped, then the LIBRIS SUMMARY LAW (i) a leading review quote ONLY as
    ONE UNIT with its glued citation — a quote without the citation is the
    publisher's title-lead/dialogue and SURVIVES; (ii) the trailing review
    signature with quote OPTIONAL; (iii) a remaining citation is head/tail-
    strippable ONLY when the other side is EMPTY after .strip(), MID-TEXT →
    refuse btj-unstrippable; (iv) provenance tags anywhere; collapse
    whitespace runs, keep blank-line breaks as \\n\\n."""
    t = UI_TAIL_RE.sub("", plain_text(raw)).strip()
    m = RE_LEAD_CIT.match(t)
    if m:
        t = t[m.end():].strip()
    t = RE_TRAILSIG.sub("", t)
    m = RE_CIT.search(t)
    if m:
        head, tail = t[:m.start()].strip(), t[m.end():].strip()
        if not tail:
            t = head
        elif not head:
            t = tail
        else:
            return None, "btj-unstrippable"
    for tag in TAGS:
        t = t.replace(tag, "")
    paras = re.split(r"\n\s*\n", t)
    return "\n\n".join(re.sub(r"\s+", " ", p).strip()
                       for p in paras if p.strip()), None


def l7_size(cleaned):
    """L7 AFTER cleanup: whitespace-only NEVER stores (F-7 — the belt to the
    §2 render braces); the cap is CHARS (N-6), 80 ≤ len ≤ 5000."""
    if cleaned is None or cleaned.strip() == "":
        return "empty-after-cleanup"
    if not 80 <= len(cleaned) <= 5000:
        return "size"
    return "store"
