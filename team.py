import json
import re
import sys
from pathlib import Path

import p1

RAW = p1.HERE.parent.parent.parent / "raw/project-logs/시각디자인워크숍-시트"
SRC = {1: RAW / "팀-1/30일 프로젝트-팀-1", 2: RAW / "팀-2/30일 프로젝트-팀-2"}
MAX_PAGES = 30


def team_number(folder):
    return int(re.match(r"\d+", p1.nfc(folder.name)).group(0))


def files_of(folder):
    found = (f for f in folder.rglob("*") if f.is_file() and not f.name.startswith(("._", ".")))
    return sorted(found, key=lambda f: [p1.natural(Path(part)) for part in f.relative_to(folder).parts])


def item_label(path, folder):
    parents = [p1.nfc(part) for part in path.relative_to(folder).parent.parts]
    return " / ".join([*parents, p1.label(path)])


def build(project, only=None):
    p1.OUT = p1.HERE / f"t{project}"
    p1.OUT.mkdir(exist_ok=True)
    manifest_path = p1.HERE / f"t{project}.json"
    old = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    teams = {}
    for folder in sorted((d for d in SRC[project].iterdir() if d.is_dir() and not d.name.startswith("._")), key=team_number):
        n = team_number(folder)
        if only and n not in only:
            if str(n) in old:
                teams[str(n)] = old[str(n)]
            continue
        items = []
        for m, path in enumerate(files_of(folder), 1):
            item = p1.do_file(path, f"{n:02d}-{m:03d}", MAX_PAGES)
            if item:
                items.append({"label": item_label(path, folder), "ext": path.suffix.lower().lstrip("."), **item})
        teams[str(n)] = items
        print(project, n, len(items), flush=True)
    manifest_path.write_text(json.dumps(teams, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    project = int(sys.argv[1])
    build(project, {int(a) for a in sys.argv[2:]} or None)
