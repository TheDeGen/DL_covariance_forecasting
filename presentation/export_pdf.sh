#!/bin/sh
# Export the deck to thesis_presentation.pdf: one page per slide, fragments in
# their final state, no speaker notes.
#
# Primary path: reveal's print-pdf mode in one browser pass (vector text, all
# pages share one layout). This intermittently prints a single blank page when
# the user's own Brave instance holds the default profile, so the page count is
# verified and, if it stays wrong, the script falls back to per-slide
# screenshots assembled with Pillow (raster, but has never failed to render).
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

# ---- primary: print-pdf, verified page count ----
tries=0
while [ "$tries" -lt 3 ]; do
  "$BROWSER" --headless --disable-gpu --hide-scrollbars \
    --virtual-time-budget=20000 --no-pdf-header-footer \
    --print-to-pdf="$(pwd)/thesis_presentation.pdf" \
    "file://$(pwd)/index.html?print-pdf&fragments=false&clean" 2>/dev/null
  PAGES=$(pdfinfo thesis_presentation.pdf 2>/dev/null | awk '/^Pages/ {print $2}')
  if [ "$PAGES" = "$N" ]; then
    echo "wrote thesis_presentation.pdf ($PAGES pages, print-pdf)"
    exit 0
  fi
  tries=$((tries + 1))
  sleep 2
done

# ---- fallback: per-slide screenshots ----
echo "print-pdf unstable (got ${PAGES:-?}/$N pages); falling back to screenshots..."
TMP=$(mktemp -d)
i=0
while [ "$i" -lt "$N" ]; do
  OUT="$TMP/$(printf 'slide_%03d' "$i").png"
  t=0
  while [ "$t" -lt 3 ]; do
    "$BROWSER" --headless --disable-gpu --hide-scrollbars \
      --force-device-scale-factor=2 --window-size=1280,720 \
      --screenshot="$OUT" \
      "file://$(pwd)/index.html?fragments=false&controls=false&progress=false&margin=0&clean#/$i" 2>/dev/null
    W=$(sips -g pixelWidth "$OUT" 2>/dev/null | awk '/pixelWidth/ {print $2}')
    [ "$W" = "2560" ] && break
    t=$((t + 1))
  done
  i=$((i + 1))
done

python3 - "$TMP" <<'EOF'
import glob, sys
from PIL import Image
files = sorted(glob.glob(sys.argv[1] + "/slide_*.png"))
pages = [Image.open(f).convert("RGB") for f in files]
target = max(p.size for p in pages)
pages = [p if p.size == target else p.resize(target, Image.LANCZOS) for p in pages]
pages[0].save("thesis_presentation.pdf", save_all=True,
              append_images=pages[1:], resolution=200.0)
print(f"wrote thesis_presentation.pdf ({len(pages)} pages, screenshots)")
EOF

rm -rf "$TMP"
