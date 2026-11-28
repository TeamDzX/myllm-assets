#!/usr/bin/env python3
"""
MyLLMos gallery submission scanner — a first-pass security filter for community
apps. It mechanically enforces the CONTRIBUTING rules that matter most for
supply-chain safety: a reviewed app must be self-contained (so it can't change
after review) and must not do anything that escapes the sandbox or hides
behaviour.

Usage:
    python3 scan_app.py apps-src/<slug>.html [more.html ...]

Exit code 0 = no BLOCK findings; 1 = at least one BLOCK finding (or bad input).

NOTE: this is a *filter*, not a proof of safety. Regexes can't fully parse JS,
so a clean scan still needs the human review in GALLERY-REVIEW.md. Its job is to
catch the mechanical violations reliably and surface the rest for a human.
"""
import sys, re, os

# Each rule: (severity, name, compiled regex, explanation).
# BLOCK  = violates "self-contained / can't change after review", or sandbox escape.
# REVIEW = needs human judgement (often legitimate, sometimes not).
BLOCK, REVIEW, INFO = "BLOCK", "REVIEW", "INFO"

RULES = [
    # --- external code / resources that can be swapped after review ---
    (BLOCK, "remote-script",
     re.compile(r"<script\b[^>]*\bsrc\s*=\s*[\"']\s*(?:https?:)?//", re.I),
     "Remote <script src> — external code can be replaced with malware after review. Inline it."),
    (BLOCK, "remote-stylesheet",
     re.compile(r"<link\b[^>]*\bhref\s*=\s*[\"']\s*(?:https?:)?//[^\"']*[\"'][^>]*\brel\s*=\s*[\"']stylesheet|<link\b[^>]*\brel\s*=\s*[\"']stylesheet[\"'][^>]*\bhref\s*=\s*[\"']\s*(?:https?:)?//", re.I),
     "Remote stylesheet — external CSS can change after review (and can exfiltrate via CSS). Inline it."),
    # The official video players are the one carve-out. An <iframe> at a fixed
    # player host is not "third-party code the author can swap after review":
    # the author controls only which video id is shown, and MyLLM itself already
    # embeds exactly these two natively (play_video, HTMLTools.swift). Blocking a
    # gallery app for doing what the app does made the gate stricter than the
    # product. It is also the only lawful way to play these videos — the players
    # carry their own ads and counts, which extracting a stream URL would strip.
    # Still surfaced as REVIEW below, so a human always sees it.
    (BLOCK, "remote-iframe",
     re.compile(r"<iframe\b[^>]*\bsrc\s*=\s*[\"']\s*(?:https?:)?//"
                r"(?!(?:www\.)?youtube-nocookie\.com/embed/"
                r"|player\.vimeo\.com/video/)", re.I),
     "Remote <iframe> — loads third-party code/content that can change after review."),
    (REVIEW, "player-embed",
     re.compile(r"<iframe\b[^>]*\bsrc\s*=\s*[\"']\s*(?:https?:)?//"
                r"(?:(?:www\.)?youtube-nocookie\.com/embed/|player\.vimeo\.com/video/)", re.I),
     "Official video-player embed (allowed). Check the src host is literal, not built from a variable."),
    (BLOCK, "remote-object-embed",
     re.compile(r"<(?:object|embed)\b[^>]*\b(?:data|src)\s*=\s*[\"']\s*(?:https?:)?//", re.I),
     "Remote <object>/<embed> — external plugin content."),
    (BLOCK, "base-href",
     re.compile(r"<base\b[^>]*\bhref\s*=", re.I),
     "<base href> can silently repoint every relative URL to a remote origin."),
    (BLOCK, "meta-refresh",
     re.compile(r"<meta\b[^>]*http-equiv\s*=\s*[\"']refresh[\"'][^>]*url\s*=", re.I),
     "<meta refresh> redirect to another page."),

    # --- dynamic code execution (can run fetched/obfuscated code) ---
    (BLOCK, "eval",
     re.compile(r"\beval\s*\("),
     "eval() runs arbitrary strings as code — a common way to execute hidden/fetched payloads."),
    (BLOCK, "new-function",
     re.compile(r"\bnew\s+Function\s*\("),
     "new Function() compiles strings into code — same risk as eval()."),
    (BLOCK, "dynamic-script",
     re.compile(r"createElement\(\s*[\"'`]script[\"'`]"),
     "Dynamically creates a <script> element — a path to load and run code that wasn't present at review. Inline it."),
    (REVIEW, "dynamic-import",
     re.compile(r"\bimport\s*\(\s*[\"'`]?https?:", re.I),
     "Dynamic import() of a remote module."),
    (REVIEW, "document-write",
     re.compile(r"\bdocument\.write(?:ln)?\s*\("),
     "document.write — check it isn't injecting remote/dynamic markup."),
    (REVIEW, "settimeout-string",
     re.compile(r"\bset(?:Timeout|Interval)\s*\(\s*[\"']"),
     "setTimeout/Interval with a string argument behaves like eval()."),

    # --- network paths that bypass the audited myllmFetch bridge ---
    (REVIEW, "raw-fetch",
     re.compile(r"(?<![.\w])fetch\s*\("),
     "Direct fetch() — prefer myllmFetch (audited, permission-gated). Check the destination."),
    (REVIEW, "xhr",
     re.compile(r"\bXMLHttpRequest\b"),
     "XMLHttpRequest — prefer myllmFetch. Check the destination."),
    (REVIEW, "websocket",
     re.compile(r"\bnew\s+WebSocket\s*\(|\bEventSource\s*\("),
     "WebSocket/EventSource — a persistent channel off-device. Justify it."),
    (REVIEW, "beacon",
     re.compile(r"\bnavigator\.sendBeacon\s*\("),
     "sendBeacon — a classic silent-exfiltration pattern. Justify the destination."),

    # --- sandbox / platform misuse ---
    (REVIEW, "js-dialogs",
     re.compile(r"(?<![.\w])(?:alert|confirm|prompt)\s*\("),
     "alert/confirm/prompt don't work in the MyLLMos web view — use in-page UI."),
    (REVIEW, "web-storage",
     re.compile(r"\b(?:local|session)Storage\b"),
     "localStorage/sessionStorage don't persist here — use myllmStorage."),
    (REVIEW, "fingerprinting",
     re.compile(r"\bnavigator\.(?:userAgent|platform|plugins|hardwareConcurrency|deviceMemory|languages)\b|\bcanvas[^;]{0,40}toDataURL"),
     "Device/fingerprinting signals — check it isn't tracking the user."),
    (BLOCK, "crypto-mining",
     # Specific miner-library signatures only — NOT the bare word "miner", which
     # appears in ordinary dictionaries (word games etc.).
     re.compile(r"coinhive|coin-hive|authedmine|cryptonight|coinimp|webminepool|"
                r"jsecoin|crypto-?loot|deepminer|minero\.cc|hashrate", re.I),
     "Cryptocurrency-mining library signature — banned by the content policy."),

    # --- obfuscation (hiding what the code does) ---
    (REVIEW, "b64-decode-heavy",
     re.compile(r"\batob\s*\(|\bunescape\s*\(|String\.fromCharCode\s*\("),
     "Decoding routines (atob/unescape/fromCharCode) — check they aren't reconstituting hidden code."),
]

