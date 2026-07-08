/*
 * Global content registry for the thesis defense study app.
 *
 * Every data/*.js file loaded after this one calls window.STUDY.add({...})
 * to register flashcards / MCQ / KPRIM / defense items. Loading via <script>
 * tags (not fetch) keeps the app working from file:// with no build step.
 *
 * Schemas
 * -------
 * theory:    { id, section, title, estMinutes?, blocks:[ {type, ...} ] }
 *              block types: {type:"p",text} {type:"h",text} {type:"list",items:[]}
 *              {type:"key",text} {type:"analogy",text} {type:"formula",tex,text}
 *              {type:"note",text} {type:"table",headers:[],rows:[[]]}
 * flashcard: { id, section, term, definition, why }
 * mcq:       { id, section, difficulty, question, options:[4], correct:idx, explanation }
 * kprim:     { id, section, difficulty, stem, statements:[4×{text,isTrue}], explanation }
 * defense:   { id, section, question, modelAnswer, trap? }
 *
 * Sections (canonical keys + labels) are declared here so the dashboard can
 * render tiles even before every data file is authored.
 */
(function () {
  const SECTIONS = [
    { key: "intro", label: "Introduction & Research Question", order: 1 },
    { key: "concepts", label: "Key Concepts & Terms", order: 2 },
    { key: "pipeline", label: "Methodology: HQD & Pipeline", order: 3 },
    { key: "data", label: "Methodology: Data & Design", order: 4 },
    { key: "accuracy", label: "Results: Forecast Accuracy", order: 5 },
    { key: "portfolio", label: "Results: Portfolio Performance", order: 6 },
    { key: "diagnostics", label: "Results: Diagnostics & Appendices", order: 7 },
    { key: "statistics", label: "Statistics & Significance", order: 8 },
    { key: "limitations", label: "Limitations & Future Work", order: 9 },
    { key: "defense", label: "Defense Q&A Simulator", order: 10 },
  ];

  const store = {
    sections: SECTIONS,
    theory: [],
    flashcards: [],
    mcq: [],
    kprim: [],
    defense: [],
    _ids: new Set(),
    sectionLabel(key) {
      const s = SECTIONS.find((x) => x.key === key);
      return s ? s.label : key;
    },
    theoryForSection(key) {
      return this.theory.filter((t) => t.section === key);
    },
    add(payload) {
      if (!payload) return;
      ["theory", "flashcards", "mcq", "kprim", "defense"].forEach((bucket) => {
        const items = payload[bucket];
        if (!Array.isArray(items)) return;
        items.forEach((item) => {
          if (!item || !item.id) {
            console.warn("[STUDY] item missing id, skipped", item);
            return;
          }
          if (this._ids.has(item.id)) {
            console.warn("[STUDY] duplicate id skipped:", item.id);
            return;
          }
          this._ids.add(item.id);
          this[bucket].push(item);
        });
      });
    },
    totalQuizItems() {
      return this.mcq.length + this.kprim.length;
    },
    allCount() {
      return (
        this.flashcards.length +
        this.mcq.length +
        this.kprim.length +
        this.defense.length
      );
    },
  };

  window.STUDY = store;
})();
