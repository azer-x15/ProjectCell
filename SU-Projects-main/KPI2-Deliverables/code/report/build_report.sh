#!/bin/bash
# report.md -> report.pdf   (apt install pandoc weasyprint fonts-dejavu)
set -eu
cd "$(dirname "$0")"
pandoc report.md -s --embed-resources --css style.css -M lang=en -t html5 -o /tmp/kpi2-report.html
weasyprint -q /tmp/kpi2-report.html ../../report.pdf
rm /tmp/kpi2-report.html
pdfinfo ../../report.pdf | grep Pages
