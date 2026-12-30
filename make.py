import html as htmllib
import json
import re
import shutil
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE.parent.parent.parent / "raw/project-logs/시각디자인워크숍-시트/html"

TABS = [
    ("수업 일정", "index.html"),
    ("30일 프로젝트(2)-개인", "30-2-solo.html"),
    ("30일 프로젝트(2)-팀", "30-2-team.html"),
    ("웹사이트", "website.html"),
    ("시각워크숍룸", "room.html"),
    ("30일 기록(1)-개인", "30-1-solo.html"),
    ("리딩룸", "reading.html"),
    ("30일 기록(1)-팀", "30-1-team.html"),
    ("are.na", "arena.html"),
]

DRIVE = '<span style="text-decoration:underline;text-decoration-skip-ink:none;-webkit-text-decoration-skip:none;color:#1155cc;"><a target="_blank" href="https://drive.google.com/drive/u/0/folders/11LTPZW-NUqvMhpfjsm6TAnwg4sJvDVn2">공유 드라이브</a></span>'
WEEK6_SUBMIT = (
    "- " + DRIVE + "에 &lt;00 조&gt; 폴더를 만든 후, 그 폴더 안에 &lt;00조-30일 프로젝트-아카이브&gt; 폴더를 만든다.<br><br>"
    "- 아카이브 작업(온라인)과 인쇄물 pdf/jpg/png(형식 모두 허용)을 10/8(목요일) 자정까지 각 조의 공유 드라이브 &lt;00조-30일 프로젝트-아카이브&gt; 폴더에 제출한다.<br><br>"
    " -아카이브 작업은 공유스프레드시트의 탭 &lt;30일 기록-팀&gt; 에 적은 링크로 대체한다. 링크 및 자료 보완이 필요할 경우 제출일인 10/8 자정까지 보완한다."
)

REMOVE = [
    "문의 soihongschool@gmail.com",
    '<br><br><span style="text-decoration:line-through;">부록1: 30일 기록에 마찰을 추가하기</span>',
    "<br><br>" + WEEK6_SUBMIT,
    WEEK6_SUBMIT,
    '<br><br><span style="color:#9900ff;">- 30일 프로젝트(1)-팀 발표한 결과물과 자료를',
    "특강 진행으로 12/3 목요일 수업 없음 --&gt; 12/4 버드콜",
]

CLEAR_CELL = [
    "&lt;개인-목록과 분류&gt;",
    "[30일 프로젝트-팀-2]",
    "[30일 프로젝트-개인-2]",
    "시각디자인워크숍 구글 드라이브",
]

LINKS = [
    (">30일 프로젝트—실행과 기록<", "30일 프로젝트—실행과 기록", "30-1-solo.html"),
    (">30일 프로젝트—결과 공유<", "30일 프로젝트—결과 공유", "30-1-team.html"),
    ("30일  프로젝트(1)- 팀 발표", "30일  프로젝트(1)- 팀 발표", "30-1-team.html"),
    ("- 30일 프로젝트(1) 개인 발표 준비", "30일 프로젝트(1) 개인 발표 준비", "30-1-solo.html"),
    ('rowspan="3">목록과 분류<', "목록과 분류", "website.html"),
    (">30일 프로젝트(2)-실행과 기록과 수정과 결과와 아카이브와 디자인<", "30일 프로젝트(2)-실행과 기록과 수정과 결과와 아카이브와 디자인", "30-2-team.html"),
    (">30일 프로젝트(2)-팀</span>", "30일 프로젝트(2)-팀", "30-2-team.html"),
    ("30일 프로젝트(2)-개인 (2026", "30일 프로젝트(2)-개인", "30-2-solo.html"),
    ('class="s6">리딩룸<', "리딩룸", "reading.html"),
    (">스프레드시트 개인 방 만들기<", "스프레드시트 개인 방 만들기", "room.html"),
    (">시각 워크숍 룸(자신의 방과 체크리스트)", "시각 워크숍 룸(자신의 방과 체크리스트)", "room.html"),
    (">아레나 사용 익히기<", "아레나 사용 익히기", "arena.html"),
]


