const COLUMNS = ["id", "sku", "name", "description", "category", "brand",
  "supplier_id", "supplier_name", "unit_price", "currency",
  "discontinued", "weight_kg", "tags", "updated_at", "available_quantity", "branch_id"];

const head = document.getElementById("table-head");
const body = document.getElementById("table-body");
const search = document.getElementById("search");
const statusText = document.getElementById("status");
const refresh = document.getElementById("refresh");
const user_branch_id = 1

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
      tr.insertCell().textContent = format(product[col]);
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
    const response = await fetch(`/api/products/${user_branch_id}`);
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

loadProducts();