#!/bin/sh
# Rebuild index.html from the slide part files.
# Edit slides_part1..5.html (or _head/_tail), then run: sh build.sh
cd "$(dirname "$0")"
cat _head.html \
    slides_part1.html \
    slides_part2.html \
    slides_part3.html \
    slides_part4.html \
    slides_part5.html \
    _tail.html > index.html
echo "built index.html ($(grep -c '<section' index.html) sections)"
