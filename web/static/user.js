const COLUMNS = ["id", "sku", "name", "available_quantity", "description", "category", "brand",
  "supplier_id", "supplier_name", "unit_price", "currency",
  "discontinued", "weight_kg", "tags", "updated_at", "branch_id"];

const head = document.getElementById("table-head");
const body = document.getElementById("table-body");
const search = document.getElementById("search");
const statusText = document.getElementById("status");
const refresh = document.getElementById("refresh");

let products = [];
let sortColumn = "id";
let ascending = true;

function format(value) {
  if (Array.isArray(value)) return value.join(", ");
  return String(value ?? "");
}

function render() {
  const query = search.value.trim().toLowerCase();

  // keep rows where any column contains the query
  const rows = products.filter((p) =>
    COLUMNS.some((col) => format(p[col]).toLowerCase().includes(query))
  );

  rows.sort((a, b) => {
    const result = format(a[sortColumn]).localeCompare(
      format(b[sortColumn]), undefined, { numeric: true });
    return ascending ? result : -result;
  });

  body.replaceChildren();
  for (const product of rows) {
    const tr = body.insertRow();
    for (const col of COLUMNS) {
      const cell = tr.insertCell();
      cell.textContent = format(product[col]);
      if (col === "available_quantity" && editing) {
        const pencil = document.createElement("button");
        pencil.textContent = "✎";
        pencil.title = "Edit quantity";
        pencil.addEventListener("click", () => openDialog(product));
        cell.append(" ", pencil);
      }
    }
  }
  statusText.textContent = `${rows.length} products`;
}

for (const col of COLUMNS) {
  const th = document.createElement("th");
  th.textContent = col.replaceAll("_", " ");
  th.addEventListener("click", () => {
    ascending = sortColumn === col ? !ascending : true;
    sortColumn = col;
    render();
  });
  head.appendChild(th);
}

search.addEventListener("input", render);

async function loadProducts() {
  refresh.disabled = true;
  statusText.textContent = "Loading...";
  try {
    const response = await fetch("/api/products");
    if (response.status === 401) {
      window.location.href = "/login";
      throw new Error("Please log in again.");
    }
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    products = await response.json();
    render();
  } catch (error) {
    console.error(error);
    statusText.textContent = "Could not load products.";
  } finally {
    refresh.disabled = false;
  }
}

refresh.addEventListener("click", loadProducts);

const toggle = document.getElementById("edit-toggle");
const dialog = document.getElementById("qty-dialog");
const form = document.getElementById("qty-form");
const preview = document.getElementById("qty-preview");
const confirmButton = document.getElementById("qty-confirm");
const successDialog = document.getElementById("success-dialog");
let editing = false;
let selected = null;
let successTimer;

if (toggle) {
  toggle.addEventListener("click", () => {
    editing = !editing;
    toggle.textContent = editing ? "Done editing" : "Edit quantities";
    render();
  });
}

function openDialog(product) {
  selected = product;
  form.reset();
  document.getElementById("qty-title").textContent = product.name;
  updatePreview();
  dialog.showModal();
}

function updatePreview() {
  const delta = form.elements.delta.value;
  const amount = Number(form.elements.amount.value);
  const current = selected.available_quantity;
  let result = amount; // "set"
  if (delta === "add") result = current + amount;
  if (delta === "reduce") result = current - amount;

  const filled = form.elements.amount.value !== "";
  preview.textContent = `Stock: ${current} → ${filled ? result : "?"}`;
  confirmButton.disabled = !filled || result < 0;
}

function showSuccess(text) {
  document.getElementById("success-message").textContent = text;
  successDialog.showModal();
  clearTimeout(successTimer);
  successTimer = setTimeout(() => successDialog.close(), 1500);
}

form.addEventListener("input", updatePreview);
document.getElementById("qty-cancel")
  .addEventListener("click", () => dialog.close());

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  confirmButton.disabled = true;
  try {
    const response = await fetch(
      `/api/products/${selected.id}/quantity`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          delta: form.elements.delta.value,
          amount: Number(form.elements.amount.value),
        }),
      });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);
    dialog.close();
    showSuccess(`✓ ${selected.name} stock is now ${data.quantity}`);
    await loadProducts();
  } catch (error) {
    preview.textContent = error.message;
    confirmButton.disabled = false;
  }
});

loadProducts();