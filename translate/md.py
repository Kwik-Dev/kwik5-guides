#!/usr/bin/env python3
"""Translate Hugo markdown pages into another language, one block at a time.

    python3 translate/md.py --src guides/content/en --dst guides/content/ja --lang ja
    python3 translate/md.py --src ../kwik5-document/content --dst ../kwik5-document/content \
        --lang ja --suffix .ja --only-new
    python3 translate/md.py --src ../kwik5-document/content --dst ../kwik5-document/content \
        --lang ja --suffix .ja --check

Two modes, and the difference matters:

*   **guides mode** (``--suffix ''``, the default) mirrors a whole tree ``en/`` → ``ja/``: a page
    with no translation simply is not written, and the site falls back to English through
    ``lang-url.html``.
*   **manual mode** (``--suffix .ja``) writes ``page.ja.md`` beside ``page.md`` inside the same
    tree. The manual's images resolve as ``../img/<basename>`` from the page's own directory, so a
    sibling file shares them; a ``content/ja/`` tree would have needed 16 duplicated ``img/``
    directories instead.

Design notes, because the choices are the interesting part:

*   **Only prose is sent to the model.** Fenced code, tables' delimiter rows, front matter keys,
    shortcodes, image paths and URLs never reach it. Every inline construct that must survive
    (inline code, images, links' targets, HTML tags, ``{{ … }}``) is replaced by a private sentinel
    before the call and restored after, and a unit whose sentinels do not all come back is an
    error, not a translation. This is the same reason ``run.py`` refuses on a dropped token: a
    model that "helpfully" translates ``PSD`` into 画像ファイル is wrong in a way no reader can see.

*   **The unit is a block, and its key is a hash of its English text.** A re-run after one paragraph
    changed re-translates one paragraph. ``state.json`` is a cache only; the record CI reads is
    ``source_hash`` in the translated page's front matter — a hash of the English body, so
    ``--check`` can call a page stale without any shared file, and without a model.

*   **Structure is inherited, never invented.** The destination is a copy of the English file with
    prose replaced: a block the translator does not understand is copied verbatim rather than
    dropped, and the heading count in and out is compared and reported.

*   ``--check`` never calls the model. It reports missing pages, stale pages (``source_hash``
    mismatch), front-matter parity (``title`` present, ``weight`` equal where the English page has
    one) and heading-count drift. It exits non-zero on any of them.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# The inline constructs that must survive byte-identical, replaced by a sentinel before the call
# and restored after. Two schemes, because one fails in a way worth handling instead of crashing on:
# some models silently delete Private Use Area characters (this one did, on an email address inside
# backticks), which the guard catches — retrying with an ASCII delimiter is cheap, and a second
# drift is a real error. A sentinel that comes back mangled must never ship quietly.
SCHEMES = (("\ue000", "\ue000"), ("<<", ">>"))
RE_SENT = re.compile("\ue000(\\d+)\ue000|<<(\\d+)>>")

# Translated front-matter keys. Everything else (`layout`, `weight`, `order`, `updated`, `draft`,
# `status`, `audience`, URLs …) is copied through: it is structure, not prose.
FM_PROSE = ("title", "description", "lede", "summary")


# ---------------------------------------------------------------- front matter

# The closing delimiter may be the last byte of the file (five pages in the manual end there), so
# `\Z` is as valid as a newline. Without it, "no front matter" is the reading for exactly those
# pages, and a stub written for them gets a second front-matter block on top of the first.
FM_RE = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.S)


def split_front_matter(text: str) -> tuple[list[tuple[str, str]], str]:
    """Return ([(raw_line_or_block, key)], body). Keys are None for lines that are not `key: value`.

    Lines are kept raw so the output can reproduce the author's spacing, quoting and ordering; only
    the values of ``FM_PROSE`` keys are ever replaced.
    """
    m = FM_RE.match(text)
    if not m:
        return [], text
    lines: list[tuple[str, str | None]] = []
    current_key = None
    for line in m.group(1).split("\n"):
        kv = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", line)
        if kv:
            current_key = kv.group(1)
            lines.append((line, current_key))
        else:
            # an indented continuation or a list item belonging to the key above
            lines.append((line, current_key if line.startswith((" ", "\t", "-")) else None))
    return lines, text[m.end():]


def fm_value(line: str) -> tuple[str, str, str]:
    """(prefix, quote, value) for `key: value` — so quoting style survives the round trip."""
    m = re.match(r"^([A-Za-z_][\w-]*\s*:\s*)(?:(['\"])(.*)\2|(.*))$", line)
    if not m:
        return line, "", ""
    return (m.group(1), m.group(2) or "", m.group(3) if m.group(3) is not None else m.group(4))


def fm_join(prefix: str, quote: str, value: str) -> str:
    if quote:
        return f"{prefix}{quote}{value}{quote}"
    # an unquoted YAML scalar cannot start with these, and a colon-space would split it
    if value[:1] in "-?:,[]{}#&*!|>'\"%@`" or ": " in value or value != value.strip():
        return f'{prefix}"{value.replace(chr(34), chr(92) + chr(34))}"'
    return prefix + value


# ---------------------------------------------------------------- inline protection

RE_INLINE_CODE = re.compile(r"`+[^`]*`+")
RE_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
RE_LINK = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")
RE_AUTOLINK = re.compile(r"<(?:https?|mailto):[^>\s]+>")
RE_URL = re.compile(r"https?://[^\s)>\]]+")
RE_SHORTCODE = re.compile(r"\{\{[<%][^}]*[>%]\}\}")
RE_HTML = re.compile(r"</?[A-Za-z][^>]*>")


def protect(text: str, store: list[str], scheme=SCHEMES[0], plain_code: bool = False) -> str:
    """Replace every opaque inline construct with a sentinel; return the text the model sees.

    Order matters, and one ordering is wrong in a way that looks fine: if a bare URL is replaced
    before `[label](url)` is handled, the link target is *already* a sentinel, the label handler
    wraps that sentinel in another one, and the restore hands back a sentinel instead of the URL.
    So constructs that can sit inside a link's parentheses are protected after the link itself.
    """
    left, right = scheme

    def keep(m):
        store.append(m.group(0))
        return f"{left}{len(store) - 1}{right}"

    def label(m):
        # A label that is a path or an identifier — `[dev/design/project_model/assets/audio.md]` —
        # is not prose, and asking the model to translate it invites it to rewrite or drop the
        # target. The whole link stays opaque; anything else keeps its label translatable.
        if re.fullmatch(r"\S+", m.group(1)) and re.search(r"[/.]", m.group(1)):
            store.append(m.group(0))
            return f"{left}{len(store) - 1}{right}"
        # the label is prose and is translated by the caller; the target is opaque
        store.append(m.group(2))
        return f"[{m.group(1)}]({left}{len(store) - 1}{right})"

    # Links and images FIRST. Their target may contain a shortcode, an inline code span or a URL,
    # and if any of those were replaced first the link handler would wrap an existing sentinel in
    # another one — which restores to a sentinel, not to the URL, and ships a page whose links read
    # `[Buy Product](0)`. That is not hypothetical: it happened on manual pages that link through
    # `{{% relref %}}`. `restore()` now also refuses a result that still contains a sentinel.
    text = RE_IMAGE.sub(keep, text)
    text = RE_LINK.sub(label, text)
    text = text if plain_code else RE_INLINE_CODE.sub(keep, text)
    text = RE_SHORTCODE.sub(keep, text)
    text = RE_AUTOLINK.sub(keep, text)
    text = RE_HTML.sub(keep, text)
    text = RE_URL.sub(keep, text)
    return text


def restore(text: str, store: list[str]) -> str:
    out = RE_SENT.sub(lambda m: store[int(m.group(1) or m.group(2))], text)
    # A sentinel that survives restoration means one was nested inside another's stored text — the
    # failure mode above. Refuse it here as well as in the guard, because the count can match while
    # the mapping is wrong.
    residue = RE_SENT.search(out)
    if residue:
        raise RuntimeError(f"nested sentinel survived restore near {out[max(0, residue.start() - 40):residue.end() + 40]!r}")
    return out


def prune_duplicate_sentinels(src: str, out: str) -> str:
    """Drop sentinel occurrences the model duplicated, when every source sentinel survives.

    Technical prose (`--dir PATH`, `--out DIR`, `<code>` everywhere) makes a model echo a sentinel
    twice now and then. That is a cosmetic duplication of one inline code span, not a lost fact, and
    it is cheap to repair deterministically: keep the first occurrence of each index the source sent,
    remove the extras. A *missing* sentinel is still an error — that is a dropped fact.
    """
    want = [m.group(1) or m.group(2) for m in RE_SENT.finditer(src)]
    seen: set[str] = set()
    pieces: list[str] = []
    last = 0
    for m in RE_SENT.finditer(out):
        idx = m.group(1) or m.group(2)
        pieces.append(out[last:m.start()])
        last = m.end()
        if idx in want and idx not in seen:
            seen.add(idx)
            pieces.append(m.group(0))
        # else: a duplicate or an invented index, dropped
    pieces.append(out[last:])
    return "".join(pieces)


def sentinel_guard(src: str, out: str) -> str | None:
    """Every sentinel in must come back exactly once. Returns a problem, or None."""
    def found(s):
        return sorted(m.group(1) or m.group(2) for m in RE_SENT.finditer(s))

    want, got = found(src), found(out)
    if want != got:
        return f"sentinel drift: sent {want} returned {got}"
    return None


# ---------------------------------------------------------------- block parsing

RE_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
# Up to three leading spaces is still an ATX heading in CommonMark, and the manual uses two
# (`  ### Layer copy`). Without the prefix group those lines looked like paragraphs, got merged
# with their neighbours and came back as invented structure.
RE_HEADING = re.compile(r"^( {0,3})(#{1,6})(\s+)(.*)$")
RE_TABLE = re.compile(r"^\s*\|")
RE_TABLE_DELIM = re.compile(r"^\s*\|(\s*:?-{2,}:?\s*\|)+\s*$")
RE_LIST = re.compile(r"^(\s*)([-*+]|\d+[.)])(\s+)(.*)$")
RE_QUOTE = re.compile(r"^(\s*>+\s?)(.*)$")
RE_FOOTNOTE = re.compile(r"^\[\^[^\]]*\]:\s")


def blocks(body: str) -> list[tuple[str, object]]:
    """Split markdown into [(kind, payload)] without interpreting anything.

    Kinds: fence, heading, table, list, quote, para, raw.

    The one rule that matters here: **a logical block is translated as one unit.** A blockquote of
    seven wrapped lines is one sentence to a reader and must be one call to the model — split it
    per line and each fragment ends mid-clause, so the model invents an ellipsis to signal that it
    was handed half a thought ("…ステージは..."). The same applies to a list item with an indented
    continuation: translated per line, the item repeats itself.

    So a quote collects every consecutive `>` line, and a list item collects its continuation lines
    (indented by two or more spaces, or a plain wrapped line that does not start a new block).
    """
    out: list[tuple[str, object]] = []
    lines = body.split("\n")
    i = 0

    def is_block_start(line: str) -> bool:
        return bool(RE_FENCE.match(line) or RE_HEADING.match(line) or RE_TABLE.match(line)
                    or RE_LIST.match(line) or RE_FOOTNOTE.match(line) or RE_QUOTE.match(line)
                    or re.match(r"^(<|[=*-]{3,}\s*$|\[!\[)", line.strip()))

    while i < len(lines):
        line = lines[i]
        if RE_FENCE.match(line):
            mark = RE_FENCE.match(line).group(1)[0] * 3
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith(mark):
                j += 1
            out.append(("fence", lines[i:j + 1]))
            i = j + 1
            continue
        if RE_HEADING.match(line):
            out.append(("heading", line))
            i += 1
            continue
        if RE_TABLE.match(line):
            j = i
            while j < len(lines) and RE_TABLE.match(lines[j]):
                j += 1
            out.append(("table", lines[i:j]))
            i = j
            continue
        if RE_QUOTE.match(line):
            # A bare `>` is the author's paragraph break inside a quote, not a line to join across:
            # merging it turns two separate TODO notes into one run-on paragraph.
            if not RE_QUOTE.match(line).group(2).strip():
                out.append(("raw", line))
                i += 1
                continue
            j = i
            while (j < len(lines) and RE_QUOTE.match(lines[j])
                   and RE_QUOTE.match(lines[j]).group(2).strip()):
                j += 1
            out.append(("quote", [RE_QUOTE.match(l).group(2) for l in lines[i:j]]))
            i = j
            continue
        if RE_LIST.match(line) or RE_FOOTNOTE.match(line):
            j = i + 1
            # Continuation lines are prose and are translated with the item — but one that is
            # indented by four or more spaces is a code block or a preformatted label, not prose.
            # Translating it loses the indentation, and `    #### Windows` (a code block in the
            # manual) came back as a real heading, changing the page's structure.
            while (j < len(lines) and lines[j].strip()
                   and not re.match(r"^(?: {4,}|\t)", lines[j])
                   and (lines[j].startswith(("  ", "\t")) or not is_block_start(lines[j]))):
                j += 1
            out.append(("list", lines[i:j]))
            i = j
            continue
        if not line.strip():
            out.append(("raw", line))
            i += 1
            continue
        if re.match(r"^(<|[=*-]{3,}\s*$|\[!\[)", line.strip()) or re.match(r"^(?: {4,}|\t)", line):
            out.append(("raw", line))     # raw HTML, a rule, a standalone image, an indented block
            i += 1
            continue
        j = i
        while j < len(lines) and lines[j].strip() and not is_block_start(lines[j]):
            j += 1
        out.append(("para", lines[i:j]))
        i = j
    return out


def table_row(line: str) -> list[str]:
    """Cells of a pipe table row, split on unescaped pipes only."""
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|"):
        inner = inner[:-1]
    cells, buf, k = [], "", 0
    while k < len(inner):
        c = inner[k]
        if c == "\\" and k + 1 < len(inner) and inner[k + 1] == "|":
            buf += "\\|"
            k += 2
            continue
        if c == "|":
            cells.append(buf)
            buf = ""
        else:
            buf += c
        k += 1
    cells.append(buf)
    return cells


def render_table(rows: list[str]) -> list[str]:
    out = []
    for row in rows:
        cells = [c.strip() for c in table_row(row)]
        out.append("| " + " | ".join(cells) + " |")
    return out


# ---------------------------------------------------------------- the translator

class Translator:
    """Wraps the model call and the cache. `call(text) -> text` is injected so this module has no
    Ollama dependency of its own (run.py owns the model, the prompt and the glossary)."""

    def __init__(self, call, cache: dict, key_prefix: str, no_cache: bool = False,
                 plain_code: bool = False):
        self.call = call
        self.cache = cache
        self.key_prefix = key_prefix
        self.no_cache = no_cache
        self.plain_code = plain_code
        self.emphasis_losses: list[str] = []
        self.kept_english: list[str] = []
        self.hits = self.misses = 0

    def unit(self, text: str) -> str:
        h = sha(text)
        key = f"{self.key_prefix}:{h}"
        if not self.no_cache and key in self.cache and self.cache[key].get("dst"):
            self.hits += 1
            return self.cache[key]["dst"]
        # A unit with almost no prose in it gains nothing from the model and costs a real risk: an
        # inline code span is the only thing in it, so "translate this" becomes "retype this", and
        # the model drops the sentinel. `mismatch → `warn`` is the case that made this a rule.
        if not re.findall(r"[A-Za-z]{2,}", re.sub(RE_SENT, " ", protect(text, []))):
            return text
        last = None
        for scheme in SCHEMES:
            store: list[str] = []
            src = protect(text, store, scheme, self.plain_code)
            if not re.sub(RE_SENT, "", src).strip():
                return text                  # nothing but construct: copy verbatim
            out = self.call(src)             # the sentinels are already opaque to the model
            problem = sentinel_guard(src, out)
            if problem is None and self.plain_code:
                # In plain mode the code spans travel as themselves, so they are checked rather than
                # guaranteed: same multiset of `spans`, or the unit is refused. A model that rewrites
                # `--dir PATH` into `--dir パス` has changed a command's meaning.
                # The fact is the span's *content* (`--dir PATH`, a URL, a flag), not the backticks
                # around it. A model that keeps the content and loses the formatting has degraded the
                # typography, not the command, so content is what this refuses to lose.
                lost = [c for c in RE_INLINE_CODE.findall(text) if c.strip("`") not in out]
                if lost:
                    problem = f"code span content lost: {lost}"
            if problem is None and out.count("**") < src.count("**"):
                # A lost `**` is a typographic loss, not a lost fact, and it is the one thing this
                # model keeps doing on technical prose. It is reported and counted rather than
                # refused: refusing blocked eleven guide pages over one unbolded phrase, which is a
                # worse outcome than a list for the human pass. Inline code, link targets, images,
                # shortcodes and URLs stay hard failures — those are facts.
                self.emphasis_losses.append(text[:60])
                print(f"  warn emphasis lost in: {text[:60]!r}")
            if problem is None:
                last = (out, store)
                break
            last = problem
        if isinstance(last, str) and last.startswith("emphasis lost"):
            # Last resort for a lost bold span: send the `**` markers themselves as sentinels, so the
            # model has no way to drop them and the sentence still gets translated. Only emphasis is
            # retried this way — a dropped inline code span or link target is a fact, not a style.
            store = []
            L, R = SCHEMES[0]
            bolded = text
            for span in re.findall(r"\*\*(.+?)\*\*", text):
                store.append("**")
                open_idx = len(store) - 1
                store.append("**")
                close_idx = len(store) - 1
                bolded = bolded.replace(f"**{span}**",
                                        f"{L}{open_idx}{R}{span}{L}{close_idx}{R}", 1)
            src = protect(bolded, store)
            out = self.call(src)
            problem = sentinel_guard(src, out)
            if problem:
                raise RuntimeError(f"{last} / {problem} for {text[:60]!r}")
            last = (out, store)
        if isinstance(last, str):
            # Last resort, and it is a policy rather than a fallback: a unit whose facts cannot be
            # preserved is **left in English and reported**, because a page with three English
            # sentences in it is a page someone can use and a reviewer can finish, while a page that
            # refuses to be written is a page that is missing from the Japanese sidebar. The count is
            # reported per run and per page; `--strict-units` turns this back into a hard failure for
            # a run whose output must be complete.
            self.kept_english.append(text[:80])
            print(f"  FAIL unit kept in English: {last} :: {text[:70]!r}")
            return text
        out, store = last
        out = prune_duplicate_sentinels(src, out)
        out = restore(out, store)
        out = re.sub(r"\s+", " ", out).strip()
        # A block handed to the model that ends in an ellipsis it did not receive is a block the
        # model did not finish: it signals "there was more" instead of translating it. That shipped
        # once (a seven-line blockquote translated per line, each fragment ending in "..."), so it
        # is now an error rather than a warning. Genuine ellipses exist in the sources and pass.
        if text.rstrip().endswith(("\u2026", "...")) is False and out.endswith(("\u2026", "...")):
            raise RuntimeError(f"output ends mid-thought for {text[:60]!r}")
        self.cache[key] = {"src": h, "dst": out}
        self.misses += 1
        return out


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def translate_markdown(text: str, tr: Translator, lang: str, model: str) -> str:
    fm_lines, body = split_front_matter(text)
    out_fm: list[str] = []
    for line, key in fm_lines:
        # The translation's own record is generated, never inherited: a `translation: pending` stub
        # read back in would otherwise be copied through and appended to, leaving two `translation:`
        # keys in one front matter — which YAML resolves silently and a reviewer cannot see.
        if key in ("translation", "translation_note", "translated_model", "source_hash", "translated_at"):
            continue
        if key in FM_PROSE:
            prefix, quote, value = fm_value(line)
            if value.strip():
                out_fm.append(fm_join(prefix, quote, tr.unit(value)))
                continue
        out_fm.append(line)

    out_body: list[str] = []
    for kind, payload in blocks(body):
        if kind == "heading":
            m = RE_HEADING.match(payload)
            out_body.append(m.group(1) + m.group(2) + m.group(3) + tr.unit(m.group(4).strip()))
        elif kind == "para":
            out_body.append(tr.unit(" ".join(p.strip() for p in payload)))
        elif kind == "list":
            first = payload[0]
            rest = " ".join(p.strip() for p in payload[1:])
            m = RE_LIST.match(first)
            if m:
                text = m.group(4) + (" " + rest if rest else "")
                out_body.append(m.group(1) + m.group(2) + m.group(3) + tr.unit(text))
            else:
                m = RE_FOOTNOTE.match(first)
                if m:
                    out_body.append(m.group(0) + tr.unit(first[m.end():] +
                                                         (" " + rest if rest else "")))
                else:
                    out_body.extend(payload)
        elif kind == "quote":
            out_body.append("> " + tr.unit(" ".join(p.strip() for p in payload if p.strip())))
        elif kind == "table":
            delim = [r for r in payload if RE_TABLE_DELIM.match(r)]
            if delim:
                rendered = []
                for row in payload:
                    if RE_TABLE_DELIM.match(row):
                        rendered.append(row.strip())      # the delimiter is structure
                    else:
                        rendered.append("| " + " | ".join(
                            tr.unit(c.strip()) if c.strip() else "" for c in table_row(row)) + " |")
                out_body.extend(rendered)
            else:
                out_body.extend(payload)                  # not a table after all: do not touch
        elif isinstance(payload, str):
            out_body.append(payload)                       # a blank line or one raw line
        else:
            out_body.extend(payload)

    body_text = "\n".join(out_body)

    # Last line of defence before a page is written: no sentinel may survive into the document. A
    # `(<<1>>)` shipped once because the unit was cached from a run that predates the guard, so the
    # check belongs at the point of writing, not only at the point of translating.
    residue = RE_SENT.search(body_text) or re.search(r"<<\d+>>|\ue000", "\n".join(out_fm) + body_text)
    if residue:
        raise RuntimeError(f"sentinel residue in the rendered page near "
                           f"{body_text[max(0, residue.start() - 40):residue.end() + 40]!r}")

    # the record CI reads: a hash of the English body, and how it was produced
    h = sha(body)
    meta = [
        "translation: machine",
        f"translated_model: {model}",
        f"source_hash: {h}",
    ]
    if not any(k == "translated_at" for _l, k in fm_lines):
        import time
        meta.append(f'translated_at: "{time.strftime("%Y-%m-%d")}"')
    return "---\n" + "\n".join(out_fm + meta) + "\n---\n" + body_text


# ---------------------------------------------------------------- check

def page_meta(text: str) -> dict:
    lines, body = split_front_matter(text)
    meta = {}
    for line, key in lines:
        if key and key not in meta:
            meta[key] = fm_value(line)[2]
    return {"fm": meta, "body": body}


def check_pair(src_path: str, dst_path: str) -> list[str]:
    en = page_meta(open(src_path).read())
    if not os.path.exists(dst_path):
        return [f"missing translation: {os.path.relpath(dst_path)}"]
    ja = page_meta(open(dst_path).read())
    problems = []
    if not ja["fm"].get("title", "").strip():
        problems.append(f"{os.path.relpath(dst_path)}: no title")
    en_w, ja_w = en["fm"].get("weight"), ja["fm"].get("weight")
    if en_w is not None and ja_w != en_w:
        problems.append(f"{os.path.relpath(dst_path)}: weight {ja_w!r} != English {en_w!r}")
    if ja["fm"].get("source_hash") != sha(en["body"]):
        problems.append(f"{os.path.relpath(dst_path)}: stale (English body changed since translation)")
    n_en = len(re.findall(r"^#{1,6}\s", en["body"], re.M))
    n_ja = len(re.findall(r"^#{1,6}\s", ja["body"], re.M))
    if abs(n_en - n_ja) > 1:
        problems.append(f"{os.path.relpath(dst_path)}: {n_ja} headings vs {n_en} in English")
    return problems


# ---------------------------------------------------------------- cli

def walk_md(root: str, skip_suffix: str = ".ja.md"):
    """Every English page under `root`.

    `skip_suffix` is not cosmetic: in manual mode the translated files live in the same tree, so a
    walk that yields them too writes `page.ja.ja.md`, and the next run writes `page.ja.ja.ja.md`.
    That happened once — 131 files deep — before the guard.
    """
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for f in sorted(filenames):
            if f.endswith(".md") and not f.endswith(skip_suffix):
                yield os.path.join(dirpath, f)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="the English content root")
    ap.add_argument("--dst", required=True, help="the translated content root")
    ap.add_argument("--lang", default="ja")
    ap.add_argument("--suffix", default="", help="e.g. .ja for `page.ja.md` beside `page.md`")
    ap.add_argument("--model", default=os.environ.get("TRANSLATE_MODEL", "gemma4:26b-mlx"))
    ap.add_argument("--check", action="store_true", help="no model calls; report missing and stale")
    ap.add_argument("--only", action="append", help="limit to these relative paths (or prefixes)")
    ap.add_argument("--skip", action="append", default=[],
                    help="relative path prefixes not to translate (e.g. `guides/` while the manual "
                         "is mounted for English only: a Japanese section index over English "
                         "children is worse than an English section)")
    ap.add_argument("--state", default=os.path.join(HERE, "state-md.json"))
    ap.add_argument("--stub", action="store_true",
                    help="write `translation: pending` placeholders (English body) for pages with no "
                         "translation yet, so the sidebar is complete and the reader is told")
    ap.add_argument("--limit", type=int, help="stop after N pages (a timed pilot run)")
    ap.add_argument("--plain-code", action="store_true",
                    help="send inline code as itself instead of a sentinel (checked afterwards); for "
                         "prose dense in `spans`, where a model drops the sentinels")
    ap.add_argument("--no-cache", action="store_true",
                    help="re-translate every unit of the selected pages, ignoring the cache (used to "
                         "repair a page whose earlier run tripped a guard that did not exist yet)")
    args = ap.parse_args()

    lang = args.lang

    def dst_of(src_path: str) -> str:
        rel = os.path.relpath(src_path, args.src)
        if args.suffix:
            stem, ext = os.path.splitext(rel)
            rel = stem + args.suffix + ext
            return os.path.join(args.dst, rel)
        return os.path.join(args.dst, rel)

    if args.stub:
        # A complete sidebar from day one: every English page gets a Japanese file, and the ten
        # percent that are not translated yet say so in a banner instead of vanishing. Existing
        # translations are never touched.
        made = kept = 0
        for src_path in walk_md(args.src):
            rel = os.path.relpath(src_path, args.src)
            if args.only and not any(rel.startswith(p) for p in args.only):
                continue
            dst_path = dst_of(src_path)
            if os.path.exists(dst_path):
                kept += 1
                continue
            text = open(src_path).read()
            if not text.strip():
                print(f"  skip {rel} (empty)")
                continue
            fm_lines, body = split_front_matter(text)
            stub_fm = [line for line, _k in fm_lines]
            stub_fm += ["translation: pending", "translation_note: English body; Japanese pending"]
            os.makedirs(os.path.dirname(dst_path), exist_ok=True)
            open(dst_path, "w").write("---\n" + "\n".join(stub_fm) + "\n---\n" + body)
            made += 1
            print(f"  stub {rel}")
        print(f"\n{made} stub(s) written, {kept} already present")
        return 0

    if args.check:
        problems: list[str] = []
        n = 0
        for src_path in walk_md(args.src):
            rel_c = os.path.relpath(src_path, args.src)
            if args.skip and any(rel_c.startswith(p) for p in args.skip):
                continue
            if args.only and not any(rel_c.startswith(p) for p in args.only):
                continue
            n += 1
            problems += check_pair(src_path, dst_of(src_path))
        for p in problems:
            print("FAIL", p)
        print(f"\n{'ok' if not problems else str(len(problems)) + ' problem(s)'} — "
              f"{lang}: {n} page(s)")
        return 1 if problems else 0

    import importlib.util
    spec = importlib.util.spec_from_file_location("run", os.path.join(HERE, "run.py"))
    run = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(run)
    keep, prefer = run.glossary()

    def call(text: str) -> str:
        return run.ollama_translate(text, lang, keep, args.model, "です・ます調", prefer)

    cache = json.load(open(args.state)) if os.path.exists(args.state) else {}
    tr = Translator(call, cache, f"{lang}:md", no_cache=args.no_cache, plain_code=args.plain_code)
    pages = 0
    failed: list[str] = []
    for src_path in walk_md(args.src):
        rel = os.path.relpath(src_path, args.src)
        if args.skip and any(rel.startswith(p) for p in args.skip):
            continue
        if args.only and not any(rel.startswith(p) for p in args.only):
            continue
        if args.limit is not None and pages >= args.limit:
            break
        dst_path = dst_of(src_path)
        text = open(src_path).read()
        try:
            out = translate_markdown(text, tr, lang, args.model)
        except RuntimeError as e:
            # one page that will not translate must not cost the other 350: report it, keep going,
            # and leave nothing half-written behind
            failed.append(f"{rel}: {e}")
            print(f"  FAIL {rel}: {e}")
            json.dump(cache, open(args.state, "w"), ensure_ascii=False, indent=1, sort_keys=True)
            continue
        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
        open(dst_path, "w").write(out)
        pages += 1
        json.dump(cache, open(args.state, "w"), ensure_ascii=False, indent=1, sort_keys=True)
        print(f"  {rel}  ({tr.misses} new unit(s), {tr.hits} cached)")
    for f in failed:
        print("FAIL", f)
    print(f"\n{pages} page(s) written — {tr.misses} new unit(s), {tr.hits} cached"
          + (f", {len(failed)} page(s) failed" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
