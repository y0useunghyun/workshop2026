const sheet = document.querySelector(".ritz .waffle");
const main = document.querySelector("main");
const box = sheet && sheet.closest(".grid-container");
const MIN_ZOOM = 0.25;
const MAX_ZOOM = 2;
let start = null;
let frame = 0;

function zoomOf() {
  return parseFloat(getComputedStyle(sheet).zoom) || 1;
}

function gap(t) {
  return Math.hypot(t[0].clientX - t[1].clientX, t[0].clientY - t[1].clientY);
}

function center(t) {
  const edge = box.getBoundingClientRect();
  return { x: (t[0].clientX + t[1].clientX) / 2 - edge.left, y: (t[0].clientY + t[1].clientY) / 2 - edge.top };
}

function begin(t) {
  const zoom = zoomOf();
  const c = center(t);
  const table = sheet.getBoundingClientRect();
  const edge = box.getBoundingClientRect();
  const ox = (c.x + edge.left - table.left) / zoom;
  const oy = (c.y + edge.top - table.top) / zoom;
  sheet.style.transformOrigin = `${ox}px ${oy}px`;
  sheet.style.willChange = "transform";
  start = { gap: gap(t), zoom, c, next: zoom };
}

function finish() {
  cancelAnimationFrame(frame);
  const ratio = start.next / start.zoom;
  const left = (box.scrollLeft + start.c.x) * ratio - start.c.x;
  const top = (box.scrollTop + start.c.y) * ratio - start.c.y;
  sheet.style.transform = "";
  sheet.style.willChange = "";
  sheet.style.zoom = start.next;
  box.scrollTo(left, top);
  start = null;
}

if (sheet && main && box) {
  main.addEventListener("touchstart", (e) => {
    if (e.touches.length === 2) begin(e.touches);
  }, { passive: true });

  main.addEventListener("touchmove", (e) => {
    if (!start || e.touches.length !== 2) return;
    e.preventDefault();
    start.next = Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, start.zoom * gap(e.touches) / start.gap));
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      sheet.style.transform = `scale(${start.next / start.zoom})`;
    });
  }, { passive: false });

  main.addEventListener("touchend", (e) => {
    if (start && e.touches.length < 2) finish();
  });

  main.addEventListener("touchcancel", () => {
    if (start) finish();
  });

  document.addEventListener("gesturestart", (e) => e.preventDefault());
}
