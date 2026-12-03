/* StockMind AI - frontend logic (plain JavaScript + Chart.js) */

// ---------- small helpers ----------
const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const inr = (n) => "₹" + Number(n).toLocaleString("en-IN", { maximumFractionDigits: 0 });
const STATUS = { in_stock: "In Stock", low_stock: "Low Stock", out_of_stock: "Out of Stock" };
const BLUE = "#2563eb", PURPLE = "#8b5cf6", GREEN = "#16a34a", ORANGE = "#f59e0b", RED = "#dc2626";

async function api(url, options = {}) {
  const res = await fetch(url, { headers: { "Content-Type": "application/json" }, ...options });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || "Something went wrong. Please try again.");
  return data;
}
const post = (url, body) => api(url, { method: "POST", body: JSON.stringify(body) });

let toastTimer;
function toast(message, isError = false) {
  const t = $("#toast");
  t.textContent = message;
  t.className = "toast show" + (isError ? " err" : "");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (t.className = "toast"), 3200);
}

const charts = {};
function drawChart(id, config) {
  if (charts[id]) charts[id].destroy();
  config.options = { responsive: true, maintainAspectRatio: false, ...(config.options || {}) };
  charts[id] = new Chart($("#" + id), config);
}
const statusPill = (s) => `<span class="pill ${s}">${STATUS[s]}</span>`;

// Reveal the visible page in small, scroll-triggered groups.
const revealObserver = "IntersectionObserver" in window
  ? new IntersectionObserver((entries) => entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-visible");
        revealObserver.unobserve(entry.target);
      }
    }), { threshold: 0.12, rootMargin: "0px 0px -4% 0px" })
  : null;
function revealPage(name) {
  const page = $("#page-" + name);
  if (!page) return;
  page.querySelectorAll(".dashboard-hero, .page-head, .stat, .panel").forEach((item, index) => {
    if (item.classList.contains("reveal-in")) return;
    item.classList.add("reveal-in");
    item.style.setProperty("--reveal-delay", `${Math.min(index % 4, 3) * 65}ms`);
    if (revealObserver) revealObserver.observe(item);
    else item.classList.add("is-visible");
  });
}

// ---------- navigation ----------
const loaders = {
  dashboard: loadDashboard, products: loadProducts, stock: loadStock,
  prediction: loadPrediction, reports: loadReports,
};

function showPage(name) {
  $$(".page").forEach((p) => p.classList.toggle("active", p.id === "page-" + name));
  $$(".nav-link").forEach((l) => l.classList.toggle("active", l.dataset.page === name));
  closeMenu();
  window.scrollTo(0, 0);
  revealPage(name);
  return loaders[name]();
}
$$(".nav-link").forEach((l) => l.addEventListener("click", (e) => { e.preventDefault(); showPage(l.dataset.page); }));
$$("[data-goto]").forEach((l) => l.addEventListener("click", (e) => {
  e.preventDefault();
  if (l.dataset.status) $("#filterStatus").value = l.dataset.status;
  showPage(l.dataset.goto);
}));

const openMenu = () => {
  $("#sidebar").classList.add("open");
  $("#sidebar").setAttribute("aria-hidden", "false");
  $("#backdrop").classList.add("show");
  $("#menuBtn").setAttribute("aria-expanded", "true");
  $("#menuBtn").setAttribute("aria-label", "Close menu");
};
const closeMenu = () => {
  $("#sidebar").classList.remove("open");
  $("#sidebar").setAttribute("aria-hidden", "true");
  $("#backdrop").classList.remove("show");
  $("#menuBtn").setAttribute("aria-expanded", "false");
  $("#menuBtn").setAttribute("aria-label", "Open menu");
};
$("#menuBtn").addEventListener("click", () => $("#sidebar").classList.contains("open") ? closeMenu() : openMenu());
$("#backdrop").addEventListener("click", closeMenu);
closeMenu();
window.addEventListener("resize", closeMenu);

