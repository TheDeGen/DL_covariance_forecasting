/* Per-slide generated visuals. Populated by slide authors: each entry
   is a function that draws into SVGs that already exist in the DOM.
   Runs once on load (all sections are in the document). */
(function () {
  if (window.deckSetup && Array.isArray(window.deckSetup)) {
    window.deckSetup.forEach(function (fn) {
      try { fn(); } catch (e) { console.error("deckSetup error:", e); }
    });
  }
})();
