## Introduction 
- Add a "Structure of the Thesis" paragraph. It should tells the reader exactly what each chapter covers. This is a standard expectation.
- Reduce Introduction-Literature Review overlap. The intro already discusses Fang (2021), Reis (2026), Markowitz, GARCH, Ledoit-Wolf in technical detail. Grob keeps his intro at the motivational level and saves details for the lit review. Consider trimming your 1.1 subsections to high-level motivation and deferring technical discussion.

  ## Literature Review
- Add a synthesis paragraph at the end of each subsection. It should ends with a clear gap statement. Our review sometimes reads as paper-by-paper summaries rather than synthesized thematic arguments. Section 2.2.8 (Architectural Comparison and Summary) is a good model --replicate this pattern for each pillar.
- Consider whether 92 references is necessary. Quality and strategic placement matter more than count. Make sure every citation earns its place.

  ## Methodology
- Consolidate the ablation space. Our methodology promises an enormous number of configurations (window lengths, temporal depths, forecast horizons, loss functions, kernel sizes, etc.). The TODO at line 646 rightly flags this. Grob runs 77 regressions across a clear 33-market x 4-classification grid. Define your experimental grid explicitly and make it tractable.
  - Add figures. This is our biggest gap. We need at minimum:
	  - A proper architecture diagram
	  - A before/after quasi-diagonalisation matrix heatmap
	  - A sample dendrogram
	  - A walk-forward timeline visualization
- Since we don't have the full data yet, placeholders are fine
- Trim over-justification. Our four-paragraph defense of frozen clustering could be one paragraph. Trust the reader's competence more.