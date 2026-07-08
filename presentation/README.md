# Thesis presentation (reveal.js)

Animated defence deck built from `outline.md` (the benchmark document: running order, cue cards, on-screen intents). Five chapters: 01 The Problem, 02 Literature Review, 03 Methodology (build and test), 04 The Results, 05 Conclusion; each opens with a divider (the only chapter-navigation device, since content slides carry no numbered kicker), plus an appendix divider and 28 appendix backup slides. 31 main sections, ~18:35 of cue targets, ~15-16 minutes spoken.

## Viewing

Open `index.html` directly in a browser, or serve the folder (needed for some browsers' local-file policies):

```
cd presentation
python3 -m http.server 8421
# then open http://127.0.0.1:8421/index.html
```

- **Arrow keys / space**: advance fragments and slides.
- **S**: speaker view. Notes are cue cards for free speaking, not scripts: a bold cue line with the target timing (e.g. "~45s · Covariance 101"), then short keyword bullets with the load-bearing terms and numbers bolded. Advance markers are embedded at the exact press moments: orange **&#9654;** = press to reveal the next build on this slide, blue **&#9654;&#9654;** = press to move to the next slide. Marker counts match each slide's fragment count exactly.
- **F** or the corner button (top-right): fullscreen.
- **ESC / O**: slide overview grid.
- **Appendix**: slides after the "Thank you" slide; jump there during Q&A via the overview (ESC) or by pressing `G` and typing a slide number.

## PDF export (no speaker notes)

```
sh export_pdf.sh
```

Writes `thesis_presentation.pdf`: one page per slide, fragments in their final state, no speaker notes, no on-screen controls. Requires Brave or Chrome plus Python with Pillow. Fallback without those: open `index.html?print-pdf` in Chrome and print to PDF (landscape, no margins, background graphics on).

## Editing

`index.html` is generated. Edit the source parts, then rebuild:

- `_head.html` / `_tail.html`: page shell and Reveal config
- `slides_part1.html`: slides 1-12 (front matter, chapter 01 The Problem, chapter 02 Literature Review)
- `slides_part2.html`: slides 13-18 (chapter 03 Methodology, the machine: experiment intro, data, walk-forward protocol, ordering, pipeline with CNN + temporal stages folded in)
- `slides_part3.html`: slides 19-21 (chapter 03 Methodology, the rig: portfolios, target&loss, the prediction)
- `slides_part4.html`: slides 22-31 (chapter 04 The Results: tie + executed benchmark, trace, ladder, benchmarks, envelope; chapter 05 Conclusion: takeaways, limitations, thank-you with the closing statement)
- `slides_part5.html`: appendix A-1 to A-28

Section `id` attributes are historical and stable (e.g. the data slide keeps `id="slide-16"` although it is displayed as slide 15); new slides use semantic ids (`slide-question`, `slide-channels`, `slide-losses`, `slide-dccacc`, `slide-bench`, `slide-div01`..`slide-div06`). Displayed numbers come from reveal's slide counter; `outline.md`'s inventory table maps display numbers to ids. Content slides carry numbered chapter kickers ("01 · THE PROBLEM"); divider slides use the `.divider` class.
- `deck.css`: design system (colours, layout classes)
- `deck.js`: seeded generators for the correlation-heatmap visuals

```
sh build.sh
```

## Assets

- `lib/reveal/`: reveal.js 5.1.0 (local, works offline)
- `figures/*.png`: thesis figures converted from `writing/figures/*.pdf` at 150 dpi
  (regenerate: `pdftoppm -png -r 150 -singlefile <src>.pdf figures/<name>`)

## Design notes

- Series colours are fixed: quasi-diagonal blue `#2a78d6`, asset-class-grouped aqua `#1baf7a`, 1/N yellow `#eda100`, DCC violet `#4a3aa7`. Orange `#eb6834` is reserved for the projection-bottleneck funnel (slide 18), the ordering switch (slide 14) and the "this thesis" gap/prediction markers.
- Layout devices from the six-chapter redesign live in `deck.css`: `.divider` (chapter dividers), `.numgrid`/`.numcard` (big one-number callout cards), `.hook` (the one-sentence Question slide), `.mono-num` (monospace value labels).
- Palette validated with the dataviz six-checks script (CVD-safe ordering; aqua/yellow rely on direct labels, which every chart carries).
- Timing: the cue targets sum to ~20:30; spoken freely from the keyword bullets this lands near 17-18 minutes.
- Slide layout: `deck.css` pins the title block (kicker + head + lens tag) at a fixed height and vertically centres the body in the remaining space; full-bleed slides (title, dividers, hook, thank-you) centre as a whole.
- Appendix template: figure + reading bullets + a Q/A box carrying both the anticipated question and the one-line answer.
