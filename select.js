const grid = document.querySelector(".ritz .waffle");
const nameBox = document.querySelector(".fx .cell");
const fxText = document.querySelector(".fx .cell ~ span:last-child");
let marked = [];

function overlaps(a, b, axis) {
  const [lo, hi] = axis === "x" ? ["left", "right"] : ["top", "bottom"];
  return a[lo] < b[hi] - 1 && a[hi] > b[lo] + 1;
}

function headersFor(cell) {
  const box = cell.getBoundingClientRect();
  const cols = [...grid.querySelectorAll("thead th:not(.row-header)")].filter((th) => overlaps(th.getBoundingClientRect(), box, "x"));
  const rows = [...grid.querySelectorAll("tbody th")].filter((th) => overlaps(th.getBoundingClientRect(), box, "y"));
  return { cols, rows };
}

function select(cell) {
  marked.forEach((el) => el.classList.remove("sel", "sel-head"));
  const { cols, rows } = headersFor(cell);
  cell.classList.add("sel");
  [...cols, ...rows].forEach((th) => th.classList.add("sel-head"));
  marked = [cell, ...cols, ...rows];
  if (cols[0] && rows[0] && nameBox) nameBox.textContent = cols[0].textContent + rows[0].textContent;
  if (fxText) fxText.textContent = cell.textContent.trim();
}

if (grid) {
  grid.addEventListener("click", (e) => {
    const cell = e.target.closest("td");
    if (cell && grid.contains(cell)) select(cell);
  });
  const first = grid.querySelector("tbody td");
  if (first) select(first);
}
