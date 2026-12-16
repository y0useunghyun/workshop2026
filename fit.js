const sheet = document.querySelector(".ritz .waffle");
const phone = matchMedia("(max-width: 760px)");
const ROWS_TO_MEASURE = 200;

function usedRight() {
  let right = 0;
  for (const row of [...sheet.rows].slice(0, ROWS_TO_MEASURE)) {
    for (const cell of row.cells) {
      if (cell.tagName === "TD" && (cell.textContent.trim() || cell.querySelector("img"))) {
        right = Math.max(right, cell.getBoundingClientRect().right);
      }
    }
  }
  return right;
}

function fit() {
  if (!sheet) return;
  sheet.style.zoom = "";
  if (!phone.matches) return;
  sheet.style.zoom = 1;
  const width = usedRight() - sheet.getBoundingClientRect().left;
  sheet.style.zoom = Math.min(1, innerWidth / width);
}

fit();
phone.addEventListener("change", fit);
matchMedia("(orientation: portrait)").addEventListener("change", fit);
sheet?.addEventListener("load", fit, true);