// ---------- dashboard ----------
let dash = null, analyticsTab = "sales";

async function loadDashboard() {
  try {
    dash = await api("/api/dashboard");
  } catch (e) { return toast(e.message, true); }
  const c = dash.cards;
  $("#cTotal").textContent = c.total_products;
  $("#cStock").textContent = c.available_stock.toLocaleString("en-IN");
  $("#cLow").textContent = c.low_stock;
  $("#cOut").textContent = c.out_of_stock;
  updateBell(c.low_stock + c.out_of_stock);

  const lowItems = dash.low_stock_items;
  $("#lowList").innerHTML = lowItems.length || dash.out_of_stock_items.length
    ? [...dash.out_of_stock_items.map((p) => alertRow(p, "Out of stock", "out_of_stock")),
       ...lowItems.map((p) => alertRow(p, `Stock: ${p.quantity} | Min: ${p.min_stock}`, "low_stock"))].slice(0, 6).join("")
    : '<div class="empty">All products are well stocked. 🎉</div>';

  $("#recentBody").innerHTML = dash.recent_transactions.map((t) =>
    `<tr><td>${esc(t.product_name)}</td><td><span class="pill ${t.type}">${t.type === "IN" ? "Stock in" : "Stock out"}</span></td>
     <td>${t.quantity}</td><td>${esc(t.date)}</td><td>${esc(t.note)}</td></tr>`).join("") || '<tr><td colspan="5" class="empty">No transactions yet.</td></tr>';

  const s = dash.by_status, total = c.total_products || 1;
  drawChart("summaryChart", {
    type: "doughnut",
    data: { labels: ["In Stock", "Low Stock", "Out of Stock"], datasets: [{ data: [s.in_stock, s.low_stock, s.out_of_stock], backgroundColor: [BLUE, ORANGE, RED], borderWidth: 0 }] },
    options: { cutout: "68%", plugins: { legend: { display: false } } },
  });
  const pct = (n) => Math.round((n / total) * 100) + "%";
  $("#summaryLegend").innerHTML =
    `<span><i style="background:${BLUE}"></i>In stock ${pct(s.in_stock)}</span><span><i style="background:${ORANGE}"></i>Low ${pct(s.low_stock)}</span><span><i style="background:${RED}"></i>Out ${pct(s.out_of_stock)}</span>`;
  drawAnalytics();
}

function alertRow(p, text, status) {
  return `<div class="alert-item"><div class="info"><b>${esc(p.name)}</b><small>${esc(text)}</small></div><span class="pill ${status}">${status === "out_of_stock" ? "Out" : "Low Stock"}</span></div>`;
}

function drawAnalytics() {
  if (!dash) return;
  const sales = dash.sales;
  let config;
  if (analyticsTab === "sales") {
    const labels = [...sales.months, ...sales.future_months];
    const pad = sales.future_months.map(() => null);
    config = {
      type: "line",
      data: { labels, datasets: [
        { label: "Sales (units)", data: [...sales.total_history, ...pad], borderColor: BLUE, backgroundColor: "rgba(37,99,235,.12)", fill: true, tension: .3 },
        { label: "Predicted demand", data: [...sales.total_fitted, ...sales.total_forecast], borderColor: PURPLE, borderDash: [6, 5], pointStyle: "rectRot", tension: .3 },
      ] },
      options: { scales: { y: { beginAtZero: true } } },
    };
  } else if (analyticsTab === "stock") {
    const cats = Object.keys(dash.stock_by_category);
    config = { type: "bar", data: { labels: cats, datasets: [{ label: "Units in stock", data: cats.map((k) => dash.stock_by_category[k]), backgroundColor: BLUE, borderRadius: 6 }] },
      options: { plugins: { legend: { display: false } } } };
  } else {
    config = { type: "bar", data: { labels: dash.top_demand.map((d) => d.name), datasets: [{ label: `Predicted demand (${dash.forecast_month})`, data: dash.top_demand.map((d) => d.next_month), backgroundColor: PURPLE, borderRadius: 6 }] } };
  }
  drawChart("analyticsChart", config);
}
$$("#analyticsTabs button").forEach((b) => b.addEventListener("click", () => {
  analyticsTab = b.dataset.tab;
  $$("#analyticsTabs button").forEach((x) => x.classList.toggle("active", x === b));
  drawAnalytics();
}));