PROJECTS = {
    1: {
        "개인": [
            ("박석근", "https://africanmasks.netlify.app/"),
            ("송명선", "https://m0y2e0ng.github.io/Prideandprejudice/"),
            ("박서현", "https://22557020-parkseohyun.github.io/eyemiru-30days/"),
            ("유승현", "https://y0useunghyun.github.io/30daybook/"),
            ("이효정", "https://shaky-swing-02176297.figma.site/"),
            ("최수아", "https://balsam-protocol-696.notion.site/30-3d80219a055f80d9aec5f8d4d2df8261"),
            ("이하늘", "https://stunning-creponne-3f5e10.netlify.app"),
            ("박민욱", "https://www.figma.com/design/97A6B6y2HFI1Zgh9ER0aP5/?node-id=0-1"),
        ],
        "팀": [
            ("1조", "민다영 최우진 유성현 조은조 이하늘", "https://drive.google.com/drive/folders/19hj6D5EJ1vay3q88ZDeV2-XvouqNXqwZ", ""),
            ("2조", "송명선 권호준 박민욱 박찬혁 한주희", "https://drive.google.com/drive/folders/1SQgW40hRyT-DaXbmVQ6kvAPA7waHNpLS", "https://jackcube02.github.io/sorimadang/"),
            ("3조", "박서현 최수아 김효빈 최주연 유은지", "https://drive.google.com/drive/folders/1-tUXI5UFkbSTAx2tkrNcQDoZftBl-cyU", ""),
            ("4조", "김태환 임혜진 박석근 강은후 이효정", "https://docs.google.com/spreadsheets/d/1tBjbYNDizhllXu_D35ctBX7tgD3XalAXVhevC6nY1GY/edit", ""),
            ("5조", "김희연 김지현 진혜린 임이지 유승현", "https://docs.google.com/spreadsheets/d/1x88sEGUsmieYx8x5nKIm59pF1FZxfOcqv7nrtIvxZNE/edit", "https://y0useunghyun.github.io/workshop/"),
            ("6조", "손승재 정채영 임세은 최서빈 이하린", "https://drive.google.com/drive/folders/1ysH87v5-vSSzZ5FVd2QIUz_K2Ls46nuP", ""),
            ("7조", "안연미 양예슬 강물결 차정은 신하연", "https://docs.google.com/spreadsheets/d/16goAxdZpYXym7uOuZjgj8MQFI_U_qJe0MUS8KK9709k/edit", ""),
        ],
    },
    2: {
        "개인": [
            ("유승현", "https://youseunghyun.com/30days-photo/"),
            ("이하늘", "https://haneul0918.github.io/2026/"),
        ],
        "팀": [
            ("1팀", "유승현 강물결 최서빈 이하린 신하연", "https://drive.google.com/drive/folders/160oGpkRqV9HNaOj572apffHyqr9aG7k3", "https://youseunghyun.com/workshop2-piece/"),
            ("2팀", "박민욱 최수아 최우진 조은조 김지현", "https://drive.google.com/drive/folders/1qLuK-9QsXH9SN2PHNT1P6isRtAVNomlD", "https://claude.ai/artifact/KMek2qoxKqXdhSnrf1yHUR#home"),
            ("3팀", "민다영 박서현 강은후 유은지 임이지", "https://docs.google.com/spreadsheets/d/1ZpExMY4eyNcIxpU3uXKikbBN6CnoPWW6RUrgSR3_6B4/edit", "https://jhbt3984.github.io/Forgotten-Matters/archiving.html"),
            ("4팀", "임혜진 양예슬 김태환 차정은 박찬혁", "https://docs.google.com/spreadsheets/d/1-J6UQz3l0Ddkc0vS1CWH3MAn_2fkhtfcQRTHIatIWVk/edit", ""),
            ("5팀", "김희연 송명선 이효정 안연미 진혜린", "https://docs.google.com/spreadsheets/d/15jmGics9RYcgKrMvkVVFvBs3keHHjZjp9rw1OZwmxGQ/edit", ""),
            ("6팀", "유성현 박석근 김효빈 손승재 이하늘", "https://drive.google.com/drive/folders/11ETQXF_0B09UlUDThL2QTFYAogUckgXQ", ""),
            ("7팀", "한주희 최주연 임세은 권호준 정채영", "https://docs.google.com/spreadsheets/d/1XlQtk5XQCvFyucUBYBFAYH4jVqU1dTmNwctOl1am88M/edit", ""),
        ],
    },
}

WEEK_ROWS = {4: 1, 12: 2}
NO_D_COLUMN = {10, 11}


def text_of(cell):
    return re.sub(r"<[^>]+>", " ", cell).split()


