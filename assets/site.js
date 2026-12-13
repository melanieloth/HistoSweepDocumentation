"use strict";

document.documentElement.classList.add("js");

const menuButton = document.querySelector(".menu-toggle");
const sidebar = document.querySelector("#site-nav");
function setMenu(open) {
  menuButton.setAttribute("aria-expanded", String(open));
  menuButton.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
  sidebar.classList.toggle("open", open);
}
menuButton.addEventListener("click", () => setMenu(!sidebar.classList.contains("open")));
document.addEventListener("click", event => {
  if (!sidebar.contains(event.target) && !menuButton.contains(event.target)) setMenu(false);
});
sidebar.addEventListener("click", event => {
  if (event.target.closest("a")) setMenu(false);
});
window.matchMedia("(min-width: 851px)").addEventListener("change", () => setMenu(false));

const gridButton = document.querySelector(".grid-toggle");
if (gridButton) {
  const image = document.querySelector(".detail-field img");
  const originalSrc = image.getAttribute("src");
  const originalAlt = image.alt;
  gridButton.addEventListener("click", () => {
    const showGrid = gridButton.getAttribute("aria-pressed") !== "true";
    image.src = showGrid ? (image.dataset.gridSrc || "assets/demo-grid.jpg") : originalSrc;
    image.alt = originalAlt + (showGrid ? " Grid lines mark the 16 by 16 pixel patches." : "");
    gridButton.setAttribute("aria-pressed", String(showGrid));
  });
}

const dialog = document.querySelector("#search-dialog");
const queryInput = dialog.querySelector("input");
const results = dialog.querySelector(".search-results");
const count = dialog.querySelector(".search-count");
const indexed = window.HISTOSWEEP_SEARCH || [];

function renderResults() {
  const terms = queryInput.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  const matches = [];
  for (const entry of indexed) {
    if (!terms.length && entry.section) continue;
    const title = (entry.page + " " + entry.section).toLowerCase();
    const content = entry.text.toLowerCase();
    if (!terms.every(term => title.includes(term) || content.includes(term))) continue;
    const score = terms.reduce((sum, term) => sum + (title.includes(term) ? 5 : 0), 0);
    matches.push({entry, score});
  }
  matches.sort((a, b) => b.score - a.score);
  results.replaceChildren();
  count.textContent = terms.length
    ? (matches.length ? matches.length + (matches.length === 1 ? " match" : " matches") : "No matches. Try a filename or a shorter term.")
    : "Browse all pages";

  for (const {entry} of matches) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    const heading = document.createElement("strong");
    const snippet = document.createElement("small");
    link.href = entry.url;
    heading.textContent = entry.section ? entry.page + " / " + entry.section : entry.page;
    const text = entry.text;
    const firstMatch = terms.length ? text.toLowerCase().indexOf(terms[0]) : 0;
    const start = Math.max(0, firstMatch - 32);
    snippet.textContent = (start ? "…" : "") + text.slice(start, start + 135) + (text.length > start + 135 ? "…" : "");
    link.append(heading, snippet);
    item.append(link);
    results.append(item);
  }
}

function openSearch() {
  if (dialog.open) return;
  setMenu(false);
  queryInput.value = "";
  renderResults();
  dialog.showModal();
  queryInput.focus();
}
document.querySelector(".search-open").addEventListener("click", openSearch);
dialog.querySelector(".close-search").addEventListener("click", () => dialog.close());
dialog.addEventListener("click", event => {
  if (event.target === dialog && !event.target.closest(".dialog-head")) {
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  }
  if (event.target.closest(".search-results a")) dialog.close();
});
queryInput.addEventListener("input", renderResults);
queryInput.addEventListener("keydown", event => {
  const first = results.querySelector("a");
  if (!first) return;
  if (event.key === "Enter") { event.preventDefault(); first.click(); }
  if (event.key === "ArrowDown") { event.preventDefault(); first.focus(); }
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && sidebar.classList.contains("open")) {
    setMenu(false);
    menuButton.focus();
  }
  const typing = event.target.closest("input, textarea, [contenteditable=true]");
  if ((!typing && event.key === "/") || ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k")) {
    event.preventDefault();
    openSearch();
  }
});

for (const table of document.querySelectorAll("#doc-body table")) {
  const wrapper = document.createElement("div");
  wrapper.className = "table-scroll";
  table.before(wrapper);
  wrapper.append(table);
}

function legacyCopy(text) {
  const area = document.createElement("textarea");
  area.value = text;
  area.style.position = "fixed";
  area.style.opacity = "0";
  document.body.append(area);
  area.select();
  const copied = document.execCommand("copy");
  area.remove();
  return copied;
}
for (const pre of document.querySelectorAll("#doc-body pre")) {
  const wrapper = document.createElement("div");
  const button = document.createElement("button");
  wrapper.className = "code-wrap";
  button.type = "button";
  button.className = "copy";
  button.textContent = "Copy";
  button.setAttribute("aria-label", "Copy code");
  pre.before(wrapper);
  wrapper.append(pre, button);
  button.addEventListener("click", async () => {
    const text = (pre.querySelector("code") || pre).textContent;
    let copied = false;
    try {
      await navigator.clipboard.writeText(text);
      copied = true;
    } catch {
      copied = legacyCopy(text);
    }
    button.textContent = copied ? "Copied" : "Select code";
    if (!copied) {
      const range = document.createRange();
      range.selectNodeContents(pre);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
    }
    window.setTimeout(() => { button.textContent = "Copy"; }, 1700);
  });
}
