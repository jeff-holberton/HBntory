const loginDialog = document.getElementById("login-dialog");
const loginForm = document.getElementById("login-dialog-form");
const loginError = document.getElementById("login-dialog-error");

document.getElementById("login-open")
  .addEventListener("click", () => loginDialog.showModal());

document.getElementById("login-cancel")
  .addEventListener("click", () => loginDialog.close());

// Runs however the dialog closes: Cancel, Escape or success
loginDialog.addEventListener("close", () => {
  loginForm.reset();
  loginError.textContent = "";
});

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const next = encodeURIComponent(window.location.pathname);
  try {
    const response = await fetch(`/login?next=${next}`, {
      method: "POST",
      body: new FormData(loginForm),
    });
    if (!response.ok) {
      loginError.textContent = "Invalid email or password";
      return;
    }
    window.location.href = response.url;  // the page the server sent us to
  } catch (error) {
    loginError.textContent = "Could not reach the server";
  }
});