def week_rows(html):
    for row_id, project in WEEK_ROWS.items():
        m = re.search(rf'<tr><th id="0R{row_id}".*?</th>(.*?)</tr>', html, re.S)
        tds = re.findall(r"<td[^>]*>.*?</td>", m.group(1), re.S)
        f = 4 if row_id in NO_D_COLUMN else 5
        week = " ".join(text_of(tds[1]))
        slug = "week-" + (re.match(r"\d+", week).group(0) if week[0].isdigit() else "makeup") + ".html"
        yield row_id, project, week, " ".join(text_of(tds[2])), tds[f - 1], tds[f], slug


def link_weeks(html):
    for row_id, _, week, _, _, f_cell, slug in week_rows(html):
        button = f'<a class="cell-link" href="{slug}" aria-label="{week} 수업 내용과 지침"></a></td>'
        opened = re.sub(r'^<td( class="([^"]*)")?', lambda m: f'<td class="{m.group(2) or ""} cell-btn"', f_cell)
        html = html.replace(f_cell, opened[: -len("</td>")] + button, 1)
    return html


def inner(cell):
    return re.sub(r"^<td[^>]*>|</td>$", "", cell)


def grid(rows, widths=(140, 400, 330, 330)):
    head = "".join(f'<th id="0C{i}" style="width:{w}px;">{col_name(i)}</th>' for i, w in enumerate(widths))
    body = "".join(f'<tr><th id="0R{i}"><div>{i + 1}</div></th>{cells}</tr>' for i, cells in enumerate(rows))
    return (
        '<div class="ritz grid-container" dir="ltr"><table class="waffle grid-minimized" cellspacing="0" cellpadding="0">'
        f'<thead><tr><th class="row-header freezebar-vertical-handle"></th>{head}</tr></thead><tbody>{body}</tbody></table></div>'
    )


def load_p(project):
    return json.loads((HERE / f"p{project}.json").read_text(encoding="utf-8"))