function updateBell(count) {
  $("#bellBadge").textContent = count;
  $("#bellBadge").hidden = !count;
}
$("#bell").addEventListener("click", async () => {
  await showPage("dashboard");
  $("#lowPanel").scrollIntoView({ behavior: "smooth", block: "center" });
});

// ---------- products ----------
let searchTimer;
$("#globalSearch").addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    if (!$("#page-products").classList.contains("active")) showPage("products"); else loadProducts();
  }, 300);
});
["filterCategory", "filterStatus"].forEach((id) => $("#" + id).addEventListener("change", loadProducts));
$("#clearFilters").addEventListener("click", () => {
  $("#filterCategory").value = ""; $("#filterStatus").value = ""; $("#globalSearch").value = "";
  loadProducts();
});

async function loadProducts() {
  const params = new URLSearchParams({ q: $("#globalSearch").value, category: $("#filterCategory").value, status: $("#filterStatus").value });
  try {
    const { products, categories } = await api("/api/products?" + params);
    const current = $("#filterCategory").value;
    $("#filterCategory").innerHTML = '<option value="">All categories</option>' + categories.map((c) => `<option ${c === current ? "selected" : ""}>${esc(c)}</option>`).join("");
    $("#categoryList").innerHTML = categories.map((c) => `<option value="${esc(c)}">`).join("");
    $("#productsBody").innerHTML = products.map((p) =>
      `<tr><td>${p.id}</td><td><b>${esc(p.name)}</b></td><td>${esc(p.category)}</td><td>${esc(p.supplier) || "–"}</td>
       <td>${p.quantity}</td><td>${p.min_stock}</td><td>${p.price.toLocaleString("en-IN")}</td><td>${statusPill(p.status)}</td>
       <td class="actions"><button class="act" title="Edit" aria-label="Edit ${esc(p.name)}" data-edit='${esc(JSON.stringify(p))}'>✏️</button>
       <button class="act del" title="Delete" aria-label="Delete ${esc(p.name)}" data-del="${p.id}" data-name="${esc(p.name)}">🗑️</button></td></tr>`).join("")
      || '<tr><td colspan="9" class="empty">No products match your search. Try clearing the filters.</td></tr>';
  } catch (e) { toast(e.message, true); }
}

$("#productsBody").addEventListener("click", async (e) => {
  const edit = e.target.closest("[data-edit]"), del = e.target.closest("[data-del]");
  if (edit) openProductDialog(JSON.parse(edit.dataset.edit));
  if (del && confirm(`Delete "${del.dataset.name}"? Its transaction history will also be removed.`)) {
    try { await api("/api/products/" + del.dataset.del, { method: "DELETE" }); toast("Product deleted."); loadProducts(); }
    catch (err) { toast(err.message, true); }
  }
});

const dialog = $("#productDialog");
function openProductDialog(p = null) {
  $("#productForm").reset();
  $("#formError").textContent = "";
  $("#dialogTitle").textContent = p ? "Edit Product" : "Add Product";
  $("#pId").value = p ? p.id : "";
  if (p) {
    $("#pName").value = p.name; $("#pCategory").value = p.category; $("#pQty").value = p.quantity;
    $("#pMin").value = p.min_stock; $("#pPrice").value = p.price; $("#pSupplier").value = p.supplier;
  } else { $("#pMin").value = 10; }
  dialog.showModal();
}
$("#addProductBtn").addEventListener("click", () => openProductDialog());
$("#heroAddProduct").addEventListener("click", () => $("#addProductBtn").click());
$("#cancelDialog").addEventListener("click", () => dialog.close());

