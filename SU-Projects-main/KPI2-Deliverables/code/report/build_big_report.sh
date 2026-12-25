#!/bin/bash
# Builds big_report.pdf (the long book) from big/*.md and the saved results. No experiment is started.
set -eu
cd "$(dirname "$0")"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
python3 big_figures.py > "$T/tables.md"
python3 - "$T" <<'PY'
import glob, re, sys
T, out = sys.argv[1], []
for f in sorted(glob.glob("big/*.md")):
    for l in open(f):
        if l.startswith("@@CODE"):
            _, path, lang, title = l.split(maxsplit=3)
            out += [f"\n## {title.strip()}: `{path.split('/')[-1]}` {{.unnumbered}}\n\n", f"~~~~ {{.{lang} .listing}}\n", open("../" + path).read().rstrip(), "\n~~~~\n"]
        elif l.startswith("@@TABLES"):
            out.append(re.sub(r"(?m)^(## .*)$", r"\1 {.unnumbered}", open(T + "/tables.md").read()))
        else:
            out.append(l)
    out.append("\n\n")
open(T + "/book.md", "w").write("".join(out))
PY
pandoc "$T/book.md" -f markdown -s --embed-resources --toc --toc-depth=2 --number-sections --css style.css --css big/big.css -M lang=en -t html5 -o "$T/book.html"
python3 - "$T/book.html" <<'PY'
import re, sys
p = sys.argv[1]; s = open(p).read()
toc = re.search(r'<nav id="TOC".*?</nav>', s, re.S).group(0)      # contents after the abbreviations: these start on page 1
s = s.replace(toc, "")
s = re.sub(r"<table.*?</table>", lambda m: m[0].replace("<table", '<table class="keep"', 1) if m[0].count("<tr") <= 16 else m[0], s, flags=re.S)  # small tables stay on one page
s = re.sub(r"<pre><code>(.*?)</code></pre>", lambda m: m[0].replace("<pre>", '<pre class="wide">', 1) if max(map(len, m[1].split("\n"))) > 88 else m[0], s, flags=re.S)  # long screen lines: smaller letters
i = s.index('id="how-to-read-this-book"'); i = max(s.rfind("<h1", 0, i), s.rfind("<section", 0, i))
open(p, "w").write(s[:i] + '<div id="toc-title">Contents</div>' + toc + s[i:])
PY
weasyprint -q -j 70 -D 130 "$T/book.html" ../../big_report.pdf
pdfinfo ../../big_report.pdf | grep -E 'Pages|File size'