def roster_2():
    text = (SRC / "30일 프로젝트(2)-개인.html").read_text(encoding="utf-8")
    names = []
    for row in re.findall(r"<tr.*?</tr>", text, re.S):
        cells = [htmllib.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        names += [next(c for c in cells[:3] if re.fullmatch(r"[가-힣]{3}", c))] if any(re.fullmatch(r"[가-힣]{3}", c) for c in cells[:3]) else []
    return sorted(set(names))


def share_links():
    text = (SRC / "30일 프로젝트(2)-개인.html").read_text(encoding="utf-8")
    links = {}
    for row in re.findall(r"<tr.*?</tr>", text, re.S):
        cells = [htmllib.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(cells) > 2 and cells[2].startswith("http"):
            links[cells[1]] = cells[2].split("?utm_")[0]
    return links


def people(project):
    if project == 1:
        return load_p(1)
    files = {p["name"]: p["files"] for p in load_p(2)}
    return [{"name": n, "files": files.get(n, [])} for n in roster_2()]


ROOM_PREFIX = {1: "room", 2: "room2"}
ROOM_TITLE = {1: "30일 프로젝트(1)-개인 · 목록과 분류", 2: "30일 프로젝트(2)-개인"}
ROOM_TAB = {1: "30일 프로젝트(1)-개인", 2: "30일 프로젝트(2)-개인"}
TEAM_PREFIX = {1: "team", 2: "team2"}
TEAM_TITLE = {1: "30일 프로젝트(1)-팀", 2: "30일 프로젝트(2)-팀"}
TEAM_TAB = {1: "30일 기록(1)-팀", 2: "30일 프로젝트(2)-팀"}
ROOMS = {k: {p["name"]: f"{ROOM_PREFIX[k]}-{p.get('no', i):02d}.html" for i, p in enumerate(people(k), 1)} for k in (1, 2)}


def file_cell(item, cls="d-pic"):
    name = htmllib.escape(item["label"])
    kind = item["kind"]
    if kind == "html":
        return f'<td class="d-cell"><a class="go" target="_blank" href="{item["src"][0]}">{name}</a></td>'
    if kind == "file":
        return f'<td class="d-cell">{name}.{item["ext"]}</td>'
    if kind == "text":
        text = htmllib.escape(item["text"], quote=True)
        return f'<td class="d-cell"><button class="thumb" data-kind="text" data-text="{text}" title="{name}">{name}</button></td>'
    unit = {"pdf": "쪽", "folder": "장"}.get(kind)
    pages = f" · {len(item['src'])}{unit}" if unit and len(item["src"]) > 1 else ""
    if item.get("total", 0) > len(item["src"]):
        pages = f" · 앞 {len(item['src'])}쪽 / 전체 {item['total']}쪽"
    return (
        f'<td class="{cls}"><button class="thumb" data-kind="{kind}" data-src="{" ".join(item["src"])}" title="{name}{pages}">'
        f'<img loading="lazy" src="{item["thumb"]}" alt="{name}"></button></td>'
    )


def url(href):
    return f'<a class="go" target="_blank" href="{href}">{href}</a>' if href else ""


def room(name, project=1):
    href = ROOMS[project].get(name)
    return f'<a class="go" href="{href}">{name}</a>' if href else name


NAME_COLS = 6
WEEK_WIDTHS = (140, *[122] * NAME_COLS, 330)
EMPTY_ROW = "<td></td>" * (NAME_COLS + 2)


def list_rows(label, links):
    rest = "<td></td>" * NAME_COLS
    return [f'<td></td><td class="d-head">{label}</td>{rest}'] + [
        f'<td></td><td class="d-cell d-name">{x}</td>{rest}' for x in links
    ]


def solo_rows(project):
    return list_rows("이름", [room(n, project) for n in ROOMS[project]])


def team_href(project, i):
    return f"{TEAM_PREFIX[project]}-{i:02d}.html"


def team_rows(project):
    teams = PROJECTS[project]["팀"]
    return list_rows("팀", [f'<a class="go" href="{team_href(project, i)}">{t[0]}</a>' for i, t in enumerate(teams, 1)])


HOME_CELLS = [
    '<td class="s0 home home-1"><a href="index.html">시각디자인워크숍</a></td>',
    '<td class="s0 home home-2"><a href="index.html">2026년 2학기</a></td>',
]


def home_cells(html):
    html = html.replace('<td class="s0">시각디자인워크숍</td>', HOME_CELLS[0], 1)
    return html.replace('<td class="s0">2026년 2학기</td>', HOME_CELLS[1], 1)


PARTS = {"solo": "개인", "team": "팀"}


def part_href(slug, part):
    return slug if part == "solo" else f"{slug[:-5]}-{part}.html"


def part_buttons(slug):
    cells = "".join(
        f'<td class="d-title part" colspan="{NAME_COLS // 2}"><a href="{part_href(slug, key)}">{label}</a></td>'
        for key, label in PARTS.items()
    )
    return f"<td></td>{cells}<td></td>"


PART_DRIVE = {
    (1, "solo"): ("목록과 분류-개인-1", "12uunz2u85739nvZzijsN9CPS43K2Xf6O"),
    (1, "team"): ("30일 프로젝트-팀-1", "1begZ_Vn_WTc2damvYK64kMKLu3nqtsWf"),
    (2, "solo"): ("30일 프로젝트-개인-2", "1_PFkccFXgQgItqjUTRqHvImO3W9FRuOT"),
    (2, "team"): ("30일 프로젝트-팀-2", "1YvEeSK6ugciU3fyg4moADDlKmmLnFDHS"),
}


def drive_row(project, part):
    name, folder = PART_DRIVE[project, part]
    return (
        '<td></td><td class="d-head" colspan="2">결과물 공유 드라이브</td>'
        f'<td class="d-cell" colspan="{NAME_COLS - 2}"><a class="go" target="_blank" href="{FOLDER}{folder}">{name}</a></td><td></td>'
    )


def week_page(week, date, plan_cell, f_cell, project, slug, part):
    plan = " ".join(text_of(plan_cell))
    poster = project == 1
    lists = {
        "solo": solo_rows(project),
        "team": team_rows(project),
    }
    rows = [
        f'{HOME_CELLS[0]}<td class="d-band" colspan="{NAME_COLS + 1}"></td>',
        f"{HOME_CELLS[1]}" + "<td></td>" * (NAME_COLS + 1),
        f'<td class="d-title">{week} {date}</td><td class="d-title" colspan="{NAME_COLS}">{plan}</td>'
        + ('<td class="d-head">포스터</td>' if poster else "<td></td>"),
        f'<td></td><td class="d-text" colspan="{NAME_COLS}">{inner(f_cell)}</td>' + (POSTER[part] if poster else "<td></td>"),
        EMPTY_ROW,
        part_buttons(slug),
        EMPTY_ROW,
        drive_row(project, part),
        EMPTY_ROW,
        *lists[part],
    ]
    return grid(rows, WEEK_WIDTHS) + ('<dialog id="zoom"></dialog><script src="zoom.js"></script>' if project == 1 else "")


def poster_cell(src, title):
    return (
        f'<td class="d-pic poster"><button class="thumb" data-kind="img" data-src="{src}" '
        f'title="{title}"><img src="{src}" alt="{title}"></button></td>'
    )


POSTER = {
    "solo": poster_cell("p1/poster.jpg", "시각디자인워크숍 30일 프로젝트 전시_개인"),
    "team": poster_cell("p1/poster-team.jpg", "시각디자인워크숍 30일 프로젝트 전시_팀"),
}


def must(html, needle):
    if needle not in html:
        raise SystemExit(f"원본에서 못 찾음: {needle[:60]}")


def trim_schedule(html):
    for needle in REMOVE:
        must(html, needle)
        if needle.startswith('<br><br><span style="color:#9900ff;">'):
            html = re.sub(re.escape(needle) + r".*?기록해둔다\.</span>", "", html, flags=re.S)
        else:
            html = html.replace(needle, "", 1)
    for marker in CLEAR_CELL:
        must(html, marker)
        html = re.sub(r"(<td[^>]*>)(?:(?!</td>).)*?" + re.escape(marker) + r".*?(</td>)", r"\1\2", html, flags=re.S)
    html = re.sub(r'<tr><th id="0R6".*?</tr>', "", html, flags=re.S)
    return html


def link_schedule(html):
    for context, text, href in LINKS:
        must(html, context)
        linked = context.replace(text, f'<a class="go" href="{href}">{text}</a>')
        html = html.replace(context, linked)
    return html


CREDITS = ["훔친이 유승현", "지도교수 홍소이"]


def credits(html):
    model = next(r for r in re.findall(r"<tr>.*?</tr>", html, re.S) if "평가 방법" in r)
    cells = re.findall(r"<td.*?</td>", model, re.S)
    for col, line in zip((5, 6), CREDITS):
        cells[col] = f'<td class="s5">{line}</td>'
    head = model[: model.index("<td")]
    return html.replace(model, head + "".join(cells) + "</tr>", 1)


def renumber(html):
    count = iter(range(1, 10000))
    return re.sub(r'(<th id="0R\d+"[^>]*><div[^>]*>)\d+(</div>)', lambda m: f"{m.group(1)}{next(count)}{m.group(2)}", html)


MIN_COLS = 26


def col_name(n):
    name = ""
    n += 1
    while n:
        n, r = divmod(n - 1, 26)
        name = chr(65 + r) + name
    return name


def pad_row(row, extra):
    cell = '<td class="freezebar-cell"></td>' if "freezebar-cell" in row else "<td></td>"
    return row[: -len("</tr>")] + cell * extra + "</tr>"


def pad_grid(html):
    cols = len(re.findall(r'<th id="\d+C\d+"', html))
    extra = max(MIN_COLS - cols, 0)
    heads = "".join(f'<th style="width:100px;">{col_name(i)}</th>' for i in range(cols, cols + extra))
    html = html.replace("</tr></thead>", heads + "</tr></thead>", 1)
    head, body = html.split("</thead>", 1)
    body = re.sub(r"<tr>.*?</tr>", lambda m: pad_row(m.group(0), extra), body, flags=re.S)
    return head + "</thead>" + body


LOCK = '<svg class="lock" width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path d="M18 8h-1V6A5 5 0 0 0 7 6v2H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V10a2 2 0 0 0-2-2zM9 6a3 3 0 0 1 6 0v2H9z"/></svg>'
CARET = '<svg class="caret" width="9" height="9" viewBox="0 0 10 10" aria-hidden="true"><path d="M1 3h8L5 8z"/></svg>'
TAB_TOOLS = '<span class="tab-tool">+</span><span class="tab-tool">&#8801;</span>'


def tabbar(current):
    items = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if name == current else ""}>'
        f'{LOCK if name == "수업 일정" else ""}{name}{CARET}</a>'
        for name, href in TABS
    )
    return f'<nav class="tabs">{TAB_TOOLS}{items}</nav>'


