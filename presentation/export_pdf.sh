#!/bin/sh
# Export the deck to thesis_presentation.pdf via reveal's print-pdf mode:
# one page per slide, fragments in their final state, vector text, no
# speaker notes. A single page load lays out every slide in one pass, so
# all pages share the same scale (the old per-slide screenshot approach
# rendered occasional pages at a different zoom).
cd "$(dirname "$0")"

BROWSER="/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"
if [ ! -x "$BROWSER" ]; then
  BROWSER="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
fi
if [ ! -x "$BROWSER" ]; then
  echo "No Chromium-based browser found. Open index.html?print-pdf in Chrome and print to PDF (landscape, no margins, background graphics on)." >&2
  exit 1
fi

N=$(grep -c '<section id="' index.html)
tries=0
while [ "$tries" -lt 5 ]; do
  # note: a fresh --user-data-dir makes headless Brave hang; the default
  # profile occasionally prints before reveal finishes its print layout,
  # hence the page-count retry loop
  "$BROWSER" --headless --disable-gpu --hide-scrollbars \
    --virtual-time-budget=20000 --no-pdf-header-footer \
    --print-to-pdf="$(pwd)/thesis_presentation.pdf" \
    "file://$(pwd)/index.html?print-pdf&fragments=false&clean" 2>/dev/null
  PAGES=$(pdfinfo thesis_presentation.pdf 2>/dev/null | awk '/^Pages/ {print $2}')
  [ "$PAGES" = "$N" ] && break
  tries=$((tries + 1))
  sleep 2
done
echo "wrote thesis_presentation.pdf (${PAGES:-?} pages, expected $N)"
