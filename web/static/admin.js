const COLUMNS = ["id", "branch_id", "name", "email", "role"];
const form = document.getElementById("user-form");
const search = document.getElementById("search");
const statusText = document.getElementById("status");
const body = document.getElementById("table-body");
const dialog = document.getElementById("user-dialog");
const formError = document.getElementById("form-error");

document.getElementById("open-dialog")
  .addEventListener("click", () => dialog.showModal());

document.getElementById("cancel")
  .addEventListener("click", () => dialog.close());

// Runs however the dialog closes: Cancel, Escape or success
dialog.addEventListener("close", () => {
  form.reset();
  formError.textContent = "";
});

let users = [];
let sortColumn = "id";
let ascending = true;

// Filter, sort and draw the table
function render() {
  const query = search.value.trim().toLowerCase();
  const rows = users.filter((u) =>
    COLUMNS.some((col) => String(u[col]).toLowerCase().includes(query)));
  rows.sort((a, b) => {
    const result = String(a[sortColumn]).localeCompare(
      String(b[sortColumn]), undefined, { numeric: true });
    return ascending ? result : -result;
  });

  body.replaceChildren();
  for (const user of rows) {
    const tr = body.insertRow();
    for (const col of COLUMNS) tr.insertCell().textContent = user[col];
    const button = document.createElement("button");
    button.textContent = "Delete";
    button.addEventListener("click", () => deleteUser(user));
    tr.insertCell().appendChild(button);
  }
}

// Shared fetch helper: returns the JSON or throws the server's error
async function request(url, options) {
  const response = await fetch(url, options);
  if (response.status === 401) {
    window.location.href = "/login";
    throw new Error("Please log in again.");
  }
  const data = await response.json();
  if (!response.ok) throw new Error(data.error);
  return data;
}

async function loadUsers() {
  users = await request("/api/users");
  render();
}

async function deleteUser(user) {
  if (!confirm(`Delete ${user.name}?`)) return;
  try {
    await request(`/api/users/${user.id}`, { method: "DELETE" });
    statusText.textContent = "User deleted.";
    await loadUsers();
  } catch (error) {
    statusText.textContent = error.message;
  }
}

// Add a user
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await request("/api/users", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form))),
    });
    dialog.close();
    statusText.textContent = "User added.";
    await loadUsers();
  } catch (error) {
    formError.textContent = error.message;
  }
});

// Build the clickable headers
for (const col of [...COLUMNS, "actions"]) {
  const th = document.createElement("th");
  th.textContent = col.replace("_", " ");
  if (col !== "actions") {
    th.addEventListener("click", () => {
      ascending = sortColumn === col ? !ascending : true;
      sortColumn = col;
      render();
    });
  }
  document.getElementById("table-head").appendChild(th);
}

search.addEventListener("input", render);
loadUsers().catch((error) => (statusText.textContent = error.message));