/* Section: defense — How to Defend the Thesis (theory lesson)
 * Plain-language teaching of the narrative arc plus viva exam technique.
 */
window.STUDY.add({
  theory: [
    {
      id: "theory-defense",
      section: "defense",
      title: "Defending a Null: Narrative and Technique",
      estMinutes: 8,
      blocks: [
        {
          type: "p",
          text:
            "This lesson is not about new facts. It is about **how to walk into the room and tell the story of your own thesis well**. The work is done; the result is a clean but statistically unresolved null. That is a perfectly defensible outcome, and this lesson teaches you to frame it with confidence rather than apology.",
        },
        {
          type: "p",
          text:
            "Three things win a viva: a **tight elevator pitch**, a **single coherent narrative** you can tell in order, and a **handful of facts you know cold**. Then there is the defensive layer: knowing the traps before the examiner finds them. We cover all four.",
        },
        {
          type: "key",
          text:
            "A clean controlled null that *bounds the effect size* is a contribution, not a failure. Your job in the room is to frame it, never to apologise for it.",
        },

        { type: "h", text: "Part A: the 60-second elevator pitch" },
        {
          type: "p",
          text:
            "If an examiner says 'tell me what you did in one minute', this is the answer. Practise saying it out loud until it is smooth:",
        },
        {
          type: "p",
          text:
            "**Covariance forecasting matters** because portfolio risk control depends on knowing how assets move together. This thesis asks a sharp question: if you **reorder the input covariance matrix** so that similar assets sit next to each other, a step called **quasi-diagonalisation**, does that help a **CNN-LSTM-Attention** model forecast covariance better than an asset-class-grouped ordering? It is judged two ways: **forecast accuracy** and **portfolio performance**, with **DCC-GARCH(1,1)** as a classical benchmark.",
        },
        {
          type: "p",
          text:
            "And the punchline: **the answer is a clean but statistically unresolved null**. The point estimates lean one way, nothing reaches significance, and along the way the study produces several genuinely useful side findings. That last clause matters. Always land the pitch on the side findings, not on the word 'null'.",
        },
        {
          type: "analogy",
          text:
            "Think of quasi-diagonalisation like reorganising a fridge so the cheeses sit together and the vegetables sit together. The food is identical; only the arrangement changes. The thesis asks whether a model that 'looks' at the fridge with a small window sees more when the layout is tidy.",
        },

        { type: "h", text: "Part B: the narrative arc, in order" },
        {
          type: "p",
          text:
            "Examiners reward a candidate who tells the work as **one story that flows**, not a pile of disconnected results. Memorise this chain and be able to walk it forwards:",
        },
        {
          type: "list",
          items: [
            "**Research question** — does reordering the covariance input help the model?",
            "**Locality hypothesis** — a CNN sees through a small kernel, so putting correlated assets adjacent should make the structure easier to read.",
            "**Pipeline** — 3D CNN to LSTM to Multi-Head Attention, trained on rolling covariance matrices.",
            "**Controlled 2-arm design** — quasi-diagonal ordering versus asset-class-grouped ordering, plus a DCC-GARCH benchmark and an architecture sensitivity panel.",
            "**Forecast-accuracy null** — the two orderings are statistically indistinguishable on accuracy.",
            "**Portfolio value ladder** — does forecasting earn its keep? Yes for GMV, no for HRP.",
            "**The underpower story** — the experiment was too small to resolve the ordering effect, and we can say exactly how small.",
            "**Limitations and future work** — daily data is the bottleneck; intraday data is the fix.",
          ],
        },
        {
          type: "note",
          text:
            "Tell it as ONE story. Each step should hand off to the next: 'because the CNN is local, we hypothesised... so we designed two arms... which gave a null... so we asked whether forecasting pays off at all... which exposed an asymmetry... but the ordering test itself was underpowered...' That connective tissue is what separates a pass from a strong pass.",
        },

        { type: "h", text: "Part C: the five facts to memorise cold" },
        {
          type: "p",
          text:
            "These are the numbers an examiner can pin you on. Know them exactly. Hesitating on your own headline figures reads as not owning your work.",
        },
        {
          type: "p",
          text:
            "**1. Aggregate accuracy** favours **asset-class-grouped** on the point estimates (lower is better):",
        },
        {
          type: "table",
          headers: ["Metric", "Asset-class-grouped", "Quasi-diagonal"],
          rows: [
            ["Frob²_L", "25.66", "26.54"],
            ["QLIKE", "19.35", "20.31"],
          ],
        },
        {
          type: "p",
          text:
            "Not significant: QLIKE gives **t = 1.80, p = 0.081**. The grouping leads, but the gap does not clear the bar.",
        },
        {
          type: "p",
          text:
            "**2. Block decomposition** is the one place quasi-diagonal points the right way: about **6.5% better between-block**, about **3% within-block**, **diagonal flat**. But all of it is insignificant, with **L_B p = 0.57**. This is the lone directional signal for locality.",
        },
        {
          type: "p",
          text:
            "**3. The value ladder Sharpe ratios** (higher is better) tell the GMV-versus-HRP asymmetry:",
        },
        {
          type: "table",
          headers: ["Strategy", "Floor", "Deep", "Oracle"],
          rows: [
            ["GMV", "0.666", "0.793 / 0.827", "1.138"],
            ["HRP", "0.963", "0.790 / 0.813", "—"],
          ],
        },
        {
          type: "p",
          text:
            "Read it out loud: for **GMV**, deep beats the floor, so **forecasting helps**. For **HRP**, the floor (0.963) is *above* the deep arms, so **forecasting does not help**. Same model, opposite verdict.",
        },
        {
          type: "p",
          text:
            "**4. The ordering gap is small and underpowered.** The JKM ordering gap is **+0.069, p = 0.441, n = 300**. The minimum detectable effect (MDE) is about **0.25 Sharpe**, so the study had only about **12% power**. The 95% confidence interval on the **+0.034 GMV gap** is **[−0.054, +0.123]**: it straddles zero.",
        },
        {
          type: "p",
          text:
            "**5. DSR/PSR is a confidence, higher is better**, with a bar at **0.95**. The panel maximum is **DCC-HRP at 0.0036**, which is **not significant**. Note the trap: the column named `dsr_pvalue` is a misnomer. It is a probabilistic Sharpe value, not a p-value.",
        },
        {
          type: "formula",
          tex: "\\text{power} \\approx 12\\%, \\quad \\text{MDE} \\approx 0.25\\ \\text{Sharpe}, \\quad \\text{CI}_{95\\%} = [-0.054,\\, +0.123]",
          text:
            "The underpower triad. If you remember nothing else about why the null is unresolved, remember these three numbers together.",
        },

        { type: "h", text: "Part D: exam technique and the traps" },
        {
          type: "p",
          text:
            "Most viva damage is self-inflicted: candidates overclaim, conflate, or apologise. Each note below is a specific trap. Read them as 'do not step here'.",
        },
        {
          type: "note",
          text:
            "TRAP: Do not conflate **deep vs DCC** with the **ordering test**. DCC-GARCH is a *benchmark* showing the deep model is competitive; it is not an ordering arm. The ordering test is quasi-diagonal versus asset-class-grouped, full stop.",
        },
        {
          type: "note",
          text:
            "TRAP: Do not present the **block-decomposition signal as proof**. It is directional (about 6.5% between-block) and insignificant (L_B p = 0.57). Call it 'the one directional hint, consistent with the locality story, but not established'.",
        },
        {
          type: "note",
          text:
            "TRAP: Never call **0.0036 a significant p-value**. It is a PSR-style confidence where higher is better and the bar is 0.95, so 0.0036 is *low* confidence, not a tiny p-value. Getting this backwards in the room is costly.",
        },
        {
          type: "note",
          text:
            "TRAP: Do not claim results for **arms you did not run**. Lexicographic ordering, random ordering, Ledoit-Wolf, EWMA, and the F=20 asset-class-grouped variant were not executed. If asked, say so plainly and move them to future work.",
        },
        {
          type: "note",
          text:
            "TRAP: Do not say 'no effect'. **No effect is not proven.** Say 'unresolved due to underpower' and immediately offer the fix: higher-frequency, intraday data would shrink the sampling noise and let the test actually resolve the gap.",
        },
        {
          type: "key",
          text:
            "Keep this sentence on the tip of your tongue: **'The permutation does not change the matrix, it only changes what the CNN sees.'** It defends the whole premise in one line and shows you understand exactly why the locality hypothesis is even testable.",
        },
        {
          type: "h", text: "The bridge-back manoeuvre" },
        {
          type: "p",
          text:
            "If you get cornered on the ordering null, **do not dig in, bridge back to firmer ground**. You have two safe harbours:",
        },
        {
          type: "list",
          items: [
            "**The value ladder**: 'Even with the ordering question unresolved, the study shows forecasting earns its keep on GMV, lifting Sharpe from the 0.666 floor toward the 1.138 oracle.'",
            "**The architecture panel**: 'And we learned what *does* move performance: architecture moves Sharpe more than ordering does, a spread of 0.087 versus an ordering gap of 0.034.' That reframes the null as a finding about where the leverage actually is.",
          ],
        },
        {
          type: "note",
          text:
            "Bridging is not dodging. You are answering the spirit of the question, 'did your work produce knowledge?', with a clear yes, while honestly conceding the specific point that is unresolved.",
        },

        { type: "h", text: "Pre-viva checklist" },
        {
          type: "list",
          items: [
            "Can I deliver the 60-second pitch smoothly, landing on the side findings?",
            "Can I walk the eight-step narrative arc in order, with connective tissue?",
            "Do I know the five fact blocks cold, including the exact numbers?",
            "Can I explain why p = 0.441 with about 12% power means 'unresolved', not 'no effect'?",
            "Do I have the intraday-data fix ready as the future-work answer?",
            "Will I avoid claiming any unexecuted arm (lex, random, Ledoit-Wolf, EWMA, F=20 grouped)?",
            "Can I say 'the permutation changes only what the CNN sees' without thinking?",
            "Do I have both bridge-backs (value ladder, architecture panel) ready?",
            "Will I describe 0.0036 as low PSR confidence, never as a significant p-value?",
          ],
        },

        {
          type: "key",
          text:
            "Recap: pitch the thesis as a clean controlled null with useful side findings; tell the eight-step arc as one story; know the five fact blocks cold; and defend, do not apologise. When cornered, bridge to the value ladder (forecasting helps GMV) and the architecture panel (architecture moves Sharpe 0.087 vs ordering 0.034). Say 'unresolved due to underpower', never 'no effect', and keep 'the permutation only changes what the CNN sees' ready to fire.",
        },
      ],
    },
  ],
});
