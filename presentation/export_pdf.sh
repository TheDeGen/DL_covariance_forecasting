#!/bin/sh
# Export the deck to thesis_presentation.pdf: no speaker notes, fragments
# shown in their final state, one page per slide. Renders each slide
# headlessly at 2x and assembles the pages with Pillow.
cd "$(dirname "$0")"

BROWSER="/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"
if [ ! -x "$BROWSER" ]; then
  BROWSER="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
fi
if [ ! -x "$BROWSER" ]; then
  echo "No Chromium-based browser found. Open index.html?print-pdf in Chrome and print to PDF (landscape, no margins)." >&2
  exit 1
fi

N=$(grep -c '<section id="' index.html)
TMP=$(mktemp -d)
echo "rendering $N slides..."

i=0
while [ "$i" -lt "$N" ]; do
  "$BROWSER" --headless --disable-gpu --hide-scrollbars \
    --force-device-scale-factor=2 --window-size=1280,720 \
    --screenshot="$TMP/$(printf 'slide_%03d' "$i").png" \
    "file://$(pwd)/index.html?fragments=false&controls=false&progress=false&clean#/$i" 2>/dev/null
  i=$((i + 1))
done

python3 - "$TMP" <<'EOF'
import glob, sys
from PIL import Image
files = sorted(glob.glob(sys.argv[1] + "/slide_*.png"))
pages = [Image.open(f).convert("RGB") for f in files]
pages[0].save("thesis_presentation.pdf", save_all=True,
              append_images=pages[1:], resolution=200.0)
print(f"wrote thesis_presentation.pdf ({len(pages)} pages)")
EOF

rm -rf "$TMP"
