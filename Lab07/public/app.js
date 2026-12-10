// AutoWorth PK - UI for the Lab 07 car price model.
// Page opens -> GET /options fills everything -> POST /predict -> show estimate, range and breakdown.
const $ = (id) => document.getElementById(id);
const fmt = (n) => Number(n).toLocaleString("en-PK");
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

let OPTIONS = null;

function segmented(container, name, values, selected) {
  container.innerHTML = values.map((v) =>
    `<label><input type="radio" name="${name}" value="${esc(v)}" ${v === selected ? "checked" : ""}><span>${esc(v)}</span></label>`).join("");
}
const radio = (name) => document.querySelector(`input[name="${name}"]:checked`).value;

function syncPair(num, range, out, suffix) {
  const update = (v) => { out.textContent = v ? fmt(v) + (suffix || "") : ""; };
  num.addEventListener("input", () => { range.value = num.value; update(num.value); });
  range.addEventListener("input", () => { num.value = range.value; update(range.value); });
  return update;
}

function showModelFacts() {
  const m = OPTIONS && OPTIONS.models.find((x) => x.name === $("model").value);
  $("model-facts").textContent = m
    ? `${m.brand} · ${fmt(m.ads)} ads in the data · median price Rs ${m.median_lakh} lakh`
    : "";
  document.querySelectorAll(".car-card").forEach((c) => c.classList.toggle("active", m && c.dataset.model === m.name));
}

function setError(msg) {
  $("result").innerHTML = `<div class="note err" role="alert">${esc(msg)}</div>`;
}

async function init() {
  try {
    const res = await fetch("/options");
    if (!res.ok) throw new Error("options returned HTTP " + res.status);
    OPTIONS = await res.json();
  } catch (e) {
    console.error("Could not load /options:", e);
    $("model").innerHTML = '<option value="">Could not load choices</option>';
    $("car-grid").innerHTML = '<p class="muted">Could not reach the service. Please refresh the page.</p>';
    return setError("Could not reach the service. Please refresh the page and try again.");
  }
  const o = OPTIONS, d = o.dataset;

  // welcome stats
  $("stats").innerHTML = [
    [fmt(d.ads), "ads in the data"], [fmt(d.car_models), "car models"], [d.brands, "brands"], [d.cities, "cities"],
  ].map(([b, s]) => `<li><b>${b}</b><span>${s}</span></li>`).join("");

  // popular cars
  $("car-grid").innerHTML = o.models.map((m) => `
    <button type="button" class="car-card" data-model="${esc(m.name)}">
      <span class="brand-tag">${esc(m.brand)}</span>
      <h3>${esc(m.label.replace(m.brand + " ", ""))}</h3>
      <div class="price">Rs ${m.median_lakh} <small>lakh median</small></div>
      <small>${fmt(m.ads)} ads · ${m.year_lo}–${m.year_hi}</small>
      <span class="go">Estimate this car →</span>
    </button>`).join("");
  document.querySelectorAll(".car-card").forEach((c) => c.addEventListener("click", () => {
    $("model").value = c.dataset.model; showModelFacts();
    $("estimate").scrollIntoView({ behavior: "smooth" }); $("year").focus({ preventScroll: true });
  }));

  // form
  $("model").innerHTML = '<option value="">Select a car…</option>' + o.models.map((m) => `<option value="${esc(m.name)}">${esc(m.label)}</option>`).join("");
  $("model").addEventListener("change", showModelFacts);
  $("city").innerHTML = o.cities.map((c) => `<option>${esc(c)}</option>`).join("");
  $("city").value = o.cities.includes("Karachi") ? "Karachi" : o.cities[0];
  segmented($("fuel-seg"), "fuel", o.fuels, o.fuels[0]);
  segmented($("cond-seg"), "condition", o.conditions, o.conditions[0]);

  for (const [id, lim] of [["year", o.year], ["km", o.km]]) {
    $(id).min = $(id + "-range").min = lim.min; $(id).max = $(id + "-range").max = lim.max;
  }
  $("year").placeholder = `${o.year.min}–${o.year.max}`; $("km").placeholder = `${fmt(o.km.min)}–${fmt(o.km.max)}`;
  syncPair($("year"), $("year-range"), $("year-out"), "")($("year").value);
  syncPair($("km"), $("km-range"), $("km-out"), " km")($("km").value);
  $("year-range").value = 2014; $("km-range").value = 85000;   // slider start (inputs stay empty until the user types)

  // "how it works" model facts
  const m = o.metrics;
  $("model-card").innerHTML = [
    [`${fmt(d.ads_used_for_model)}`, "ads used to train the model"],
    [`${m.test_mae_lakh} lakh`, "typical error (test MAE)"],
    [`${Math.round(m.test_r2 * 100)}%`, "of price variation explained (R²)"],
    [`${m.lab06_test_mae_lakh} → ${m.test_mae_lakh}`, "MAE: Lab 06 model → with condition & city"],
  ].map(([b, s]) => `<div><b>${b}</b><span>${s}</span></div>`).join("");
}

