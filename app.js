const API = "/api/items";
const $ = (id) => document.getElementById(id);

async function loadMeta() {
  const res = await fetch("/api/meta");
  const meta = await res.json();
  for (const c of meta.categories) {
    const o = document.createElement("option"); o.value = c; o.textContent = c;
    $("category").appendChild(o);
  }
  for (const loc of meta.locations) {
    const o1 = document.createElement("option"); o1.value = loc; o1.textContent = loc;
    $("location").appendChild(o1);
    const o2 = document.createElement("option"); o2.value = loc; o2.textContent = loc;
    $("f-place").appendChild(o2);
  }
}

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
}

async function loadItems() {
  const params = new URLSearchParams();
  if ($("q").value.trim()) params.set("q", $("q").value.trim());
  if ($("f-type").value) params.set("type", $("f-type").value);
  if ($("f-place").value) params.set("place", $("f-place").value);
  if ($("f-date").value) params.set("date", $("f-date").value);
  if (!$("f-returned").checked) params.set("status", "open");
  try {
    const res = await fetch(`${API}?${params}`);
    if (!res.ok) throw new Error("server error " + res.status);
    const items = await res.json();
    $("load-error").textContent = "";
    $("count").textContent = items.length ? `${items.length} item(s) shown` : "No items match — try clearing the filters.";
    $("items").innerHTML = items.map((it) => `
      <article class="item ${it.status === "returned" ? "returned" : ""}">
        <span class="badge ${it.type}">${it.type === "lost" ? "LOST" : "FOUND"}</span>
        ${it.status === "returned" ? '<span class="badge returned">RETURNED ✓</span>' : ""}
        <h3>${esc(it.title)}</h3>
        <p>${esc(it.description)}</p>
        <p class="meta">📍 ${esc(it.location)} · 📅 ${esc(it.date)} · ${esc(it.category)}</p>
        <p class="meta">Contact: ${esc(it.contact_name || "—")} · ${esc(it.contact_method)}</p>
        ${it.status === "open" ? `<button class="secondary" data-return="${it.id}">Mark returned</button>` : ""}
      </article>`).join("");
    document.querySelectorAll("[data-return]").forEach((b) => {
      b.addEventListener("click", async () => {
        if (!confirm("Mark this item as returned to its owner?")) return;
        const r = await fetch(`${API}/${b.dataset.return}/return`, { method: "PATCH" });
        if (r.ok) loadItems(); else alert("Could not mark returned: " + (await r.text()));
      });
    });
  } catch (e) {
    $("load-error").textContent = "Could not load items: " + e.message;
  }
}

$("item-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("form-error").textContent = ""; $("form-ok").textContent = "";
  const body = {
    type: $("type").value,
    title: $("title").value.trim(),
    description: $("description").value.trim(),
    category: $("category").value,
    location: $("location").value,
    date: $("date").value,
    contact_name: $("contact_name").value.trim(),
    contact_method: $("contact_method").value.trim(),
  };
  const res = await fetch(API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!res.ok) {
    let msg = "Could not post item.";
    try { const j = await res.json(); msg = (j.detail || []).map((d) => d.msg).join("; ") || j.detail || msg; } catch (_) {}
    $("form-error").textContent = msg;
    return;
  }
  $("form-ok").textContent = "Posted! Your item is now on the board.";
  e.target.reset();
  loadItems();
});

["q", "f-type", "f-place", "f-date", "f-returned"].forEach((id) =>
  $(id).addEventListener("input", loadItems));
$("clear-filters").addEventListener("click", () => {
  $("q").value = ""; $("f-type").value = ""; $("f-place").value = ""; $("f-date").value = ""; $("f-returned").checked = false;
  loadItems();
});

loadMeta().then(loadItems);

// Don't let the date picker offer future dates — the server rejects them,
// but the user should find out before submitting, not after.
$("date").max = new Date().toISOString().slice(0, 10);
$("f-date").max = new Date().toISOString().slice(0, 10);
