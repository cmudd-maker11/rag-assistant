const form = document.getElementById("ask-form");
const input = document.getElementById("question");
const transcript = document.getElementById("transcript");
const starters = document.getElementById("starters");

function addMessage(role, text, sources) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  div.textContent = text;
  if (sources && sources.length) {
    const s = document.createElement("div");
    s.className = "sources";
    s.textContent = "Sources: " + sources.join(", ");
    div.appendChild(s);
  }
  transcript.appendChild(div);
  transcript.scrollTop = transcript.scrollHeight;
  return div;
}

// Starter questions come from BRAND.starters (see web/brand.js).
// They disappear after the first question so they don't clutter the transcript.
function renderStarters() {
  const list = (typeof BRAND !== "undefined" && BRAND.starters) || [];
  if (!starters || !list.length) return;
  list.forEach((q) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "starter";
    chip.textContent = q;
    chip.addEventListener("click", () => sendQuestion(q));
    starters.appendChild(chip);
  });
}

async function sendQuestion(question) {
  if (!question) return;
  if (starters) starters.remove();
  addMessage("user", question);
  input.value = "";
  const pending = addMessage("bot", "Thinking...");
  try {
    const res = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await res.json();
    pending.remove();
    addMessage("bot", data.answer, data.sources);
  } catch (err) {
    pending.remove();
    addMessage("bot", "Something went wrong. Please try again in a moment.");
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  sendQuestion(input.value.trim());
});

renderStarters();