function renderResult(r) {
  const lo = r.range_lakh[0], hi = r.range_lakh[1], est = r.estimate_lakh;
  const max = hi * 1.25, pct = (v) => Math.max(0, Math.min(100, (v / max) * 100));
  const rows = r.breakdown || [];
  const top = Math.max(...rows.map((x) => Math.abs(x.lakh)), 0.01);
  const bk = rows.map((x, i) => {
    const w = (Math.abs(x.lakh) / top) * 100, cls = i === 0 ? "" : x.lakh >= 0 ? "pos" : "neg";
    const color = i === 0 ? "var(--blue)" : x.lakh >= 0 ? "var(--good)" : "var(--bad)";
    const sign = i === 0 ? "" : x.lakh >= 0 ? "+" : "−";
    return `<div class="bk-row"><span>${esc(x.label)}</span><div class="bk-bar"><i style="left:0;width:${w}%;background:${color}"></i></div><b class="${cls}">${sign}${Math.abs(x.lakh).toFixed(2)}</b></div>`;
  }).join("");
  const c = r.car;
  $("result").innerHTML = `
    <div class="res-top">
      <span class="chip">${esc(c.label)}</span><span class="chip">${c.year}</span><span class="chip">${fmt(c.km)} km</span>
      <span class="chip">${esc(c.fuel)}</span><span class="chip">${esc(c.condition)}</span><span class="chip">${esc(c.city)}</span>
    </div>
    <p class="muted" style="margin:0">Estimated price</p>
    <p class="big">Rs ${fmt(r.estimate_pkr)}</p>
    <p class="lakh">≈ ${est} lakh ${esc(r.currency)}</p>
    <div class="rangebar" role="img" aria-label="Typical range ${lo} to ${hi} lakh"><i style="left:${pct(lo)}%;width:${pct(hi) - pct(lo)}%"></i><em style="left:${pct(est)}%"></em></div>
    <div class="rangelbl"><span>Rs ${fmt(r.range_pkr[0])}</span><span>typical range</span><span>Rs ${fmt(r.range_pkr[1])}</span></div>
    ${rows.length ? `<div class="bk"><h4>What makes up this price (lakh PKR)</h4>${bk}</div>` : ""}
    ${r.warning ? `<div class="note warn" role="status">${esc(r.warning)}</div>` : ""}`;
}

$("car-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const year = +$("year").value, km = +$("km").value;
  if (!$("model").value) return setError("Please choose a car model.");
  if (!year || year < +$("year").min || year > +$("year").max) return setError(`Year must be between ${$("year").min} and ${$("year").max}.`);
  if (!km || km < +$("km").min || km > +$("km").max) return setError(`Mileage must be between ${fmt($("km").min)} and ${fmt($("km").max)} km.`);

  const btn = $("submit"); btn.disabled = true; btn.textContent = "Estimating…";
  try {
    const res = await fetch("/predict", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ model: $("model").value, year, km, fuel: radio("fuel"), condition: radio("condition"), city: $("city").value }),
    });
    const data = await res.json();
    if (!res.ok) {
      const dt = data.detail;
      return setError(Array.isArray(dt) ? dt.map((x) => x.msg).join("; ") : dt || "Request failed.");
    }
    renderResult(data);
    if (window.matchMedia("(max-width: 900px)").matches) $("result").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (e) {
    setError("Could not reach the service. Please check your connection and try again.");
  } finally {
    btn.disabled = false; btn.textContent = "Estimate price";
  }
});

init();
