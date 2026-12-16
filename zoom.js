const zoom = document.querySelector("#zoom");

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
    img.src = src;
    img.loading = "lazy";
    return img;
  });
}

document.addEventListener("click", (event) => {
  const button = event.target.closest(".thumb");
  if (button) {
    zoom.replaceChildren(...fill(button));
    zoom.showModal();
    zoom.scrollTop = 0;
    return;
  }
  if (zoom.open && !event.target.closest("video, pre")) zoom.close();
});

zoom.addEventListener("close", () => zoom.replaceChildren());
