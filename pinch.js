const sheet = document.querySelector(".ritz .waffle");
const main = document.querySelector("main");
const MIN_ZOOM = 0.25;
const MAX_ZOOM = 2;
let start = null;

function zoomOf() {
  return parseFloat(getComputedStyle(sheet).zoom) || 1;
}

function gap(t) {
  return Math.hypot(t[0].clientX - t[1].clientX, t[0].clientY - t[1].clientY);
}

function center(t) {
  const box = main.getBoundingClientRect();
  return { x: (t[0].clientX + t[1].clientX) / 2 - box.left, y: (t[0].clientY + t[1].clientY) / 2 - box.top };
}

if (sheet && main) {
  main.addEventListener("touchstart", (e) => {
    if (e.touches.length === 2) start = { gap: gap(e.touches), zoom: zoomOf() };
  }, { passive: true });

  main.addEventListener("touchmove", (e) => {
    if (!start || e.touches.length !== 2) return;
    e.preventDefault();
    const before = zoomOf();
    const next = Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, start.zoom * gap(e.touches) / start.gap));
    const c = center(e.touches);
    sheet.style.zoom = next;
    const ratio = next / before;
    main.scrollLeft = (main.scrollLeft + c.x) * ratio - c.x;
    main.scrollTop = (main.scrollTop + c.y) * ratio - c.y;
  }, { passive: false });

  main.addEventListener("touchend", (e) => {
    if (e.touches.length < 2) start = null;
  });

  document.addEventListener("gesturestart", (e) => e.preventDefault());
}
