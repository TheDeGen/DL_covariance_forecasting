## Management Summary
- [ ] Line 90: Should be "this thesis, instead of this study", should be the case everywhere.
- [ ] Line 90: Phrase "and the QLIKE loss that penalises the variance under-prediction a minimum variance investor is most exposed to" can be simplified a little
- [ ] Line 90: Say that multiple benchmarks are used (since we use GARCH, 1/N, perfect and no forecast), no need to list them all though. Need to also say we test different portfolios as well.
- [ ] Line 91: Do not mention section 3.6.4
## Preface
- [ ] Specialisation is "Capital Markets and Data Science"
## Introduction
- [ ] Line 170: We still mention EWMA and RiskMetrics, but I think we do not use those anymore, so we should remove
- [ ] Line 176: No need to reference Section 2.2.1 here
- [ ] Line 178: rewrite the ad hoc sentence
- [ ] Line 180: No need to reference other sections yet
- [ ] Line 184: Should be three strands of literature (otherwise sounds like we only read 3 papers)
- [ ] Line 190: I prefer a single concise Research question, we can then expand on it a little in the paragraph after. This should also not include too many metrics like what F is, how many instruments we have. Generally speaking we're just looking at the effects of reordering through different lenses. Also no need to reference other sections here either
- [ ] Line 202-204: No need to reference other sections, appendix or tables yet
- [ ] Line 206: Remove any abbreviations like PSR_DSR and such for now, also again a mention of EWMA which we don't look at anymore, no sections need to be referred either
## Literature Review
- [ ] Section should start on a new page
- [ ] Line 226: Remove inline equations here, since we'll repeat them in the next section, keep it only in prose and findings
- [ ] Line 252: Section reference doesn't link to it
- [ ] Line 256: Did we define DCAW? Might be better to write it out, seems overly functionally complex
- [ ] Line 290: Not all section references are linked, fix it
- [ ] Line 292: The three strands of literature instead of just 3 literature
## Methodology
- [ ] Line 324: Shorten caption, does not need to reference every stage and subsection
- [ ] Line 332: we refference section only, no items (cross check across the rest of the thesis as well)
- [ ] Line 374: Shorten methodology by writing 32 instruments... 8 foreign exchange paire (instead of (8 USD pairs)
- [ ] Line 392: We should not reference results in this chapter, so don't link table 20 in Appendix yet, this should rather be in the empirical result section
- [ ] Line 501: Section 4.1.3 is not linked, also do not reference figures here yet
- [ ] Line 503: Some sections like 3.3.2 are not linked
- [ ] Line 521: only say AUDUSD, BWX, CADUSD, before going and so on (etc better)
- [ ] Line 525: Again no mentions of items within subsections
- [ ] Line 527: The table overflow (too wide), also double check the code again about what we did exactly, shorten last column also to just status btw
- [ ] Line 549: Equation sould be numbered check if it should be refferenced after as well
- [ ] Line 737: Equation sould be numbered check if it should be refferenced after as well
- [ ] Line 744: Equation should be numbered and it is also too wide and spills over the page
- [ ] Around line 784: For some reason the page number link to something in the bibliography because a refference is across a page
- [ ] Line 794 ff: there's some texttt referencing files or knobs in the code (like model.arch or cnn_lstm_attn) which should be converted to prose, no refferences to external code or tables or csvs (double check rest of thesis)
## Empirical results
GENERALLY SPEAKING: Do not repeat any number that are in tables, the reader will see it themselves, rather stay concise in your wording and analysing the results and what they show. At most you can refference 1-2 numbers by table if they are central to the core question.

- [ ] Line 1110: caption is too long and in the paragraph above we should also go into the eigenvalues staying flat fot 2021, 2023 and 2024, check figure to see for yourself
- [ ] Line 1163: I think this is better in the appendix, or need to extend the analysis in the text
- [ ] Line 1194: Caption is too long and refferences external csvs (no go)
- [ ] Line 1233: Caption too long, references external CSV and the table also is too wide and spills out the page
- [ ] Line 1250: Caption too long, references external CSV 
- [ ] Line 1260: This figure is best kept in appendix
- [ ] Line 1328: Caption too long and the table also is too wide and spills out the page

Using the same methodology above for the rest of the sections. Generally can be more concise and trust the reader more to read tables and figures himself. Again should use one wave per section