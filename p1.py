import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

import pymupdf
from PIL import Image, ImageOps

HERE = Path(__file__).parent
SRC = HERE.parent.parent.parent / "raw/project-logs/시각디자인워크숍-시트/목록과분류-개인-1/목록과 분류-개인-1"
OUT = HERE / "p1"
BIG = 1600
THUMB = 240
MAX_VIDEO = 90_000_000

IMAGE = {".jpg", ".jpeg", ".png", ".heic"}
VIDEO = {".mov", ".mp4"}


def nfc(text):
    return unicodedata.normalize("NFC", text)


def label(path):
    return re.sub(r"^\d{8}\s*_?", "", nfc(path.stem)).strip() or nfc(path.stem)


def natural(path):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", nfc(path.name))]


def save_jpg(img, dest, size, quality):
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((size, size))
    img.save(dest, "JPEG", quality=quality, optimize=True)


def open_image(path, tmp):
    try:
        return Image.open(path)
    except Image.UnidentifiedImageError:
        pass
    out = Path(tmp) / "heic.jpg"
    subprocess.run(["sips", "-s", "format", "jpeg", str(path), "--out", str(out)], check=True, capture_output=True)
    return Image.open(out)


def do_image(path, base, tmp):
    with open_image(path, tmp) as img:
        save_jpg(img, OUT / f"{base}.jpg", BIG, 82)
        save_jpg(img, OUT / f"{base}-t.jpg", THUMB, 75)
    return {"kind": "img", "src": [f"{OUT.name}/{base}.jpg"], "thumb": f"{OUT.name}/{base}-t.jpg"}


def do_pdf(path, base, max_pages=None):
    doc = pymupdf.open(path)
    pages = []
    for i, page in enumerate(doc, 1):
        if max_pages and i > max_pages:
            break
        zoom = BIG / max(page.rect.width, page.rect.height)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples) if pix.n < 4 else Image.frombytes("RGBA", (pix.width, pix.height), pix.samples)
        save_jpg(img, OUT / f"{base}-{i:03d}.jpg", BIG, 80)
        if i == 1:
            save_jpg(img, OUT / f"{base}-t.jpg", THUMB, 75)
        pages.append(f"{OUT.name}/{base}-{i:03d}.jpg")
    return {"kind": "pdf", "src": pages, "thumb": f"{OUT.name}/{base}-t.jpg", "total": len(doc)}


def do_video(path, base, tmp):
    dest = OUT / f"{base}.mp4"
    preset = "Preset960x540" if path.stat().st_size > MAX_VIDEO else "Preset1280x720"
    subprocess.run(["avconvert", "--source", str(path), "--preset", preset, "--output", str(dest), "--replace"], check=True, capture_output=True)
    if dest.stat().st_size > MAX_VIDEO:
        dest.unlink()
        return None
    subprocess.run(["qlmanage", "-t", "-s", str(THUMB * 2), "-o", tmp, str(path)], check=True, capture_output=True)
    with Image.open(next(Path(tmp).glob("*.png"))) as img:
        save_jpg(img, OUT / f"{base}-t.jpg", THUMB, 75)
    return {"kind": "video", "src": [f"{OUT.name}/{base}.mp4"], "thumb": f"{OUT.name}/{base}-t.jpg"}


def do_other(path, base):
    ext = path.suffix.lower()
    if ext == ".html":
        shutil.copy(path, OUT / f"{base}.html")
        return {"kind": "html", "src": [f"{OUT.name}/{base}.html"]}
    if ext == ".rtf":
        text = subprocess.run(["textutil", "-convert", "txt", "-stdout", str(path)], check=True, capture_output=True, text=True).stdout
        return {"kind": "text", "text": text.strip()}
    return {"kind": "file"}


def do_file(path, base, max_pages=None):
    ext = path.suffix.lower()
    with tempfile.TemporaryDirectory() as tmp:
        if ext in IMAGE:
            return do_image(path, base, tmp)
        if ext == ".pdf":
            return do_pdf(path, base, max_pages)
        if ext in VIDEO:
            return do_video(path, base, tmp)
        return do_other(path, base)


def do_folder(folder, base):
    files = sorted((f for f in folder.iterdir() if f.is_file() and not f.name.startswith(("._", "."))), key=natural)
    pics = [do_image(f, f"{base}-{i:03d}", tmp) for i, f in enumerate(files, 1) for tmp in [tempfile.mkdtemp()]]
    return {"kind": "folder", "src": [p["src"][0] for p in pics], "thumb": pics[0]["thumb"]}


def build(only=None):
    OUT.mkdir(exist_ok=True)
    manifest_path = HERE / "p1.json"
    old = {p["name"]: p for p in json.loads(manifest_path.read_text())} if manifest_path.exists() else {}
    people = []
    folders = sorted((d for d in SRC.iterdir() if d.is_dir() and not d.name.startswith("._")), key=lambda d: nfc(d.name))
    for n, folder in enumerate(folders, 1):
        name = nfc(folder.name)
        if only and name not in only:
            people += [old[name]] if name in old else []
            continue
        entries = sorted((f for f in folder.iterdir() if not f.name.startswith(("._", "."))), key=natural)
        items = []
        for m, path in enumerate(entries, 1):
            base = f"{n:02d}-{m:03d}"
            item = do_folder(path, base) if path.is_dir() else do_file(path, base)
            if item:
                ext = "" if path.is_dir() else path.suffix.lower().lstrip(".")
                items.append({"label": nfc(path.name) if path.is_dir() else label(path), "ext": ext, **item})
        people.append({"name": name, "files": items})
        print(name, len(items), flush=True)
    manifest_path.write_text(json.dumps(people, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    build(set(sys.argv[1:]) or None)
