#!/bin/bash
# Builds the three PDF files from the .md files   (apt install pandoc weasyprint fonts-dejavu)
set -eu
cd "$(dirname "$0")"
build() { # source, PDF
  pandoc "$1" -s --embed-resources --css style.css -M lang=en -t html5 -o /tmp/kpi2-report.html
  weasyprint -q /tmp/kpi2-report.html "../../$2"
  rm /tmp/kpi2-report.html
  echo "$2: $(pdfinfo "../../$2" | awk '/Pages/{print $2}') pages"
}
build report.md report.pdf
build report_simple.md report_simple.pdf
build guide.md guide/how_to_understand.pdf