$("#productForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = $("#pId").value;
  const body = {
    name: $("#pName").value, category: $("#pCategory").value, quantity: $("#pQty").value,
    min_stock: $("#pMin").value, price: $("#pPrice").value, supplier: $("#pSupplier").value,
  };
  try {
    const res = id ? await api("/api/products/" + id, { method: "PUT", body: JSON.stringify(body) }) : await post("/api/products", body);
    dialog.close(); toast(res.message); loadProducts();
  } catch (err) { $("#formError").textContent = err.message; }
});

// ---------- stock management ----------
async function loadStock() {
  try {
    const [{ products }, { transactions }] = await Promise.all([api("/api/products"), api("/api/transactions?limit=100")]);
    const selected = $("#txProduct").value;
    $("#txProduct").innerHTML = products.map((p) => `<option value="${p.id}">${esc(p.name)} (stock: ${p.quantity})</option>`).join("");
    if (selected) $("#txProduct").value = selected;
    $("#txBody").innerHTML = transactions.map((t) =>
      `<tr><td>${esc(t.date)}</td><td>${esc(t.product_name)}</td><td><span class="pill ${t.type}">${t.type === "IN" ? "Stock in" : "Stock out"}</span></td><td>${t.quantity}</td><td>${esc(t.note)}</td></tr>`).join("");
  } catch (e) { toast(e.message, true); }
}
$("#txForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const res = await post("/api/transactions", {
      product_id: $("#txProduct").value, type: $("#txType").value, quantity: $("#txQty").value, note: $("#txNote").value,
    });
    toast(res.message); $("#txQty").value = ""; $("#txNote").value = "";
    loadStock();
  } catch (err) { toast(err.message, true); }
});

// ---------- demand prediction ----------
async function loadPrediction() {
  try {
    const d = await api("/api/predictions");
    const labels = [...d.months, ...d.future_months], pad = d.future_months.map(() => null);
    drawChart("predChart", {
      type: "line",
      data: { labels, datasets: [
        { label: "Actual sales (units)", data: [...d.total_history, ...pad], borderColor: BLUE, backgroundColor: "rgba(37,99,235,.12)", fill: true, tension: .3 },
        { label: "Model / predicted demand", data: [...d.total_fitted, ...d.total_forecast], borderColor: PURPLE, borderDash: [6, 5], tension: .3 },
      ] },
      options: { scales: { y: { beginAtZero: true } } },
    });
    $("#predMonth").textContent = "Forecast month: " + d.future_months[0];
    $("#predHead").textContent = "Predicted demand (" + d.future_months[0] + ")";
    const cls = { 0: ["urgent", "Reorder urgently"], 1: ["soon", "Reorder soon"], 2: ["ok", "Stock is sufficient"] };
    $("#predBody").innerHTML = d.products.map((p) =>
      `<tr><td><b>${esc(p.name)}</b></td><td>${p.quantity}</td><td>${p.min_stock}</td><td>${p.next_month}</td>
       <td>${p.reorder_qty || "–"}</td><td><span class="pill ${cls[p.priority][0]}">${cls[p.priority][1]}</span></td></tr>`).join("");
  } catch (e) { toast(e.message, true); }
}