CSS_V = int((HERE / "site.css").stat().st_mtime)


def page(name, body, tab=None):
    return (
        '<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>계원-시각디자인워크숍(2026)</title>\n"
        f"{OG}"
        f'<link rel="stylesheet" href="resources/sheet.css">\n<link rel="stylesheet" href="site.css?v={CSS_V}">\n</head>\n<body>\n'
        f"{HEADER}\n<main>{pad_grid(body)}</main>\n{tabbar(tab)}\n<script src=\"pinch.js\"></script>\n<script src=\"select.js\"></script>\n</body>\n</html>\n"
    )


SITE = "https://youseunghyun.com/workshop2026/"
OG = (
    '<meta property="og:type" content="website">\n'
    '<meta property="og:title" content="계원-시각디자인워크숍(2026)">\n'
    '<meta property="og:description" content="계원 시각디자인워크숍 2026년 2학기, 수업 시트를 그대로 웹으로">\n'
    f'<meta property="og:url" content="{SITE}">\n'
    f'<meta property="og:image" content="{SITE}og.png">\n'
    '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
    '<meta name="twitter:card" content="summary_large_image">\n'
)

MENUS = ["파일", "수정", "보기", "삽입", "서식", "데이터", "도구", "도움말"]
HEADER = (
    '<header class="top">'
    '<div class="doc"><a class="mark" href="index.html">KW</a>'
    '<div><h1>계원-시각디자인워크숍(2026)</h1>'
    f'<ul class="menu">{"".join(f"<li>{m}</li>" for m in MENUS)}</ul></div></div>'
    '<div class="fx"><span class="cell">A1</span><span class="fx-sign">fx</span><span>시각디자인워크숍</span></div>'
    "</header>"
)


