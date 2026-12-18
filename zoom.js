const zoom = document.querySelector("#zoom");
const formula = document.querySelector(".fx span:last-child");
const sheetTitle = formula.textContent;

function fill(button) {
  const kind = button.dataset.kind;
  if (kind === "text") {
    const pre = document.createElement("pre");
    pre.textContent = button.dataset.text;
    return [pre];
  }
  const srcs = button.dataset.src.split(" ");
  if (kind === "video") {
    const video = document.createElement("video");
    video.src = srcs[0];
    video.controls = true;
    video.autoplay = true;
    return [video];
  }
  return srcs.map((src) => {
    const img = document.createElement("img");
    img.loading = "lazy";
    img.style.minHeight = "60vh";
    img.onload = () => { img.style.minHeight = ""; };
    img.src = src;
    return img;
  });
}

document.addEventListener("click", (event) => {
  const button = event.target.closest(".thumb");
  if (button) {
    zoom.replaceChildren(...fill(button));
    formula.textContent = button.title;
    zoom.show();
    zoom.scrollTop = 0;
    return;
  }
  if (zoom.open && !event.target.closest("video, pre, .top")) zoom.close();
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && zoom.open) zoom.close();
});

zoom.addEventListener("close", () => {
  zoom.replaceChildren();
  formula.textContent = sheetTitle;
});
