// ============================================================
// BRAND KNOB
// Edit THIS ONE OBJECT to rebrand the assistant for a client:
// their name, colors, product title, and tagline all live here.
// (The logo/favicon is the file web/favicon.svg — replace that file
//  to change the browser-tab icon.)
// You do not need to touch any other file to rebrand.
// ============================================================
const BRAND = {
  company: "Centerstone",     // company name, shown in the ink color
  accentWord: "AI",           // the part shown in the accent color; use "" for none
  productName: "Knowledge Assistant",
  tagline: "Ask a question and get an answer drawn only from your documents, with sources.",
  // Starter questions shown as buttons until the visitor asks something.
  // These are corpus-specific, so change them when you change the documents.
  // Pick 3-4 that show range: a basic one, a "who", a judgment call, and one
  // the documents answer with a no. Use [] to hide them entirely.
  starters: [
    "Do you do estimates?",
    "Who owns the company?",
    "Should I get a tankless water heater?",
    "Do you do septic tank pumping?",
  ],
  colors: {
    ink:    "#16181B",        // headings + primary text
    accent: "#A98B5D",        // buttons, highlights, the accent word
    page:   "#F1EEE8",        // page background
    card:   "#FBF9F4",        // card / answer-bubble background
    border: "#D8CEBB",        // soft borders and dividers
    ash:    "#4A4E54",        // secondary text
    muted:  "#6E6A62",        // quiet text (sources, footnote)
  },
};

// ---- Applier: no need to edit below this line. ----
(function applyBrand() {
  const root = document.documentElement;
  const c = BRAND.colors;
  root.style.setProperty("--ink", c.ink);
  root.style.setProperty("--accent", c.accent);
  root.style.setProperty("--page", c.page);
  root.style.setProperty("--card", c.card);
  root.style.setProperty("--border", c.border);
  root.style.setProperty("--ash", c.ash);
  root.style.setProperty("--muted", c.muted);

  function applyText() {
    const full = BRAND.company + (BRAND.accentWord ? " " + BRAND.accentWord : "");
    document.title = full + " — " + BRAND.productName;

    const wordmark = document.querySelector(".wordmark");
    if (wordmark) {
      wordmark.textContent = BRAND.company;
      if (BRAND.accentWord) {
        const span = document.createElement("span");
        span.className = "accent";
        span.textContent = " " + BRAND.accentWord;
        wordmark.appendChild(span);
      }
    }
    const h1 = document.querySelector(".intro h1");
    if (h1) h1.textContent = BRAND.productName;
    const hint = document.querySelector(".intro .hint");
    if (hint) hint.textContent = BRAND.tagline;
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", applyText);
  } else {
    applyText();
  }
})();
