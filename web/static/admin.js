const COLUMNS = ["id", "branch_id", "name", "email", "role", "status"];
const form = document.getElementById("user-form");
const search = document.getElementById("search");
const statusText = document.getElementById("status");
const body = document.getElementById("table-body");
const dialog = document.getElementById("user-dialog");
const formError = document.getElementById("form-error");
const showInactive = document.getElementById("show-inactive");
const dialogTitle = document.getElementById("dialog-title");
const passwordInput = document.getElementById("password");
let editingUser = null;  // null = creating a new user

function openCreate() {
  editingUser = null;
  dialogTitle.textContent = "New user";
  passwordInput.required = true;
  passwordInput.placeholder = "Password";
  dialog.showModal();
}

function openEdit(user) {
  editingUser = user;
  dialogTitle.textContent = `Edit ${user.name}`;
  form.elements.name.value = user.name;
  form.elements.email.value = user.email;
  form.elements.branch_id.value = user.branch_id;
  passwordInput.required = false;
  passwordInput.placeholder = "New password (leave empty to keep)";
  dialog.showModal();
}

document.getElementById("open-dialog")
  .addEventListener("click", openCreate);

document.getElementById("cancel")
  .addEventListener("click", () => dialog.close());

// Runs however the dialog closes: Cancel, Escape or success
dialog.addEventListener("close", () => {
  form.reset();
  formError.textContent = "";
  editingUser = null;
});

// Branch names come from the <option>s in the form: {"1": "Sydney", ...}
const BRANCHES = Object.fromEntries(
  [...form.elements.branch_id.options].map((o) => [o.value, o.text]));
const ROLE_LABELS = { noble: "Admin", commoner: "User" };

// The text shown in a cell (the data itself is unchanged)
function display(user, col) {
  if (col === "branch_id") {
    const name = BRANCHES[user.branch_id];
    return name ? `${user.branch_id}: ${name}` : "—";
  }
  if (col === "role") return ROLE_LABELS[user.role] ?? user.role;
  if (col === "status") return user.is_active ? "Active" : "Deactivated";
  return String(user[col]);
}

// Small popup that closes itself, like the stock page's
const successDialog = document.getElementById("success-dialog");
let successTimer;

function showSuccess(text) {
  document.getElementById("success-message").textContent = text;
  successDialog.showModal();
  clearTimeout(successTimer);
  successTimer = setTimeout(() => successDialog.close(), 1500);
}

let users = [];
let sortColumn = "id";
let ascending = true;


// Filter, sort and draw the table
function render() {
  const query = search.value.trim().toLowerCase();
  const rows = users.filter((u) =>
    (showInactive.checked || u.is_active) &&
    COLUMNS.some((col) => display(u, col).toLowerCase().includes(query)));
  rows.sort((a, b) => {
    // active users always on top, whichever way the column is sorted
    if (a.is_active !== b.is_active) return a.is_active ? -1 : 1;
    const result = String(a[sortColumn]).localeCompare(
      String(b[sortColumn]), undefined, { numeric: true });
    return ascending ? result : -result;
  });

  body.replaceChildren();
  for (const user of rows) {
    const tr = body.insertRow();
    if (!user.is_active) tr.classList.add("inactive");
    for (const col of COLUMNS) tr.insertCell().textContent = display(user, col);
    const actions = tr.insertCell();
    if (user.role === "noble") continue;  // no buttons on the admin row

    if (!user.is_active) {
      const reactivateButton = document.createElement("button");
      reactivateButton.textContent = "Reactivate";
      reactivateButton.className = "secondary";
      reactivateButton.addEventListener("click", () => reactivateUser(user));
      actions.appendChild(reactivateButton);
      continue;
    }

    const editButton = document.createElement("button");
    editButton.textContent = "Edit";
    editButton.className = "secondary";
    editButton.addEventListener("click", () => openEdit(user));
    actions.appendChild(editButton);

    const deactivateButton = document.createElement("button");
    deactivateButton.textContent = "Deactivate";
    deactivateButton.addEventListener("click", () => deactivateUser(user));
    actions.appendChild(deactivateButton);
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

async function deactivateUser(user) {
  if (!confirm(`Deactivate ${user.name}?`)) return;
  try {
    await request(`/api/users/${user.id}`, { method: "DELETE" });
    statusText.textContent = "";
    showSuccess(`✓ ${user.name} deactivated`);
    await loadUsers();
  } catch (error) {
    statusText.textContent = error.message;
  }
}

async function reactivateUser(user) {
  try {
    await request(`/api/users/${user.id}/restore`, { method: "PATCH" });
    statusText.textContent = "";
    showSuccess(`✓ ${user.name} reactivated`);
    await loadUsers();
  } catch (error) {
    statusText.textContent = error.message;
  }
}

// Add or edit a user
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form));
  data.branch_id = Number(data.branch_id);

  let url = "/api/users";
  let method = "POST";
  if (editingUser) {
    url = `/api/users/${editingUser.id}`;
    method = "PATCH";
    if (data.password === "") delete data.password;  // keep old password
  }

  try {
    await request(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    const message = editingUser
      ? `✓ ${data.name} updated` : `✓ ${data.name} added`;
    dialog.close();
    statusText.textContent = "";
    showSuccess(message);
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
showInactive.addEventListener("change", render);
loadUsers().catch((error) => (statusText.textContent = error.message));