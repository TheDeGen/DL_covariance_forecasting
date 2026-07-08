/* =========================================================================
 * Thesis Defense Trainer — engine
 * Vanilla JS, no build. Reads content from window.STUDY (registered by data/*.js).
 * Persists progress to localStorage.
 * ========================================================================= */
(function () {
  "use strict";

  const STUDY = window.STUDY;
  const app = document.getElementById("app");
  const LS_KEY = "hqd_defense_progress_v1";

  /* ----------------------------- persistence ---------------------------- */
  // progress[itemId] = { box: 0..4, seen, correct, wrong, lastResult }
  let progress = loadProgress();

  function loadProgress() {
    try {
      return JSON.parse(localStorage.getItem(LS_KEY)) || {};
    } catch (e) {
      return {};
    }
  }
  function saveProgress() {
    try {
      localStorage.setItem(LS_KEY, JSON.stringify(progress));
    } catch (e) {
      /* storage may be unavailable on file:// in rare cases */
    }
  }
  function rec(id) {
    if (!progress[id])
      progress[id] = { box: 0, seen: 0, correct: 0, wrong: 0, lastResult: null };
    return progress[id];
  }
  // result: "correct" | "partial" | "wrong"
  function record(id, result) {
    const r = rec(id);
    r.seen++;
    r.lastResult = result;
    if (result === "correct") {
      r.correct++;
      r.box = Math.min(4, r.box + 1);
    } else if (result === "partial") {
      r.correct += 0.5;
      r.box = Math.max(0, Math.min(4, r.box)); // hold
    } else {
      r.wrong++;
      r.box = 0;
    }
    saveProgress();
  }

  /* ------------------------------- helpers ------------------------------ */
  function el(tag, attrs, children) {
    const e = document.createElement(tag);
    if (attrs)
      Object.keys(attrs).forEach((k) => {
        if (k === "class") e.className = attrs[k];
        else if (k === "html") e.innerHTML = attrs[k];
        else if (k.startsWith("on") && typeof attrs[k] === "function")
          e.addEventListener(k.slice(2), attrs[k]);
        else if (attrs[k] != null) e.setAttribute(k, attrs[k]);
      });
    if (children != null) {
      (Array.isArray(children) ? children : [children]).forEach((c) => {
        if (c == null) return;
        e.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
      });
    }
    return e;
  }
  function clear() {
    app.innerHTML = "";
  }
  function shuffle(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }
  function diffPill(d) {
    if (!d) return null;
    return el("span", { class: "pill diff-" + d }, d);
  }

  function quizItemsForSection(key) {
    const m = STUDY.mcq.filter((x) => x.section === key);
    const k = STUDY.kprim.filter((x) => x.section === key);
    return [].concat(m.map(tagType("mcq")), k.map(tagType("kprim")));
  }
  function tagType(t) {
    return (x) => Object.assign({ _type: t }, x);
  }
  function allQuizItems() {
    return [].concat(
      STUDY.mcq.map(tagType("mcq")),
      STUDY.kprim.map(tagType("kprim"))
    );
  }

  function sectionMastery(key) {
    // fraction of this section's items in box >= 3 (well learned)
    const ids = []
      .concat(
        quizItemsForSection(key).map((x) => x.id),
        STUDY.flashcards.filter((f) => f.section === key).map((f) => f.id)
      );
    if (!ids.length) return { pct: 0, total: 0, learned: 0 };
    let learned = 0;
    ids.forEach((id) => {
      if (progress[id] && progress[id].lastResult === "correct") learned++;
    });
    return { pct: Math.round((learned / ids.length) * 100), total: ids.length, learned };
  }

  /* ------------------------------- routing ------------------------------ */
  let current = { view: "home" };
  function nav(view, opts) {
    current = Object.assign({ view: view }, opts || {});
    document.querySelectorAll(".topnav button").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-nav") === view);
    });
    render();
    window.scrollTo(0, 0);
  }
  document.querySelectorAll("[data-nav]").forEach((b) => {
    b.addEventListener("click", () => nav(b.getAttribute("data-nav")));
  });

  // Typeset any LaTeX in the freshly rendered view. MathJax loads async and
  // its bundle is vendored locally, so retry briefly until it is ready.
  let _mjTries = 0;
  function typesetMath() {
    if (window.MathJax && window.MathJax.typesetPromise) {
      _mjTries = 0;
      window.MathJax.typesetClear && window.MathJax.typesetClear([app]);
      window.MathJax.typesetPromise([app]).catch(function () {});
    } else if (_mjTries < 50) {
      _mjTries++;
      setTimeout(typesetMath, 150);
    }
  }

  function render() {
    clear();
    renderView();
    typesetMath();
  }

  function renderView() {
    switch (current.view) {
      case "home":
        return renderHome();
      case "theory":
        return renderTheorySelect();
      case "theoryread":
        return renderTheory(current.sectionKey);
      case "flashcards":
        return renderFlashSelect();
      case "flashrun":
        return renderFlashcards(current.items, current.label);
      case "quiz":
        return renderQuizSelect();
      case "quizrun":
        return renderQuiz(current.items, current.label);
      case "defense":
        return renderDefense();
      case "progress":
        return renderProgress();
      default:
        return renderHome();
    }
  }

  /* ------------------------------- HOME --------------------------------- */
  function renderHome() {
    const total = STUDY.allCount();
    const overall = (function () {
      let learned = 0,
        n = 0;
      STUDY.sections.forEach((s) => {
        const m = sectionMastery(s.key);
        learned += m.learned;
        n += m.total;
      });
      return n ? Math.round((learned / n) * 100) : 0;
    })();

    app.appendChild(
      el("div", { class: "hero" }, [
        el("h1", null, "Defense Trainer"),
        el(
          "p",
          { class: "subtitle" },
          "Hierarchical Quasi-Diagonalisation for Deep Covariance Forecasting — drill the core concepts, then test recall until it is automatic."
        ),
        el("div", { class: "stats-row" }, [
          stat(STUDY.theory.length, "Theory lessons"),
          stat(STUDY.flashcards.length, "Flashcards"),
          stat(STUDY.totalQuizItems(), "Quiz items"),
          stat(STUDY.defense.length, "Defense Qs"),
          stat(overall + "%", "Mastery"),
        ]),
      ])
    );

    const modes = [
      ["📖", "Theory", "Plain-language lessons. Start here.", () => nav("theory")],
      ["🃏", "Flashcards", "Flip concept cards, rate your recall.", () => nav("flashcards")],
      ["✅", "Quiz", "MCQ + KPRIM with instant feedback.", () => nav("quiz")],
      ["🎓", "Defense Sim", "Open examiner questions + model answers.", () => nav("defense")],
      ["📈", "Progress", "Mastery, weak spots, spaced repetition.", () => nav("progress")],
    ];
    const grid = el("div", { class: "mode-cards" });
    modes.forEach(([icon, title, desc, fn]) => {
      grid.appendChild(
        el("button", { class: "mode-card", type: "button", onclick: fn }, [
          el("div", { class: "mc-icon" }, icon),
          el("div", { class: "mc-title" }, title),
          el("div", { class: "mc-desc" }, desc),
        ])
      );
    });
    app.appendChild(grid);

    // weak-spot shortcut
    const weak = weakItems();
    if (weak.length) {
      app.appendChild(
        el("div", { class: "btn-row" }, [
          el(
            "button",
            {
              class: "btn primary",
              type: "button",
              onclick: () =>
                nav("quizrun", { items: weak.slice(0, 20), label: "Weak spots" }),
            },
            "⚡ Study " + Math.min(20, weak.length) + " weak spots"
          ),
        ])
      );
    }

    app.appendChild(el("h2", null, "Sections"));
    const sg = el("div", { class: "section-grid" });
    STUDY.sections
      .slice()
      .sort((a, b) => a.order - b.order)
      .forEach((s) => {
        const m = sectionMastery(s.key);
        const qn = quizItemsForSection(s.key).length;
        const fn = STUDY.flashcards.filter((f) => f.section === s.key).length;
        sg.appendChild(
          el(
            "button",
            {
              class: "section-tile",
              type: "button",
              onclick: () => openSection(s.key, s.label),
            },
            [
              el("div", { class: "st-top" }, [
                el("span", { class: "st-name" }, s.label),
              ]),
              el(
                "div",
                { class: "st-count" },
                fn + " cards · " + qn + " quiz"
              ),
              el("div", { class: "mastery-bar" }, [
                el("span", { style: "width:" + m.pct + "%" }),
              ]),
              el("div", { class: "mastery-label" }, m.pct + "% mastered"),
            ]
          )
        );
      });
    app.appendChild(sg);
  }
  function stat(num, lbl) {
    return el("div", { class: "stat" }, [
      el("span", { class: "num" }, String(num)),
      el("span", { class: "lbl" }, lbl),
    ]);
  }

  function openSection(key, label) {
    // small chooser: flashcards or quiz for this section
    clear();
    app.appendChild(el("h1", null, label));
    app.appendChild(
      el("p", { class: "subtitle" }, "Choose how to study this section.")
    );
    const fcards = STUDY.flashcards.filter((f) => f.section === key);
    const qitems = quizItemsForSection(key);
    const hasTheory = STUDY.theoryForSection(key).length > 0;
    app.appendChild(
      el("div", { class: "btn-row" }, [
        hasTheory
          ? el(
              "button",
              {
                class: "btn primary",
                type: "button",
                onclick: () => nav("theoryread", { sectionKey: key }),
              },
              "📖 Read Theory"
            )
          : null,
        el(
          "button",
          {
            class: "btn primary",
            type: "button",
            disabled: fcards.length ? null : "true",
            onclick: () =>
              nav("flashrun", { items: shuffle(fcards), label: label }),
          },
          "🃏 Flashcards (" + fcards.length + ")"
        ),
        el(
          "button",
          {
            class: "btn primary",
            type: "button",
            disabled: qitems.length ? null : "true",
            onclick: () =>
              nav("quizrun", { items: shuffle(qitems), label: label }),
          },
          "✅ Quiz (" + qitems.length + ")"
        ),
        el(
          "button",
          { class: "btn ghost", type: "button", onclick: () => nav("home") },
          "← Back"
        ),
      ])
    );
  }

  /* ------------------------------ THEORY -------------------------------- */
  function renderTheorySelect() {
    app.appendChild(el("h1", null, "Theory"));
    app.appendChild(
      el(
        "p",
        { class: "subtitle" },
        "Plain-language lessons that build the intuition before you test it. Read a section, then hit its flashcards and quiz."
      )
    );
    const ordered = STUDY.sections.slice().sort((a, b) => a.order - b.order);
    const grid = el("div", { class: "section-grid" });
    ordered.forEach((s) => {
      const lessons = STUDY.theoryForSection(s.key);
      if (!lessons.length) return;
      const read = lessons.every((l) => progress[l.id] && progress[l.id].seen);
      const mins = lessons.reduce((a, l) => a + (l.estMinutes || 0), 0);
      grid.appendChild(
        el(
          "button",
          {
            class: "section-tile",
            type: "button",
            onclick: () => nav("theoryread", { sectionKey: s.key }),
          },
          [
            el("div", { class: "st-top" }, [
              el("span", { class: "st-name" }, s.label),
              read ? el("span", { class: "st-count" }, "✓ read") : null,
            ]),
            el(
              "div",
              { class: "st-count" },
              lessons[0].title + (mins ? " · ~" + mins + " min" : "")
            ),
          ]
        )
      );
    });
    app.appendChild(grid);
  }

  function renderTheory(sectionKey) {
    const lessons = STUDY.theoryForSection(sectionKey);
    if (!lessons.length) {
      app.appendChild(el("div", { class: "empty" }, "No theory for this section yet."));
      return backBtn("theory");
    }
    const ordered = STUDY.sections.slice().sort((a, b) => a.order - b.order);
    const idx = ordered.findIndex((s) => s.key === sectionKey);

    // breadcrumb / nav
    app.appendChild(
      el("div", { class: "btn-row" }, [
        el("button", { class: "btn ghost small", type: "button", onclick: () => nav("theory") }, "← All theory"),
      ])
    );

    lessons.forEach((lesson) => {
      const wrap = el("article", { class: "theory" });
      wrap.appendChild(el("h1", { class: "theory-title" }, lesson.title));
      if (lesson.estMinutes)
        wrap.appendChild(
          el("p", { class: "subtitle" }, "~" + lesson.estMinutes + " min read · " + STUDY.sectionLabel(sectionKey))
        );
      renderTheoryBlocks(wrap, lesson.blocks || []);
      app.appendChild(wrap);
      // mark read
      const r = rec(lesson.id);
      if (!r.seen) r.seen = 1;
      r.box = Math.max(r.box, 1);
    });
    saveProgress();

    // jump to study + next/prev section
    const actions = el("div", { class: "btn-row", style: "margin-top:26px" });
    const fcards = STUDY.flashcards.filter((f) => f.section === sectionKey);
    const qitems = quizItemsForSection(sectionKey);
    if (fcards.length)
      actions.appendChild(
        el("button", { class: "btn primary", type: "button", onclick: () => nav("flashrun", { items: shuffle(fcards), label: STUDY.sectionLabel(sectionKey) }) }, "🃏 Flashcards (" + fcards.length + ")")
      );
    if (qitems.length)
      actions.appendChild(
        el("button", { class: "btn primary", type: "button", onclick: () => nav("quizrun", { items: shuffle(qitems), label: STUDY.sectionLabel(sectionKey) }) }, "✅ Quiz me (" + qitems.length + ")")
      );
    app.appendChild(actions);

    // next theory section
    const nextSecs = ordered
      .slice(idx + 1)
      .filter((s) => STUDY.theoryForSection(s.key).length);
    if (nextSecs.length) {
      app.appendChild(
        el("div", { class: "btn-row" }, [
          el("button", { class: "btn", type: "button", onclick: () => nav("theoryread", { sectionKey: nextSecs[0].key }) }, "Next lesson: " + nextSecs[0].label + " →"),
        ])
      );
    }
  }

  function renderTheoryBlocks(host, blocks) {
    blocks.forEach((b) => {
      if (!b || !b.type) return;
      switch (b.type) {
        case "h":
          host.appendChild(el("h2", { class: "theory-h" }, b.text));
          break;
        case "p":
          host.appendChild(el("p", { class: "theory-p", html: inlineFmt(b.text) }));
          break;
        case "list":
          host.appendChild(
            el(
              "ul",
              { class: "theory-list" },
              (b.items || []).map((it) => el("li", { html: inlineFmt(it) }))
            )
          );
          break;
        case "key":
          host.appendChild(
            el("div", { class: "callout key", html: "<b>Key point.</b> " + inlineFmt(b.text) })
          );
          break;
        case "analogy":
          host.appendChild(
            el("div", { class: "callout analogy", html: "<b>Intuition.</b> " + inlineFmt(b.text) })
          );
          break;
        case "note":
          host.appendChild(
            el("div", { class: "callout note", html: "<b>Watch out.</b> " + inlineFmt(b.text) })
          );
          break;
        case "formula":
          {
            const f = el("div", { class: "formula-block" });
            // Wrap in display-math delimiters so MathJax renders it as an equation.
            f.appendChild(el("div", { class: "formula-eq" }, "\\[" + (b.tex || "") + "\\]"));
            if (b.text) f.appendChild(el("div", { class: "formula-note", html: inlineFmt(b.text) }));
            host.appendChild(f);
          }
          break;
        case "table":
          {
            const t = el("table", { class: "progress-table theory-table" });
            if (b.headers)
              t.appendChild(el("tr", null, b.headers.map((h) => el("th", null, h))));
            (b.rows || []).forEach((row) => {
              t.appendChild(el("tr", null, row.map((c) => el("td", { html: inlineFmt(String(c)) }))));
            });
            host.appendChild(t);
          }
          break;
        default:
          break;
      }
    });
  }

  // very small inline formatter: **bold**, `code`. Input is escaped first.
  function inlineFmt(s) {
    let out = escapeHtml(String(s));
    out = out.replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");
    out = out.replace(/`([^`]+)`/g, "<code>$1</code>");
    return out;
  }

  /* ---------------------------- FLASHCARDS ------------------------------ */
  function renderFlashSelect() {
    app.appendChild(el("h1", null, "Flashcards"));
    app.appendChild(
      el("p", { class: "subtitle" }, "Pick a section or run all cards shuffled.")
    );
    const row = el("div", { class: "chip-row" });
    row.appendChild(
      el(
        "button",
        {
          class: "chip sel",
          type: "button",
          onclick: () =>
            nav("flashrun", {
              items: shuffle(STUDY.flashcards),
              label: "All sections",
            }),
        },
        "All (" + STUDY.flashcards.length + ")"
      )
    );
    STUDY.sections.forEach((s) => {
      const n = STUDY.flashcards.filter((f) => f.section === s.key).length;
      if (!n) return;
      row.appendChild(
        el(
          "button",
          {
            class: "chip",
            type: "button",
            onclick: () =>
              nav("flashrun", {
                items: shuffle(STUDY.flashcards.filter((f) => f.section === s.key)),
                label: s.label,
              }),
          },
          s.label + " (" + n + ")"
        )
      );
    });
    app.appendChild(row);
  }

  function renderFlashcards(items, label) {
    if (!items || !items.length) {
      app.appendChild(el("div", { class: "empty" }, "No flashcards here yet."));
      return backBtn("flashcards");
    }
    let i = 0,
      flipped = false;

    const head = el("div", { class: "quiz-meta" });
    const wrap = el("div");
    const flashHost = el("div");
    const controls = el("div", { class: "btn-row" });
    app.appendChild(head);
    app.appendChild(flashHost);
    app.appendChild(controls);
    app.appendChild(wrap);

    function draw() {
      const c = items[i];
      head.innerHTML = "";
      head.appendChild(el("span", { class: "pill" }, label));
      head.appendChild(
        el("span", { class: "muted" }, i + 1 + " / " + items.length)
      );

      flashHost.innerHTML = "";
      const inner = el("div", { class: "flash-inner" + (flipped ? " flipped" : "") });
      inner.appendChild(
        el("div", { class: "flash-face front" }, [
          el("div", { class: "pill" }, STUDY.sectionLabel(c.section)),
          el("div", { class: "flash-term" }, c.term),
          el("div", { class: "flash-hint" }, "click / Space to flip"),
        ])
      );
      const back = el("div", { class: "flash-face back" }, [
        el("div", { class: "flash-def" }, c.definition),
      ]);
      if (c.why)
        back.appendChild(
          el("div", { class: "flash-why", html: "<b>Why it matters:</b> " + escapeHtml(c.why) })
        );
      inner.appendChild(back);
      const fc = el("div", { class: "flashcard", onclick: () => flip() }, [inner]);
      flashHost.appendChild(fc);

      controls.innerHTML = "";
      if (!flipped) {
        controls.appendChild(
          el("button", { class: "btn primary", type: "button", onclick: flip }, "Show answer")
        );
      } else {
        controls.appendChild(rate("Again", "wrong"));
        controls.appendChild(rate("Hard", "partial"));
        controls.appendChild(rate("Good", "correct"));
      }
      controls.appendChild(
        el("button", { class: "btn ghost", type: "button", onclick: () => nav("flashcards") }, "Exit")
      );
      typesetMath();
    }
    function flip() {
      flipped = !flipped;
      draw();
    }
    function rate(text, result) {
      return el(
        "button",
        {
          class: "btn",
          type: "button",
          onclick: () => {
            record(items[i].id, result);
            next();
          },
        },
        text
      );
    }
    function next() {
      if (i + 1 >= items.length) return finishFlash();
      i++;
      flipped = false;
      draw();
    }
    function finishFlash() {
      clear();
      app.appendChild(
        el("div", { class: "card result-big" }, [
          el("div", { class: "score" }, "✓"),
          el("p", null, "Deck complete — " + items.length + " cards reviewed."),
        ])
      );
      app.appendChild(
        el("div", { class: "btn-row" }, [
          el("button", { class: "btn primary", type: "button", onclick: () => nav("flashcards") }, "More flashcards"),
          el("button", { class: "btn ghost", type: "button", onclick: () => nav("home") }, "Dashboard"),
        ])
      );
    }

    flashKey = (e) => {
      if (e.code === "Space") {
        e.preventDefault();
        flip();
      }
    };
    draw();
  }

  /* ------------------------------- QUIZ --------------------------------- */
  function renderQuizSelect() {
    app.appendChild(el("h1", null, "Quiz"));
    app.appendChild(
      el(
        "p",
        { class: "subtitle" },
        "Multiple-choice and KPRIM (four true/false statements, ZHAW scoring). Pick a scope."
      )
    );
    const row = el("div", { class: "chip-row" });
    row.appendChild(
      el(
        "button",
        {
          class: "chip sel",
          type: "button",
          onclick: () =>
            nav("quizrun", { items: shuffle(allQuizItems()), label: "All sections" }),
        },
        "All (" + STUDY.totalQuizItems() + ")"
      )
    );
    const weak = weakItems();
    if (weak.length)
      row.appendChild(
        el(
          "button",
          {
            class: "chip",
            type: "button",
            onclick: () => nav("quizrun", { items: weak.slice(0, 20), label: "Weak spots" }),
          },
          "⚡ Weak spots (" + Math.min(20, weak.length) + ")"
        )
      );
    STUDY.sections.forEach((s) => {
      const n = quizItemsForSection(s.key).length;
      if (!n) return;
      row.appendChild(
        el(
          "button",
          {
            class: "chip",
            type: "button",
            onclick: () =>
              nav("quizrun", {
                items: shuffle(quizItemsForSection(s.key)),
                label: s.label,
              }),
          },
          s.label + " (" + n + ")"
        )
      );
    });
    app.appendChild(row);
  }

  function renderQuiz(items, label) {
    if (!items || !items.length) {
      app.appendChild(el("div", { class: "empty" }, "No quiz items here yet."));
      return backBtn("quiz");
    }
    let i = 0;
    let score = 0; // accumulates 1 / 0.5 / 0
    let answered = false;

    const head = el("div", { class: "quiz-meta" });
    const strip = el("div", { class: "progress-strip" }, [el("span")]);
    const host = el("div");
    const nextRow = el("div", { class: "btn-row" });
    app.appendChild(head);
    app.appendChild(strip);
    app.appendChild(host);
    app.appendChild(nextRow);

    function draw() {
      answered = false;
      const it = items[i];
      head.innerHTML = "";
      head.appendChild(
        el("div", null, [
          el("span", { class: "pill " + it._type }, it._type === "kprim" ? "KPRIM" : "MCQ"),
          " ",
          diffPill(it.difficulty),
          " ",
          el("span", { class: "pill" }, STUDY.sectionLabel(it.section)),
        ])
      );
      head.appendChild(el("span", { class: "muted" }, i + 1 + " / " + items.length));
      strip.firstChild.style.width = ((i / items.length) * 100).toFixed(1) + "%";
      host.innerHTML = "";
      nextRow.innerHTML = "";
      if (it._type === "mcq") drawMCQ(it);
      else drawKPRIM(it);
      typesetMath();
    }

    function advanceBtn() {
      const b = el(
        "button",
        {
          class: "btn primary",
          type: "button",
          onclick: () => {
            if (i + 1 >= items.length) return finish();
            i++;
            draw();
          },
        },
        i + 1 >= items.length ? "See results" : "Next →"
      );
      nextRow.appendChild(b);
      nextRow.appendChild(
        el("button", { class: "btn ghost", type: "button", onclick: () => nav("quiz") }, "Exit")
      );
    }

    function drawMCQ(it) {
      const card = el("div", { class: "card" });
      card.appendChild(el("div", { class: "q-text" }, it.question));
      const opts = el("div", { class: "options" });
      const order = it.options.map((_, idx) => idx); // keep stable for key labels
      order.forEach((idx, pos) => {
        const btn = el(
          "button",
          { class: "option", type: "button" },
          [
            el("span", { class: "opt-key" }, "ABCD"[pos]),
            el("span", null, it.options[idx]),
          ]
        );
        btn.addEventListener("click", () => {
          if (answered) return;
          answered = true;
          const correct = idx === it.correct;
          Array.from(opts.children).forEach((c, p2) => {
            c.classList.add("locked");
            if (order[p2] === it.correct) c.classList.add("correct");
          });
          if (!correct) btn.classList.add("wrong");
          record(it.id, correct ? "correct" : "wrong");
          if (correct) score += 1;
          showFeedback(card, correct ? "ok" : "no", correct ? "Correct" : "Not quite", it.explanation);
          advanceBtn();
        });
        opts.appendChild(btn);
      });
      card.appendChild(opts);
      host.appendChild(card);

      mcqKey = (e) => {
        if (answered) return;
        const n = "1234".indexOf(e.key);
        if (n >= 0 && n < opts.children.length) opts.children[n].click();
      };
    }

    function drawKPRIM(it) {
      const card = el("div", { class: "card" });
      if (it.stem) card.appendChild(el("div", { class: "q-stem" }, it.stem));
      card.appendChild(
        el("div", { class: "q-text" }, "Mark each statement True or False:")
      );
      const userSel = new Array(it.statements.length).fill(null);
      const rows = [];
      it.statements.forEach((s, idx) => {
        const tBtn = el("button", { class: "kp-btn", type: "button" }, "True");
        const fBtn = el("button", { class: "kp-btn", type: "button" }, "False");
        const mark = el("span", { class: "kp-mark" }, "");
        const row = el("div", { class: "kprim-row" }, [
          mark,
          el("span", { class: "kp-text" }, s.text),
          el("div", { class: "kp-choices" }, [tBtn, fBtn]),
        ]);
        tBtn.addEventListener("click", () => {
          if (answered) return;
          userSel[idx] = true;
          tBtn.classList.add("sel");
          fBtn.classList.remove("sel");
        });
        fBtn.addEventListener("click", () => {
          if (answered) return;
          userSel[idx] = false;
          fBtn.classList.add("sel");
          tBtn.classList.remove("sel");
        });
        rows.push({ row, tBtn, fBtn, mark });
        card.appendChild(row);
      });
      host.appendChild(card);

      const submit = el(
        "button",
        { class: "btn primary", type: "button" },
        "Submit answer"
      );
      submit.addEventListener("click", () => {
        if (answered) return;
        if (userSel.some((v) => v === null)) {
          submit.textContent = "Answer all four first";
          return;
        }
        answered = true;
        let correctCount = 0;
        it.statements.forEach((s, idx) => {
          const r = rows[idx];
          r.row.classList.add("revealed");
          if (s.isTrue) r.tBtn.classList.add("actual-true");
          else r.fBtn.classList.add("actual-true");
          const ok = userSel[idx] === s.isTrue;
          if (ok) correctCount++;
          r.row.classList.add(ok ? "user-right" : "user-wrong");
          r.mark.textContent = ok ? "✓" : "✗";
          r.mark.style.color = ok ? "var(--good)" : "var(--bad)";
        });
        // ZHAW KPRIM: 4/4 = full, 3/4 = half, <=2 = 0
        let pts = 0,
          kind = "no",
          label2 = "0 / 4 — no credit";
        if (correctCount === 4) {
          pts = 1;
          kind = "ok";
          label2 = "4 / 4 — full credit";
        } else if (correctCount === 3) {
          pts = 0.5;
          kind = "partial";
          label2 = "3 / 4 — half credit";
        } else {
          label2 = correctCount + " / 4 — no credit";
        }
        score += pts;
        record(it.id, pts === 1 ? "correct" : pts === 0.5 ? "partial" : "wrong");
        submit.remove();
        showFeedback(card, kind, label2, it.explanation);
        advanceBtn();
      });
      nextRow.appendChild(submit);
      nextRow.appendChild(
        el("button", { class: "btn ghost", type: "button", onclick: () => nav("quiz") }, "Exit")
      );

      kprimKey = null;
    }

    function showFeedback(card, kind, head2, body) {
      const fb = el("div", { class: "feedback " + kind }, [
        el("div", { class: "fb-head" }, head2),
        body ? el("div", null, body) : null,
      ]);
      card.appendChild(fb);
      typesetMath();
    }

    function finish() {
      clear();
      const pct = Math.round((score / items.length) * 100);
      app.appendChild(
        el("div", { class: "card result-big" }, [
          el("div", { class: "score" }, score % 1 ? score.toFixed(1) : String(score)),
          el("p", { class: "pct" }, "out of " + items.length + " · " + pct + "%"),
        ])
      );
      app.appendChild(
        el("div", { class: "btn-row" }, [
          el("button", { class: "btn primary", type: "button", onclick: () => nav("quizrun", { items: shuffle(items), label: label }) }, "Retry shuffled"),
          el("button", { class: "btn", type: "button", onclick: () => nav("quiz") }, "New quiz"),
          el("button", { class: "btn ghost", type: "button", onclick: () => nav("home") }, "Dashboard"),
        ])
      );
    }

    draw();
  }

  /* ----------------------------- DEFENSE -------------------------------- */
  function renderDefense() {
    const items = STUDY.defense;
    if (!items.length) {
      app.appendChild(el("div", { class: "empty" }, "No defense questions yet."));
      return;
    }
    app.appendChild(el("h1", null, "Defense Simulator"));
    app.appendChild(
      el(
        "p",
        { class: "subtitle" },
        "Answer aloud or in the box, then reveal the model answer. Trap warnings flag the common wrong turn."
      )
    );
    // section filter
    let pool = items.slice();
    const row = el("div", { class: "chip-row" });
    const mkChip = (label, list, sel) => {
      const c = el(
        "button",
        {
          class: "chip" + (sel ? " sel" : ""),
          type: "button",
          onclick: () => {
            pool = list.slice();
            i = 0;
            Array.from(row.children).forEach((x) => x.classList.remove("sel"));
            c.classList.add("sel");
            draw();
          },
        },
        label
      );
      return c;
    };
    row.appendChild(mkChip("All (" + items.length + ")", items, true));
    STUDY.sections.forEach((s) => {
      const list = items.filter((d) => d.section === s.key);
      if (list.length) row.appendChild(mkChip(s.label + " (" + list.length + ")", list, false));
    });
    app.appendChild(row);

    const host = el("div");
    app.appendChild(host);
    let i = 0;

    function draw() {
      const d = pool[i];
      host.innerHTML = "";
      const card = el("div", { class: "card" });
      card.appendChild(
        el("div", { class: "quiz-meta" }, [
          el("span", { class: "pill" }, STUDY.sectionLabel(d.section)),
          el("span", { class: "muted" }, i + 1 + " / " + pool.length),
        ])
      );
      card.appendChild(el("div", { class: "defense-q" }, "🎓 " + d.question));
      const area = el("textarea", {
        class: "defense-area",
        placeholder: "Sketch your answer (optional)…",
      });
      card.appendChild(area);

      const reveal = el(
        "button",
        { class: "btn primary", type: "button" },
        "Reveal model answer"
      );
      const revealHost = el("div");
      reveal.addEventListener("click", () => {
        revealHost.innerHTML = "";
        revealHost.appendChild(
          el("div", { class: "model-answer", html: "<b>Model answer.</b> " + escapeHtml(d.modelAnswer) })
        );
        if (d.trap)
          revealHost.appendChild(
            el("div", { class: "trap-note", html: "<b>⚠ Trap:</b> " + escapeHtml(d.trap) })
          );
        reveal.remove();
        revealHost.appendChild(selfMark(d));
        typesetMath();
      });
      card.appendChild(el("div", { class: "btn-row" }, [reveal]));
      card.appendChild(revealHost);

      const nextRow = el("div", { class: "btn-row" }, [
        el(
          "button",
          {
            class: "btn",
            type: "button",
            onclick: () => {
              i = (i + 1) % pool.length;
              draw();
              window.scrollTo(0, 0);
            },
          },
          "Next question →"
        ),
        el("button", { class: "btn ghost", type: "button", onclick: () => nav("home") }, "Dashboard"),
      ]);
      card.appendChild(nextRow);
      host.appendChild(card);
      typesetMath();
    }

    function selfMark(d) {
      const wrap = el("div", { class: "btn-row" });
      wrap.appendChild(el("span", { class: "muted", style: "align-self:center" }, "How did you do?"));
      [["Nailed it", "correct"], ["Partial", "partial"], ["Missed", "wrong"]].forEach(
        ([t, r]) => {
          wrap.appendChild(
            el(
              "button",
              {
                class: "btn small",
                type: "button",
                onclick: (e) => {
                  record(d.id, r);
                  e.target.textContent = "Saved ✓";
                  e.target.disabled = "true";
                },
              },
              t
            )
          );
        }
      );
      return wrap;
    }

    draw();
  }

  /* ----------------------------- PROGRESS ------------------------------- */
  function renderProgress() {
    app.appendChild(el("h1", null, "Progress"));
    app.appendChild(
      el(
        "p",
        { class: "subtitle" },
        "Mastery counts an item as learned once you have seen it and your most recent answer was correct. Get it wrong later and it drops back out of mastered until you answer it correctly again."
      )
    );

    const table = el("table", { class: "progress-table" });
    table.appendChild(
      el("tr", null, [
        el("th", null, "Section"),
        el("th", null, "Items"),
        el("th", null, "Seen"),
        el("th", null, "Mastered"),
        el("th", null, "Mastery"),
      ])
    );
    STUDY.sections
      .slice()
      .sort((a, b) => a.order - b.order)
      .forEach((s) => {
        const ids = []
          .concat(
            quizItemsForSection(s.key).map((x) => x.id),
            STUDY.flashcards.filter((f) => f.section === s.key).map((f) => f.id)
          );
        const seen = ids.filter((id) => progress[id] && progress[id].seen).length;
        const m = sectionMastery(s.key);
        table.appendChild(
          el("tr", null, [
            el("td", null, s.label),
            el("td", null, String(ids.length)),
            el("td", null, String(seen)),
            el("td", null, m.learned + " / " + m.total),
            el("td", null, m.pct + "%"),
          ])
        );
      });
    app.appendChild(table);

    const weak = weakItems();
    app.appendChild(el("h2", null, "Weak spots (" + weak.length + ")"));
    if (!weak.length) {
      app.appendChild(
        el("p", { class: "muted" }, "Nothing flagged yet — answer some quizzes to populate this.")
      );
    } else {
      app.appendChild(
        el("div", { class: "btn-row" }, [
          el(
            "button",
            {
              class: "btn primary",
              type: "button",
              onclick: () => nav("quizrun", { items: weak.slice(0, 20), label: "Weak spots" }),
            },
            "Drill " + Math.min(20, weak.length) + " weak items"
          ),
        ])
      );
    }

    app.appendChild(el("h2", null, "Data"));
    app.appendChild(
      el("div", { class: "btn-row" }, [
        el(
          "button",
          {
            class: "btn ghost",
            type: "button",
            onclick: () => {
              if (confirm("Reset all progress? This cannot be undone.")) {
                progress = {};
                saveProgress();
                render();
              }
            },
          },
          "Reset progress"
        ),
      ])
    );
  }

  /* ----------------------------- weak spots ----------------------------- */
  function weakItems() {
    // quiz items recently wrong or in low boxes, ordered worst-first
    const items = allQuizItems();
    const scored = items
      .map((it) => {
        const r = progress[it.id];
        if (!r || !r.seen) return null;
        return { it, box: r.box, lastResult: r.lastResult, lastWrong: r.lastResult === "wrong" };
      })
      .filter(Boolean)
      .filter((x) => x.lastResult !== "correct")
      .sort((a, b) => a.box - b.box || (b.lastWrong - a.lastWrong));
    return scored.map((x) => x.it);
  }

  /* ----------------------------- keyboard ------------------------------- */
  let flashKey = null,
    mcqKey = null,
    kprimKey = null;
  document.addEventListener("keydown", (e) => {
    if (e.target && /^(TEXTAREA|INPUT)$/.test(e.target.tagName)) return;
    if (current.view === "flashrun" && flashKey) flashKey(e);
    if (current.view === "quizrun" && mcqKey) mcqKey(e);
    if (current.view === "quizrun" && kprimKey) kprimKey(e);
    if (e.key === "Enter") {
      const np = document.querySelector(".btn-row .btn.primary");
      if (np && current.view === "quizrun") {
        /* let explicit clicks drive; avoid double fire */
      }
    }
  });

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }
  function backBtn(view) {
    app.appendChild(
      el("div", { class: "btn-row" }, [
        el("button", { class: "btn ghost", type: "button", onclick: () => nav(view) }, "← Back"),
      ])
    );
  }

  /* ------------------------------- boot --------------------------------- */
  nav("home");
})();
