const form = document.getElementById("chat-form");
const input = document.getElementById("chat-input");
const messages = document.getElementById("messages");
const button = form.querySelector("button");

function addMessage(text, sender) {
	const div = document.createElement("div");
	div.classList.add("message", sender);
	div.textContent = text;
	messages.appendChild(div);
	messages.scrollTop = messages.scrollHeight;
	return div;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();               // don't reload the page

  const text = input.value.trim();
  if (!text) return;                    // ignore blank messages

  addMessage(text, "user");
  input.value = "";                     // clear the box
  button.disabled = true;               // block double sends
  const pending = addMessage("Thinking...", "agent");

  try {
    // send the question to your Flask /chat route
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    const data = await response.json();
    pending.textContent = data.reply;   // replace "Thinking..."
  } catch (error) {
    console.error(error);
    pending.textContent = "Sorry, something went wrong.";
  } finally {
    button.disabled = false;
    input.focus();                      // ready for the next question
  }
});