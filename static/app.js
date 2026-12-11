const chatLog = document.getElementById("chatLog");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const resetBtn = document.getElementById("resetBtn");
const statusEl = document.getElementById("status");

let history = [];
let busy = false;

// Append message element to chat log
function appendMessage(role, text, isError = false) {
  const el = document.createElement("div");
  el.className = "msg " + (isError ? "error" : role);
  el.textContent = text;
  chatLog.appendChild(el);
  chatLog.scrollTop = chatLog.scrollHeight;
  return el;
}

// Set UI busy state
function setBusy(value) {
  busy = value;
  sendBtn.disabled = value;
  messageInput.disabled = value;
  statusEl.textContent = value ? "Generating..." : "";
}

// Send message to backend
async function sendMessage(message) {
  appendMessage("user", message);
  const botEl = appendMessage("bot", "...");

  setBusy(true);

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history })
    });

    const data = await res.json();

    if (!res.ok) {
      botEl.remove();
      appendMessage("error", data.error || "Request failed", true);
      return;
    }

    botEl.textContent = data.reply;
    history = data.history || history;
  } catch (err) {
    botEl.remove();
    appendMessage("error", String(err), true);
  } finally {
    setBusy(false);
    messageInput.focus();
  }
}

// Handle form submit
chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (busy) return;

  const message = messageInput.value.trim();
  if (!message) return;

  messageInput.value = "";
  await sendMessage(message);
});

// Reset conversation
resetBtn.addEventListener("click", () => {
  if (busy) return;
  history = [];
  chatLog.innerHTML = "";
  statusEl.textContent = "Reset complete";
  messageInput.focus();
});

// Submit on Ctrl+Enter
messageInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
    event.preventDefault();
    chatForm.requestSubmit();
  }
});

// Focus input on load
messageInput.focus();