// ---------- reports ----------
async function loadReports() {
  try {
    const r = await api("/api/reports");
    $("#rValue").textContent = inr(r.total_value);
    $("#rUnits").textContent = r.monthly_sales.units.reduce((a, b) => a + b, 0).toLocaleString("en-IN");
    drawChart("trendChart", {
      type: "bar",
      data: { labels: r.monthly_sales.months, datasets: [{ label: "Units sold", data: r.monthly_sales.units, backgroundColor: BLUE, borderRadius: 6 }] },
      options: { plugins: { legend: { display: false } } },
    });
    const cats = Object.keys(r.valuation_by_category);
    drawChart("valueChart", {
      type: "doughnut",
      data: { labels: cats, datasets: [{ data: cats.map((c) => r.valuation_by_category[c]), backgroundColor: [BLUE, PURPLE, GREEN, ORANGE, RED, "#06b6d4", "#64748b"], borderWidth: 0 }] },
      options: { plugins: { legend: { position: "right" }, tooltip: { callbacks: { label: (c) => ` ${c.label}: ${inr(c.parsed)}` } } } },
    });
    $("#topBody").innerHTML = r.top_selling.map((t) => `<tr><td>${esc(t.name)}</td><td>${t.units_12m}</td></tr>`).join("");
    $("#slowBody").innerHTML = r.slow_moving.map((t) => `<tr><td>${esc(t.name)}</td><td>${t.units_3m}</td><td>${t.quantity}</td></tr>`).join("");
    $("#stockReportBody").innerHTML = r.stock_report.map((p) =>
      `<tr><td>${esc(p.name)}</td><td>${esc(p.category)}</td><td>${p.quantity}</td><td>${p.price.toLocaleString("en-IN")}</td><td>${p.value.toLocaleString("en-IN")}</td><td>${statusPill(p.status)}</td></tr>`).join("");
  } catch (e) { toast(e.message, true); }
}

// ---------- AI chatbot ----------
function addMessage(text, who) {
  const m = document.createElement("div");
  m.className = "msg " + who;
  m.textContent = text;
  $("#chatLog").appendChild(m);
  $("#chatLog").scrollTop = $("#chatLog").scrollHeight;
  return m;
}
async function ask(question) {
  question = question.trim();
  if (!question) return;
  addMessage(question, "user");
  const typing = addMessage("Thinking…", "bot");
  try {
    typing.textContent = (await post("/api/chat", { message: question })).reply;
  } catch (e) { typing.textContent = "Sorry, something went wrong: " + e.message; }
  $("#chatLog").scrollTop = $("#chatLog").scrollHeight;
}
$("#chatForm").addEventListener("submit", (e) => { e.preventDefault(); const q = $("#chatInput").value; $("#chatInput").value = ""; ask(q); });
$("#chips").addEventListener("click", (e) => { if (e.target.tagName === "BUTTON") ask(e.target.textContent); });
addMessage("Hello! 👋 How can I help you today? Try one of the questions below or type your own.", "bot");
function setAssistantOpen(open) {
  $("#assistantPanel").classList.toggle("open", open);
  $("#assistantPanel").setAttribute("aria-hidden", String(!open));
  $("#assistantLauncher").setAttribute("aria-expanded", String(open));
  if (open) $("#chatInput").focus();
}
$("#assistantLauncher").addEventListener("click", () => {
  setAssistantOpen(!$("#assistantPanel").classList.contains("open"));
});
$("#heroAskAI").addEventListener("click", () => {
  if (!$("#assistantPanel").classList.contains("open")) $("#assistantLauncher").click();
});
$("#assistantClose").addEventListener("click", () => {
  setAssistantOpen(false);
  $("#assistantLauncher").focus();
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    closeMenu();
    if ($("#assistantPanel").classList.contains("open")) setAssistantOpen(false);
  }
});

// ---------- start ----------
revealPage("dashboard");
const heroMorph = $("#heroMorph");
if (heroMorph && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const heroWords = ["clarity", "confidence", "control"];
  let heroWordIndex = 0;
  window.setInterval(() => {
    if (document.hidden) return;
    heroMorph.classList.add("is-changing");
    window.setTimeout(() => {
      heroWordIndex = (heroWordIndex + 1) % heroWords.length;
      heroMorph.textContent = heroWords[heroWordIndex];
      heroMorph.classList.remove("is-changing");
    }, 220);
  }, 3200);
}
loadDashboard();
