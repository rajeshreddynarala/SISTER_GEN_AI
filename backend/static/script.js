const form = document.getElementById("chatForm");
const input = document.getElementById("messageInput");
const chatArea = document.getElementById("chatArea");
const welcome = document.getElementById("welcome");
const sendButton = document.getElementById("sendButton");

function addMessage(text, role, isError = false) {
  const row = document.createElement("div");
  row.className = "message-row " + role;
  if (role === "assistant") {
    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = "💜";
    row.appendChild(avatar);
  }
  const bubble = document.createElement("div");
  bubble.className = "message" + (isError ? " error" : "");
  bubble.textContent = text;
  row.appendChild(bubble);
  chatArea.appendChild(row);
  row.scrollIntoView({ behavior: "smooth", block: "end" });
  return row;
}

async function sendMessage(text) {
  const message = (text ?? input.value).trim();
  if (!message || sendButton.disabled) return;

  welcome.hidden = true;
  addMessage(message, "user");
  input.value = "";
  input.style.height = "auto";
  sendButton.disabled = true;

  const typing = document.createElement("div");
  typing.className = "typing";
  typing.textContent = "SISTER_GEN_AI is typing...";
  chatArea.appendChild(typing);
  typing.scrollIntoView({ behavior: "smooth", block: "end" });

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message })
    });
    const data = await response.json();
    typing.remove();
    if (!response.ok) throw new Error(data.error || "Request failed");
    addMessage(data.reply || "క్షమించు, నాకు సమాధానం అందలేదు. మళ్లీ ప్రయత్నించు.", "assistant");
  } catch (error) {
    typing.remove();
    addMessage("క్షమించు Thammudu! ప్రస్తుతం సమాధానం ఇవ్వలేకపోతున్నాను. కొద్దిసేపటి తర్వాత మళ్లీ ప్రయత్నించు. (Sorry, please try again.)", "assistant", true);
    console.error(error);
  } finally {
    sendButton.disabled = false;
    input.focus();
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage();
});

input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 140) + "px";
});

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});

document.querySelectorAll(".suggestion").forEach((button) => {
  button.addEventListener("click", () => sendMessage(button.dataset.prompt));
});