# A long run of base64-looking characters in a string literal often hides a payload
# (legit inline images use data: URIs, which we exempt).
B64_BLOB = re.compile(r"[\"'`]([A-Za-z0-9+/]{240,}={0,2})[\"'`]")
DATA_URI = re.compile(r"data:[a-z0-9.+-]+/[a-z0-9.+-]+;base64,", re.I)


def line_of(text, idx):
    return text.count("\n", 0, idx) + 1


def scan(path):
    try:
        html = open(path, encoding="utf-8", errors="replace").read()
    except OSError as e:
        print(f"  cannot read {path}: {e}")
        return {BLOCK: [("read-error", 0, str(e))]}

    findings = {BLOCK: [], REVIEW: [], INFO: []}
    for sev, name, rx, _ in RULES:
        for m in rx.finditer(html):
            findings[sev].append((name, line_of(html, m.start()), m.group(0)[:70].replace("\n", " ")))

    # obfuscation blobs, excluding legitimate data: URIs
    for m in B64_BLOB.finditer(html):
        pre = html[max(0, m.start() - 40):m.start()]
        if DATA_URI.search(pre):
            continue
        findings[REVIEW].append(("obfuscated-blob", line_of(html, m.start()),
                                 f"{len(m.group(1))}-char base64 string literal"))

    # remote images are ALLOWED by the rules — record as INFO for awareness
    for m in re.finditer(r"<img\b[^>]*\bsrc\s*=\s*[\"']\s*(?:https?:)?//([^\"'/]+)", html, re.I):
        findings[INFO].append(("remote-image", line_of(html, m.start()), m.group(1)))

    # which sandbox bridges the app uses (cross-check against declared needs)
    bridges = sorted(set(re.findall(r"\bmyllm(?:Fetch|Storage|Ask|Vision|Generate\w+|Location|Steps|Widget|Chat|"
                                    r"Memory|Transcribe\w*|Scan|Haptic|Share\w*|SaveImage|PickImage|"
                                    r"Video|Files|Intent|System|Theme)\b", html)))
    if bridges:
        findings[INFO].append(("bridges", 0, ", ".join(bridges)))

    return findings


