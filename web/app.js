const form = document.getElementById("ask-form");
const input = document.getElementById("question");
const transcript = document.getElementById("transcript");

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

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const question = input.value.trim();
  if (!question) return;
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
    addMessage("bot", "Something went wrong. Is the server running?");
  }
});