def room_page(person, project=1):
    web = dict(PROJECTS[project]["개인"]).get(person["name"], "")
    rows = [
        f'{HOME_CELLS[0]}<td class="d-band" colspan="2"></td>',
        f"{HOME_CELLS[1]}" + "<td></td>" * 2,
        f'<td class="d-title">{person["name"]}</td><td class="d-title" colspan="2">{ROOM_TITLE[project]}</td>',
    ]
    drive = FOLDER + SOLO_DRIVE[project][person["name"]] if person["name"] in SOLO_DRIVE[project] else ""
    share = share_links().get(person["name"], "") if project == 2 else ""
    links = [(label, href) for label, href in (("웹 결과물 링크", web), ("기록 공유 링크", share if share != web else ""), ("결과물 공유 드라이브", drive)) if href]
    if links:
        rows += [f'<td></td><td class="d-head">{label}</td><td class="d-cell">{url(href)}</td>' for label, href in links]
        rows += ["<td></td>" * 3]
    if person["files"]:
        rows += ['<td></td><td class="d-head">파일</td><td class="d-head">미리보기</td>']
    rows += [
        f'<td></td><td class="d-cell">{htmllib.escape(item["label"])}</td>{file_cell(item, "d-pic big")}'
        for item in person["files"]
    ]
    return grid(rows, (140, 300, 300)) + '<dialog id="zoom"></dialog><script src="zoom.js"></script>'


