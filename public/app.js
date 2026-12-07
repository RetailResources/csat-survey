import { filterRows, sortRows, formatDate } from "./lib.js";

const columns = [
  ["district", "District"], ["location", "Location"],
  ["timestamp", "Interaction Timestamp (-08:00 GMT)"], ["store", "Store"],
  ["representative", "Representative"], ["score", "Customer Satisfaction"],
  ["resolution", "Resolution"], ["feedback", "Customer Feedback"],
];
const labels = { region: "Regions", district: "Districts", store: "Stores", representative: "Representatives", score: "Customer Satisfaction" };
const filters = [...document.querySelectorAll(".multi-filter")];
const state = { rows: [], key: "timestamp", direction: -1 };
const $ = (id) => document.getElementById(id);

function render() {
  const selected = Object.fromEntries(filters.map((filter) => {
    const values = [...filter.querySelectorAll("input:checked")].map((input) => input.value);
    filter.querySelector("summary").textContent = `${labels[filter.dataset.key]}${values.length ? ` (${values.length})` : ""}`;
    return [filter.dataset.key, values];
  }));
  const rows = sortRows(filterRows(state.rows, selected), state.key, state.direction);
  $("count").textContent = `${rows.length.toLocaleString()} responses`;
  $("head").replaceChildren(...columns.map(([key, label]) => {
    const th = document.createElement("th");
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label + (state.key === key ? (state.direction === 1 ? " ▲" : " ▼") : "");
    th.setAttribute("aria-sort", state.key === key ? (state.direction === 1 ? "ascending" : "descending") : "none");
    button.addEventListener("click", () => {
      state.direction = state.key === key ? -state.direction : 1;
      state.key = key;
      render();
    });
    th.append(button);
    return th;
  }));
  const fragment = document.createDocumentFragment();
  for (const row of rows) {
    const tr = document.createElement("tr");
    for (const [key] of columns) {
      const td = document.createElement("td");
      if (key === "feedback") td.className = "feedback";
      const value = row[key];
      td.textContent = value === null || value === "" ? "—" : key === "timestamp" ? formatDate(value) : String(value);
      tr.append(td);
    }
    fragment.append(tr);
  }
  $("body").replaceChildren(fragment);
}

function populateFilters() {
  for (const filter of filters) {
    const key = filter.dataset.key;
    const values = key === "score" ? Array.from({ length: 11 }, (_, i) => String(i)) :
      [...new Set(state.rows.map((row) => row[key]).filter(Boolean))].sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
    if (key === "region" && !values.some((value) => value.toUpperCase() === "CENTRAL")) values.unshift("CENTRAL");
    for (const value of values) {
      const label = document.createElement("label");
      const input = document.createElement("input");
      input.type = "checkbox";
      input.value = value;
      input.checked = key === "region" && value.toUpperCase() === "CENTRAL";
      input.addEventListener("change", render);
      label.append(input, document.createTextNode(value));
      filter.querySelector(".multi-options").append(label);
    }
  }
}

$("clear").addEventListener("click", () => {
  for (const input of document.querySelectorAll(".multi-filter input")) input.checked = false;
  render();
});

try {
  const response = await fetch("data/csat.json");
  if (!response.ok) throw new Error(`Data request failed (${response.status}). Run the workbook converter before starting the app.`);
  const data = await response.json();
  state.rows = data.rows;
  $("data-through").textContent = `Report date: ${formatDate(data.reportDate)}`;
  populateFilters();
  render();
} catch (error) {
  $("message").textContent = `Unable to load survey data: ${error.message}`;
}