# Review-approved exceptions to a SPECIFIC finding, keyed by filename → the
# waived finding name(s). Scoped on purpose: only the named finding is excused,
# so any OTHER block in that file still fails, and a future change that adds a
# new issue is NOT masked. First-party only — community apps get no exceptions.
# Rationale for each is in GALLERY-REVIEW.md "Documented exceptions".
EXCEPTIONS = {
    "retro-player.html": {"dynamic-script"},   # EmulatorJS runtime from cdn.emulatorjs.org
    "retro-shell.html":  {"dynamic-script"},
    # PDF Viewer inlines PDF.js 3.11.174 (Apache-2.0, libs/pdfjs-3.11.174/). Its minified code contains
    # `new Function` (compiled glyph paths + PostScript functions, both gated on the isEvalSupported
    # option, which the app passes as false), `eval("require")` (Node.js-only branch, isNodeJS is false
    # in the web view) and `createElement("script")` (loadScript for an external worker, reached only
    # when globalThis.pdfjsWorker is missing — the app inlines the worker bundle, which defines it, so
    # PDF.js uses its in-page "fake worker"). All three paths are dead in this app; the app's own code
    # contains none of them (checked by scanning the app script on its own).
    "pdf-viewer.html":   {"new-function", "eval", "dynamic-script"},
}


def report(path, findings):
    size_kb = round(os.path.getsize(path) / 1024) if os.path.exists(path) else 0
    print(f"\n=== {path}  ({size_kb} KB) ===")
    if size_kb > 600:
        findings[REVIEW].insert(0, ("size", 0, f"{size_kb} KB > 600 KB guideline"))
    # peel off any documented, scoped exceptions before counting real blocks
    allowed = EXCEPTIONS.get(os.path.basename(path), set())
    waived = [f for f in findings[BLOCK] if f[0] in allowed]
    findings[BLOCK] = [f for f in findings[BLOCK] if f[0] not in allowed]
    n_block = len(findings[BLOCK])
    for sev in (BLOCK, REVIEW, INFO):
        items = findings[sev]
        if not items:
            continue
        # group by rule name: count + first line, so a big app doesn't spew a wall
        by_name = {}
        for name, ln, snip in items:
            g = by_name.setdefault(name, {"count": 0, "first": ln, "snip": snip})
            g["count"] += 1
            if ln and (not g["first"] or ln < g["first"]):
                g["first"] = ln
        print(f"  {sev} ({len(by_name)} type{'s' if len(by_name) != 1 else ''}):")
        for name in sorted(by_name):
            g = by_name[name]
            where = f"line {g['first']}" if g["first"] else "—"
            times = f", {g['count']} occurrences" if g["count"] > 1 else ""
            detail = f"  ·  {g['snip']}" if name in ("remote-image", "bridges") else ""
            print(f"    - {name}  ({where}{times}){detail}")
    if waived:
        names = sorted({f[0] for f in waived})
        print(f"  EXCEPTION ({len(names)} — documented, GALLERY-REVIEW.md):")
        for name in names:
            print(f"    - {name}  (accepted first-party exception)")
    if n_block:
        verdict = "BLOCK"
    elif waived:
        verdict = "PASS · documented exception"
    elif findings[REVIEW]:
        verdict = "REVIEW"
    else:
        verdict = "PASS"
    print(f"  VERDICT: {verdict}" + (f"  ({n_block} blocking)" if n_block else ""))
    return n_block


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    total_block = 0
    for path in argv[1:]:
        total_block += report(path, scan(path))
    print(f"\nScanned {len(argv) - 1} app(s); {total_block} blocking finding(s).")
    return 1 if total_block else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
