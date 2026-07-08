/* Section: accuracy — EXTRA quiz bank (§4.2 Results: Forecast Accuracy)
 * Additional detailed items. Numbers reconciled against results-accuracy.js / theory-accuracy.js.
 * Reminder: lower is better for Frobenius (Frob2_L) and QLIKE throughout.
 */
window.STUDY.add({
  mcq: [
    {
      id: "accuracy-x-mcq-1",
      section: "accuracy",
      difficulty: "hard",
      question:
        "Older drafts cited the block-decomposition off-diagonal gains as roughly 28% (between-block) and 18% (within-block). Why are those figures retired?",
      options: [
        "They were computed on the wrong loss metric and should have used Frobenius",
        "They came from an older confounded comparison; the correct values are about 6.5% between-block and about 3% within-block",
        "They were correct but the sign was reversed, so they should read -28% and -18%",
        "They referred to the DCC benchmark, not the two orderings",
      ],
      correct: 1,
      explanation:
        "The 28%/18% numbers were confounded against a different (ablation) cell rather than the like-for-like fixed-label comparison, so they overstated the effect by roughly four-to-six fold. The defensible values are about 6.5% better on between-block (L_B 8.66e-10 vs 9.26e-10) and about 3% better on within-block (L_W 3.35e-9 vs 3.45e-9), with the diagonal essentially flat. Lower is better, so 'better' here means a smaller L cell. Always quote the small numbers at a defence; the big ones invite a question you cannot answer cleanly.",
    },
    {
      id: "accuracy-x-mcq-2",
      section: "accuracy",
      difficulty: "medium",
      question:
        "Which phrasing best captures the block-decomposition result without over-claiming?",
      options: [
        "Quasi-diagonal significantly improves off-diagonal forecasting at p < 0.05",
        "Quasi-diagonal is directionally consistent with the locality hypothesis on the off-diagonal channels, but not statistically significant",
        "Quasi-diagonal worsens every channel, contradicting the locality hypothesis",
        "The decomposition is uninformative because all three channels move randomly",
      ],
      correct: 1,
      explanation:
        "'Directionally consistent but not significant' is exactly the right register: the off-diagonal channels move the way the locality story predicts, yet the paired tests fail to reject (L_B p=0.57, L_W p=0.74, L_D p=0.80). It is not significant, so option A over-claims. It is not contradicted, so option C is wrong. And the signs are systematic rather than random, so option D understates it. The two clauses, consistent direction and failed significance, are both true at once and must be stated together.",
    },
    {
      id: "accuracy-x-mcq-3",
      section: "accuracy",
      difficulty: "hard",
      question:
        "In the block decomposition, which channel shows the largest relative improvement for quasi-diagonal, and is the diagonal channel changed?",
      options: [
        "Within-block is largest (about 6.5%); the diagonal improves by about 3%",
        "Between-block is largest (about 6.5%); the diagonal is essentially flat",
        "The diagonal is largest (about 6.5%); the off-diagonals are flat",
        "All three improve equally by about 6.5%",
      ],
      correct: 1,
      explanation:
        "Between-block (L_B) shows the largest relative gain at about 6.5% (8.66e-10 vs 9.26e-10), within-block (L_W) about 3% (3.35e-9 vs 3.45e-9), and the diagonal (L_D, own variance) is flat at 1.59e-8 vs 1.58e-8. This is precisely the fingerprint the locality hypothesis predicts: reordering helps cross-asset co-movements, not each instrument's own variance. Lower is better, so a smaller L cell is the improvement. None of these is significant, though.",
    },
    {
      id: "accuracy-x-mcq-4",
      section: "accuracy",
      difficulty: "medium",
      question:
        "DCC-GARCH(1,1) posts an aggregate QLIKE of 33.08. What does its fold 6 (COVID-2020) value reveal?",
      options: [
        "Fold 6 QLIKE is 33.08, identical to the mean, so the mean is stable",
        "Fold 6 QLIKE is 82.60, far above the 11-fold mean, so DCC's weakness is concentrated in the COVID stress fold",
        "Fold 6 QLIKE is near zero, meaning DCC excels in the crisis",
        "Fold 6 was excluded from DCC's mean to keep it comparable",
      ],
      correct: 1,
      explanation:
        "DCC's QLIKE spikes to 82.60 in fold 6 (COVID-2020), against its 11-fold mean of 33.08, so its poor aggregate score is dominated by that one stress period. This matters because the deep model's apparent QLIKE win over DCC (about 19 to 20 vs 33.08) is largely a COVID-fold effect: strip that fold and the gap narrows sharply. The honest claim is that the deep pipeline is more robust under regime shocks, not generally superior. Lower QLIKE is better, so 82.60 is a bad forecast.",
    },
    {
      id: "accuracy-x-mcq-5",
      section: "accuracy",
      difficulty: "hard",
      question:
        "With per-replication QLIKE standard deviations around 15 to 16 and an ordering gap around 0.3 to 1.0, what does the roughly 17:1 noise-to-signal ratio imply about n=33 replications?",
      options: [
        "33 replications is more than enough to resolve the gap",
        "33 replications cannot resolve so small a gap against this dispersion, so non-rejection is expected by construction",
        "The dispersion proves quasi-diagonal is significantly worse",
        "The ratio means the effect size is zero exactly",
      ],
      correct: 1,
      explanation:
        "When the standard deviation (about 15-16) is roughly seventeen times the effect being chased (a gap of about 0.3 to 1.0, mean about 0.96), 33 paired draws simply lack the resolution to separate signal from noise. Non-rejection is therefore the expected outcome by construction of the effect size, not a verdict that the effect is exactly zero (option D over-reads it) nor proof of harm (option C reverses the logic). This is why the result is framed as an unresolved null: a bound on a tiny effect, not a measured absence.",
    },
    {
      id: "accuracy-x-mcq-6",
      section: "accuracy",
      difficulty: "medium",
      question:
        "The per-fold qd-minus-acg QLIKE difference ranges from -1.69 (2019) to +6.35 (2022) with mean about +0.97. With the convention that positive means quasi-diagonal is worse, what does this pattern indicate?",
      options: [
        "Quasi-diagonal is worse in every fold without exception",
        "The sign flips across folds (qd better in 2019, worse in 2022), and on balance qd is very slightly worse, consistent with noise",
        "Quasi-diagonal is better on average since the mean is positive",
        "The 2022 fold proves quasi-diagonal is significantly worse",
      ],
      correct: 1,
      explanation:
        "A range from -1.69 to +6.35 means the sign flips fold to fold: quasi-diagonal is better in 2019 (negative) and worse in 2022 (the +6.35 outlier). The positive mean of about +0.97 says it is marginally worse on balance, with one bad fold doing much of the damage. A mean that small relative to a multi-unit spread is exactly the signature of run-to-run noise, not a stable effect. A single fold cannot establish significance, so option D over-reads it; and positive means worse, not better, so option C inverts the convention.",
    },
    {
      id: "accuracy-x-mcq-7",
      section: "accuracy",
      difficulty: "hard",
      question:
        "Among the three block-decomposition channels, which has the smallest (most borderline) p-value, and is it significant?",
      options: [
        "L_D (diagonal), p = 0.80, and it is significant",
        "L_B (between-block), p = 0.57, and it is not significant",
        "L_W (within-block), p = 0.74, and it is significant",
        "All three are significant at p < 0.05",
      ],
      correct: 1,
      explanation:
        "Of the three, the between-block channel L_B has the smallest p-value at 0.57 (t = -0.57), with L_W at 0.74 and L_D at 0.80 weaker still. Even L_B's 0.57 is far above any conventional 0.05 threshold, so none is significant. The ordering of p-values is itself informative: the channel the locality hypothesis most expects to move (between-block) is the one that comes closest, but 'closest' is still nowhere near rejection. So the decomposition is a mechanism description, not proof.",
    },
    {
      id: "accuracy-x-mcq-8",
      section: "accuracy",
      difficulty: "medium",
      question:
        "Which statement correctly contrasts the two paired aggregate tests?",
      options: [
        "QLIKE (t=1.80, p=0.081) is borderline; Frobenius (t=1.20, p=0.24) is clearly non-significant; neither rejects",
        "Both reject the null at p < 0.05",
        "Frobenius (p=0.24) is the borderline one; QLIKE (p=0.081) clearly rejects",
        "QLIKE rejects at p=0.081 because 0.081 is below 0.10",
      ],
      correct: 0,
      explanation:
        "QLIKE is the borderline result (t=1.80, p=0.081), sitting just above the conventional 0.05 line, while Frobenius (t=1.20, p=0.24) is comfortably non-significant; neither rejects equality. Option D is a classic trap: the conventional threshold is 0.05, not 0.10, so p=0.081 does not reject. Both point estimates favour the asset-class control (lower is better), but the tests leave the difference unresolved. Stating the threshold explicitly avoids the 'almost significant' overstep.",
    },
    {
      id: "accuracy-x-mcq-9",
      section: "accuracy",
      difficulty: "hard",
      question:
        "A committee member asks: 'If quasi-diagonal helps the off-diagonals by a few percent in the decomposition, why does it lose on aggregate QLIKE?' What is the best answer?",
      options: [
        "The decomposition and aggregate measures use opposite better-directions",
        "The off-diagonal channels are tiny in absolute terms (L_W ~3.3e-9, L_B ~8.7e-10) relative to the diagonal (~1.6e-8), so small relative off-diagonal gains barely move the total, and all differences sit inside the noise anyway",
        "The aggregate QLIKE excludes the off-diagonal blocks entirely",
        "The decomposition was run on different folds than the aggregate",
      ],
      correct: 1,
      explanation:
        "The diagonal channel (L_D about 1.6e-8) dominates the magnitude, while the off-diagonal channels are an order of magnitude or more smaller (L_W about 3.3e-9, L_B about 8.7e-10), so even a 6.5% gain on between-block is a negligible contribution to total error. On top of that, every channel difference is statistically insignificant, so there is no robust aggregate gain to expect. Both measures share the same 'lower is better' direction, so option A is false. The aggregate includes all blocks, so option C is false too.",
    },
  ],

  kprim: [
    {
      id: "accuracy-x-kp-1",
      section: "accuracy",
      difficulty: "hard",
      stem: "Consider the retired 28%/18% off-diagonal figures versus the corrected block-decomposition numbers (lower L is better).",
      statements: [
        {
          text: "The corrected between-block improvement is about 6.5%, not 28%.",
          isTrue: true,
        },
        {
          text: "The corrected within-block improvement is about 3%, not 18%.",
          isTrue: true,
        },
        {
          text: "The 28%/18% figures were correct but simply rounded differently.",
          isTrue: false,
        },
        {
          text: "Even with the corrected figures, the between-block edge is statistically significant (L_B p=0.57).",
          isTrue: false,
        },
      ],
      explanation:
        "The corrected, like-for-like values are about 6.5% (between-block) and about 3% (within-block); the 28%/18% numbers came from an older confounded comparison against a different cell and have been retired, so they were not merely rounded. A p-value of 0.57 is far above 0.05, so the between-block edge is not significant. The honest summary: small, directionally consistent off-diagonal gains that stay inside the noise.",
    },
    {
      id: "accuracy-x-kp-2",
      section: "accuracy",
      difficulty: "medium",
      stem: "Consider per-fold behaviour and the DCC benchmark (lower QLIKE is better).",
      statements: [
        {
          text: "The qd-minus-acg QLIKE difference ranges from -1.69 (2019) to +6.35 (2022), mean about +0.97.",
          isTrue: true,
        },
        {
          text: "DCC's fold 6 (COVID-2020) QLIKE is 82.60, far above its 11-fold mean of 33.08.",
          isTrue: true,
        },
        {
          text: "The qd-minus-acg difference is positive (qd worse) in every single fold.",
          isTrue: false,
        },
        {
          text: "The deep model's QLIKE advantage over DCC is uniform across all folds.",
          isTrue: false,
        },
      ],
      explanation:
        "The qd-minus-acg gap flips sign across folds (negative in 2019, the +6.35 outlier in 2022) with a small positive mean of about +0.97, so it is not positive in every fold. DCC's 82.60 in fold 6 dwarfs its 33.08 mean, which is why the deep model's win over DCC is concentrated in the COVID stress fold rather than uniform. Both facts point to effects driven by specific folds, not stable general patterns.",
    },
    {
      id: "accuracy-x-kp-3",
      section: "accuracy",
      difficulty: "hard",
      stem: "Characterise the statistical status of the accuracy findings (lower is better for all losses).",
      statements: [
        {
          text: "The aggregate QLIKE test is borderline (t=1.80, p=0.081) but does not reject at the 0.05 threshold.",
          isTrue: true,
        },
        {
          text: "The noise-to-signal ratio on QLIKE is roughly 17:1, so non-rejection is expected given the effect size.",
          isTrue: true,
        },
        {
          text: "Because p=0.081 is below 0.10, the QLIKE difference is statistically significant.",
          isTrue: false,
        },
        {
          text: "The block channels are best described as directionally consistent with locality yet not significant (L_B p=0.57, L_W p=0.74, L_D p=0.80).",
          isTrue: true,
        },
      ],
      explanation:
        "The QLIKE test is borderline but non-rejecting against the 0.05 threshold, and a roughly 17:1 noise-to-signal ratio (SD about 15-16 vs gap about 0.96) makes that non-rejection unsurprising. Using a 0.10 threshold to claim significance is a trap; the conventional line is 0.05, so p=0.081 does not reject. The block channels move in the predicted locality direction yet none separates from noise (smallest p-value is L_B at 0.57), so 'directionally consistent but not significant' is the correct, defensible reading.",
    },
  ],
});