FOLDER = "https://drive.google.com/drive/folders/"
SOLO_DRIVE = {
    1: {
        "강물결": "1ZkwRSKIC0N_CXHJGfSq4a7oGucYyKj89",
        "강은후": "1-6UWr5fbLxW3rnWsJNfG8sckdGGTnKhY",
        "권호준": "1u03WkSTGJM1ZoZ0XKmJ21GougifhUL_6",
        "김지현": "1tltA4HDQRXm2NCmkMgSXjkFyNhsOPKwo",
        "김태환": "1pAoX4GM7WSbyV8XrEpzNte8kVXmNaEuf",
        "김효빈": "1gcm6g2syvrKzkP-L88K20ZxGDzZ8mJ9D",
        "김희연": "1Fnl74UGKJ4gb7bKwHPmUvts-ylBtLCRM",
        "민다영": "1vTDXnXMOz3SQM7OCjJa1h2IDeR6Y76uD",
        "박민욱": "1DDq9KJ_juucds4Ooepl5IY8pfK2Be12X",
        "박서현": "1Ok6zIqdz8tjDYV3y_IKnYH6PaPCsPts9",
        "박석근": "1tQ9CXarrE4opIHgn55gjS8kHOoh4QYm9",
        "송명선": "1dzCxSrdyYp5rvDFAXyQ58JfhfA6yoe5q",
        "신하연": "1o1WXoVstREvj0QG7UK8xP7WQ1-MVDl5c",
        "안연미": "1Q9nlYawIJioOvH74Xy2xfbDxcpa7ysOA",
        "양예슬": "1X-yr5NHzfrXA2Ha3V0nI7LD7z2IwjHLO",
        "유성현": "1S1WKjl9GeW50MFXVoFFPhyoDN-kODzFY",
        "유승현": "10fyvtwbH50sRDTcdQRUvbEZhqiD_xzmb",
        "유은지": "1ytedh56SFKyJXl8LY4I6nOmX3s8aomWd",
        "이하늘": "1rJMhSHJ5gY-dURq2PDIM1vbp3qHtRn2J",
        "이하린": "1PX5JGmfXPQBLH0BB9Klm8lLMAf9iYDrG",
        "이효정": "1g8PQWA_3fzJx-bQjss2Os1gQCtcjj3Wq",
        "임세은": "1XmuAhPQfbB64lbTNuU9mvFyVTynZI0nT",
        "임이지": "1bHdyKVm2-z2_8jVr1E0TpH74GHSDDrge",
        "임혜진": "147F4efAyNwraDP0oglgtHWb2jG7HjCjV",
        "정채영": "1WzmPgCnQBrQHkpAjOv-Nuy8U24AJ7lvm",
        "진혜린": "1u3OYw87wMYXvLPe_ihmWRuB2BLcUjZgY",
        "차정은": "17tEGupyCSL0aG7Wlmb3a_1PzICkQ59jL",
        "최서빈": "12WptbvsN3-gb2xULcj6uB3Ggvn96GMEX",
        "최수아": "1I9HMsGG-cZi6cHthozyOw-V1a6Q0cekR",
        "최우진": "1x2NwRh8A95xznkpzq8mrY4rCnGu0Hvei",
        "최주연": "1ooTp0eVHLNsWxKrUFu-uzwmUWBIEnVsf",
        "한주희": "17JJEd_Eg8LQEZnT2JP4ZdaeieiGPAM0e",
    },
    2: {
        "강물결": "1cvkghEuljlu6TkXSgoRptM5QhCqc21bg",
        "강은후": "1pVsA4JnoO6YEtaK82T8ALSpI8tTxO9EM",
        "권호준": "1mkQcsxOaD1aHn8Sy7WWpLRmrcx97t-1C",
        "김지현": "15vJF3hxTUVF3fdSpFWuhQxg6_RldXbsY",
        "김효빈": "1qNIIiYQYmDTD7qWNo-CSEeQ--Zs92nOw",
        "김희연": "1N-PrzEKCAEsmm8k-kqQGKJWh9vOr6rl7",
        "민다영": "1t46toCF-y7EUhSheojAn9WAJgv58NIXF",
        "박민욱": "1JGLwdzQc_XCbXazdGHp2HIxZRutFuVJL",
        "박서현": "19CRFh0V_7M5kf5lombBCScHQ0LbITrnm",
        "박석근": "1YTHtXB9YEhej8vqsxdC552FrGpE3bjPs",
        "송명선": "1gRQ75Mlfngqef4M1Dt5I31wzQ6-D_OGI",
        "신하연": "1Qy0KMXZIsgM2pHKfxG6GvgokEM5xPJfv",
        "안연미": "1OtbI_UWQbxM3alCmnLgs-KIyqPRXhLby",
        "양예슬": "1Rqv64oSxP0BgBLfLdV7hg-raOdCUoueC",
        "유성현": "1-WVy51we3-XDCLsSQ3H3RnTagY0sKYK4",
        "유승현": "1PfUT8v9x4jT_xVC-yLiTccFTEuWB6FFj",
        "유은지": "1K84kzPrB8Iol0aEtIUIvj0-KYvM2JkVz",
        "이하늘": "1Sn_Y3Jrwuud53m18W8rtUWqWluQ-t6hZ",
        "이하린": "1xi6GzUjKcHccFf_NDc2CSb0dJGaMFVgw",
        "이효정": "1j9JwAN5tIxVrq9JvWH2w2eCWE14X0nfU",
        "임세은": "1wU2rAzY9YJIIgtqnoymd6OCUOR6t1KZt",
        "임이지": "1RkeNWp3yC9_eADhfioTUPLdZrKgiu62k",
        "임혜진": "1arSKuGRSB37BffkQ3pqbSzwY-NvjsphQ",
        "정채영": "1n3p55ZhANqkM32P42ms-fyvocUPRpEdI",
        "진혜린": "1qEaVjQo9NrYsaOeXTFQGxBSQzcjcvNZ0",
        "차정은": "1mTk26suChDho47GlB03pPTXWeZwYKjuF",
        "최수아": "1ygnXZoo9x6k5M7DzIRfpkZtJPlKdx5vn",
        "최우진": "14KnsTNQ3GM55CcVNo-R4QGznvwEYueVJ",
        "최주연": "1WYriMvcwcEvAzlzrmblOcvwcWo1OajEy",
        "한주희": "191bbqNo4499bryfLViV784POyM9oP4-N",
    },
}
TEAM_DRIVE = {
    1: {
        1: FOLDER + "16IfDCtcREO09_kTUPilbmdhIh5GDFCbg",
        3: FOLDER + "1i4jTo586Sn7cPXemfE3ntzjVamY8luBA",
        4: FOLDER + "1CYCqSl0dR5ufvbOTcIUg9hLwGtdLBGW6",
        5: FOLDER + "1cJuTcDAKcZKvu1tkAufrEecfxswwQND6",
        6: FOLDER + "1XX533GgQ3U_p4O4V3H-YAZdhZY1rvV3n",
        7: FOLDER + "1GBP9llmXLgE1PaSNpv0p3_ROzAlJI17W",
    },
    2: {
        1: FOLDER + "1ZibsGrkhJaiSF3DxptNPwrdkFCi0WpXE",
        2: FOLDER + "1axVBMhJKPzemPZOi6XL159q7oFwh1xF0",
        3: FOLDER + "1i0efiPP2gx1ruFNBgICrR47aSvNFCSUm",
        4: FOLDER + "1Luim67uPt1mt5APPFuUWqfgOb3fr9Qs6",
        5: FOLDER + "1T4dWrlLKBXAacOVe4YDR6uXqE8UyUcsv",
        6: FOLDER + "1fqDWnJugrXkEhlVDrou-vl4V-Fa1Qg91",
        7: FOLDER + "1TkNlszrVUVX0DBA4oMwi3BPHAk8yRuap",
    },
}


