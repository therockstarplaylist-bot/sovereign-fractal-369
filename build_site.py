#!/usr/bin/env python3
"""Regenerate index.html from README.md, ANALYSIS.md and results/. Standard library only."""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))


REPO_BLOB = "https://github.com/therockstarplaylist-bot/sovereign-fractal-369/blob/main/"


def fix_href(h):
    """The page may be served without the repo files next to it, so point relative links at GitHub."""
    return h if h.startswith(("http://", "https://", "#")) else REPO_BLOB + h


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: '<a href="%s">%s</a>' % (fix_href(m.group(2)), m.group(1)), t)
    t = re.sub(r"(?<![\">=])(https?://(?:[^\s<()]|\([^\s<()]*\))+[^\s<().,;])", r'<a href="\1">\1</a>', t)
    return t


def md(text):
    out, lines, i = [], text.split("\n"), 0
    para = []
    def flush():
        if para:
            out.append("<p>%s</p>" % inline(" ".join(para))); para.clear()
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            flush(); j = i + 1; buf = []
            while j < len(lines) and not lines[j].startswith("```"):
                buf.append(lines[j]); j += 1
            out.append("<pre><code>%s</code></pre>" % html.escape("\n".join(buf))); i = j + 1; continue
        m = re.match(r"(#{1,4}) (.*)", ln)
        if m:
            flush(); n = len(m.group(1)); out.append("<h%d>%s</h%d>" % (n, inline(m.group(2)), n)); i += 1; continue
        if ln.startswith("|") and i + 1 < len(lines) and re.match(r"\|[-| :]+\|$", lines[i + 1]):
            flush(); rows = []; j = i
            while j < len(lines) and lines[j].startswith("|"):
                rows.append([c.strip() for c in lines[j].strip().strip("|").split("|")]); j += 1
            h = "".join("<th>%s</th>" % inline(c) for c in rows[0])
            b = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r) for r in rows[2:])
            out.append("<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (h, b)); i = j; continue
        if ln.startswith("> "):
            flush(); out.append("<blockquote>%s</blockquote>" % inline(ln[2:])); i += 1; continue
        if re.match(r"\s*([*-]|\d+\.) ", ln):
            flush(); ordered = bool(re.match(r"\s*\d+\.", ln)); items = []; j = i
            while j < len(lines) and (re.match(r"\s*([*-]|\d+\.) ", lines[j]) or (lines[j].startswith("  ") and lines[j].strip())):
                if re.match(r"\s*([*-]|\d+\.) ", lines[j]):
                    items.append(re.sub(r"^\s*([*-]|\d+\.) ", "", lines[j]))
                else:
                    items[-1] += " " + lines[j].strip()
                j += 1
            tag = "ol" if ordered else "ul"
            out.append("<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % inline(x) for x in items), tag)); i = j; continue
        if not ln.strip():
            flush()
        else:
            para.append(ln.strip())
        i += 1
    flush()
    return "\n".join(out)


def results_block():
    rows = []
    for name, label in (("comparison.json", "as written"), ("comparison_warm1.0.json", "warm cubes 1.0"), ("comparison_warm1.1.json", "warm cubes 1.1")):
        p = os.path.join(HERE, "results", name)
        if not os.path.exists(p):
            continue
        r = json.load(open(p))["results"]
        for mode in ("baseline", "gated"):
            x = r[mode]
            rows.append("<tr><td>%s</td><td>%s</td><td>%.1f</td><td>%.4f</td><td>%.4f</td><td>%.3f</td><td>%d/%d</td></tr>" % (
                label, mode, x["rate_changes"]["mean"], x["stability_mean"]["mean"], x["stability_stdev"]["mean"],
                x["breach_fraction"]["mean"], x["terminal_latched_runs"], x["runs"]))
    s = json.load(open(os.path.join(HERE, "results", "summary_baseline_seed42.json")))
    single = ("Single run, source as written, seed %d: %d steps, modules 50.0 to %.1f, stability mean %.4f, "
              "%d convergence events (interval %s), mirror audit %d/%d mismatches." % (
                  s["seed"], s["steps_run"], s["final_modules"], s["stability_mean"], s["convergence_events"],
                  s["convergence_intervals"][0], s["audit"]["mismatches"], s["audit"]["checks"]))
    return ("<h2>Results summary</h2><p>%s</p><p>Means over 30 seeds (1000-1029), 180 steps each:</p>"
            "<table><thead><tr><th>regime</th><th>mode</th><th>rate changes/run</th><th>stability mean</th><th>stability sd</th>"
            "<th>breach fraction</th><th>Itandis latched runs</th></tr></thead><tbody>%s</tbody></table>"
            "<p>Raw files: <code>results/</code> in the repo (JSONL, CSV, JSON).</p>" % (html.escape(single), "".join(rows)))


CSS = """body{font:16px/1.55 system-ui,sans-serif;max-width:860px;margin:2rem auto;padding:0 1rem;color:#1b1b1f;background:#fafafa}
h1,h2,h3{line-height:1.25}h2{border-top:1px solid #ddd;padding-top:1.2rem;margin-top:2rem}
code{background:#eee;padding:.1em .3em;border-radius:3px;font-size:.92em}pre{background:#1e1e24;color:#eaeaea;padding:1rem;overflow:auto;border-radius:6px}
pre code{background:none;padding:0}table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem;display:block;overflow-x:auto}
th,td{border:1px solid #ccc;padding:.35rem .55rem;text-align:left}th{background:#eee}blockquote{border-left:4px solid #999;margin:1rem 0;padding:.2rem 1rem;color:#444;background:#f0f0f0}
nav a{margin-right:1rem}a{color:#0b5fbf}"""


def main():
    readme = open(os.path.join(HERE, "README.md")).read()
    analysis = open(os.path.join(HERE, "ANALYSIS.md")).read()
    body = ('<nav><a href="#readme">README</a><a href="#results">Results</a><a href="#analysis">Analysis</a>'
            '<a href="' + REPO_BLOB + 'source/PROVENANCE.md">Source provenance</a>'
            '<a href="' + REPO_BLOB.replace('/blob/main/', '') + '">Repository</a></nav>'
            '<section id="readme">%s</section><section id="results">%s</section><section id="analysis">%s</section>'
            % (md(readme), results_block(), md(analysis)))
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Sovereign Fractal 3-6-9</title><style>%s</style></head><body>%s'
            '<footer><p><small>Static page generated by build_site.py from README.md, ANALYSIS.md and results/.</small></p></footer>'
            '</body></html>' % (CSS, body))
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print("wrote index.html (%d bytes)" % len(page))


if __name__ == "__main__":
    main()
