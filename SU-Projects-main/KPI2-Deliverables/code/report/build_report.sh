#!/bin/bash
# Builds the PDF files, in English and in French, from the .md files   (apt install pandoc weasyprint fonts-dejavu)
set -eu
cd "$(dirname "$0")"
build() { # source, PDF, language
  # French: no line break before : ; ? ! % and inside « »
  if [ "$3" = fr ]; then sed -E 's/ ([:;?!%»])/\xc2\xa0\1/g; s/« /«\xc2\xa0/g' "$1"; else cat "$1"; fi |
  pandoc -f markdown -s --embed-resources --css style.css -M lang="$3" -t html5 -o /tmp/kpi2-report.html
  weasyprint -q /tmp/kpi2-report.html "../../$2"
  rm /tmp/kpi2-report.html
  echo "$2: $(pdfinfo "../../$2" | awk '/Pages/{print $2}') pages"
}
build report.md report.pdf en
build report_simple.md report_simple.pdf en
build guide.md guide/how_to_understand.pdf en
build report_simple_fr.md report_simple_fr.pdf fr
build guide_fr.md guide/comment_comprendre_fr.pdf fr