def item_name(item):
    cut = item.get("total", 0) > len(item.get("src", []))
    note = f" (앞 {len(item['src'])}쪽 / 전체 {item['total']}쪽)" if cut else ""
    return htmllib.escape(item["label"]) + note


def team_files(project, number):
    path = HERE / f"t{project}.json"
    return json.loads(path.read_text(encoding="utf-8")).get(str(number), []) if path.exists() else []


def file_rows(files):
    if not files:
        return []
    return ['<td></td><td class="d-head">파일</td><td class="d-head">미리보기</td>'] + [
        f'<td></td><td class="d-cell">{item_name(item)}</td>{file_cell(item, "d-pic big")}' for item in files
    ]


def team_page(project, team, members, record, web):
    number = int(re.match(r"\d+", team).group(0))
    files = team_files(project, number)
    rows = [
        f'{HOME_CELLS[0]}<td class="d-band" colspan="2"></td>',
        f"{HOME_CELLS[1]}" + "<td></td>" * 2,
        f'<td class="d-title">{team}</td><td class="d-title" colspan="2">{TEAM_TITLE[project]}</td>',
        '<td></td><td class="d-head">인원</td><td></td>',
        *[f'<td></td><td class="d-cell">{room(m, project)}</td><td></td>' for m in members.split()],
        "<td></td>" * 3,
    ]
    rows += [
        f'<td></td><td class="d-head">{label}</td><td class="d-cell">{url(href)}</td>'
        for label, href in (("웹 결과물 링크", web), ("기록 공유 링크", record), ("결과물 공유 드라이브", TEAM_DRIVE[project].get(number, ""))) if href
    ]
    rows += ["<td></td>" * 3, *file_rows(files)] if files else []
    return grid(rows, (140, 300, 300)) + ('<dialog id="zoom"></dialog><script src="zoom.js"></script>' if files else "")


def build():
    for project in (1, 2):
        for i, team in enumerate(PROJECTS[project]["팀"], 1):
            (HERE / team_href(project, i)).write_text(page(TEAM_TAB[project], team_page(project, *team)), encoding="utf-8")
        for person in people(project):
            html = page(ROOM_TAB[project], room_page(person, project))
            (HERE / ROOMS[project][person["name"]]).write_text(html, encoding="utf-8")

    shutil.copytree(SRC / "resources", HERE / "resources", dirs_exist_ok=True)
    for name, href in TABS:
        html = (SRC / f"{name}.html").read_text(encoding="utf-8")
        html = html.replace('<meta http-equiv="Content-Type" content="text/html; charset=utf-8">', "")
        if name == "수업 일정":
            build_home(html)
            continue
        (HERE / href).write_text(page(name, html, tab=name), encoding="utf-8")
        print(href)


def build_home(html):
    html = link_schedule(trim_schedule(html))
    for _, project, week, date, plan_cell, f_cell, slug in week_rows(html):
        for part in PARTS:
            out = part_href(slug, part)
            (HERE / out).write_text(page(week, week_page(week, date, plan_cell, f_cell, project, slug, part)), encoding="utf-8")
        print(slug)
    (HERE / "index.html").write_text(page("수업 일정", renumber(credits(home_cells(link_weeks(html)))), tab="수업 일정"), encoding="utf-8")
    print("index.html")


if __name__ == "__main__":
    build()
