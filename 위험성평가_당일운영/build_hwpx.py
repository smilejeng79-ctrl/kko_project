"""content.py 로 한글(HWPX) 안내지를 만든다."""
import sys
from pathlib import Path

from hwpx import HwpxDocument

sys.path.insert(0, str(Path(__file__).parent))
from content import AFTER, CHECK_GUIDE, INFO, PREP, STEPS, SUBTITLE, TITLE  # noqa: E402

FONT = "맑은 고딕"
NAVY = "#1F3864"
HEAD_FILL = "#1F3864"
SOFT_FILL = "#DEEAF6"
TOTAL_W = 52000  # A4 본문 폭(좌우 여백 12mm) 근사, HWPUNIT

doc = HwpxDocument.new()
# 머리말·꼬리말을 쓰지 않으므로 그 여백(한글 기본 15mm씩)을 0으로 두어 본문 높이를 확보한다.
doc.page.setup(paper_size="A4", margin_left_mm=12, margin_right_mm=12, margin_top_mm=10,
               margin_bottom_mm=10, header_margin_mm=0, footer_margin_mm=0)
st = doc.styles


def run(size=10, bold=False, color=None):
    return st.ensure_run(font=FONT, size=size, bold=bold, color=color)


# 한글 기본 줄간격(160%)이면 2쪽으로 넘어가므로 115%로 고정해 A4 1쪽에 맞춘다.
LINE = 115
CENTER = st.ensure_paragraph_format(alignment="CENTER", line_spacing_percent=LINE)
LEFT = st.ensure_paragraph_format(alignment="LEFT", line_spacing_percent=LINE)
# 표를 담는 문단: 기본(양쪽정렬·160%)이면 표 아래가 벌어지므로 왼쪽정렬·100%로 둔다.
ANCHOR = st.ensure_paragraph_format(alignment="LEFT", line_spacing_percent=100)
TITLE_PR = st.ensure_paragraph_format(alignment="CENTER", line_spacing_percent=150)
GRID = st.ensure_border_fill(border_color="#7F7F7F")
HEAD_BF = st.ensure_border_fill(border_color="#7F7F7F", fill_color=HEAD_FILL)
SOFT_BF = st.ensure_border_fill(border_color="#7F7F7F", fill_color=SOFT_FILL)


def para(text="", size=10, bold=False, color=None, align=LEFT):
    # 빈 기본 글자 모양(함초롬바탕) 런이 끼지 않도록 한 런으로 만든다.
    return doc.add_paragraph(text, para_pr_id_ref=align, char_pr_id_ref=run(size, bold, color),
                             inherit_style=False)


def gap(size=5):
    """표 사이 간격용 작은 빈 줄."""
    para("", size=size)


def fill(cell, lines, size=9, bold=False, color=None, align=LEFT):
    """셀 내용을 여러 줄 문단으로 채운다."""
    if isinstance(lines, str):
        lines = [lines]
    first = cell.paragraphs[0]
    for r in list(first.runs):
        r.element.getparent().remove(r.element)
    first.element.set("paraPrIDRef", str(align))
    first.add_run(lines[0], char_pr_id_ref=run(size, bold, color))
    for line in lines[1:]:
        cell.add_paragraph(line, para_pr_id_ref=align, char_pr_id_ref=run(size, bold, color))


def table(rows, cols, widths):
    t = doc.add_table(rows, cols, width=TOTAL_W, border_fill_id_ref=GRID, para_pr_id_ref=ANCHOR)
    t.set_column_widths(widths)
    for r in range(rows):
        for c in range(cols):
            t.cell(r, c).set_margins(left=400, right=400, top=30, bottom=30)
    return t


def header_row(t, labels):
    for c, label in enumerate(labels):
        t.set_cell_border_fill(0, c, HEAD_BF)
        fill(t.cell(0, c), label, size=10, bold=True, color="#FFFFFF", align=CENTER)


def section_title(text):
    gap(3)
    para(text, size=12, bold=True, color=NAVY)


# ── 제목 ─────────────────────────────────────────────
# 첫 문단(구역 설정이 든 문단)은 비워 두되, 맨 위 빈 줄이 거의 보이지 않도록 아주 작게 만든다.
first = doc.paragraphs[0]
first.element.set("paraPrIDRef", str(ANCHOR))
for r in first.runs:
    r.element.set("charPrIDRef", str(run(1)))
# 빈 문서 기준으로 저장된 줄 배치 캐시는 지워 한글이 다시 계산하게 한다.
for seg in first.element.findall("{http://www.hancom.co.kr/hwpml/2011/paragraph}linesegarray"):
    first.element.remove(seg)
para(SUBTITLE, size=11, color="#595959", align=TITLE_PR)
para(TITLE, size=18, bold=True, color=NAVY, align=TITLE_PR)
gap(6)

# ── 기본 정보 ────────────────────────────────────────
t = table(len(INFO), 2, [1, 4])
for r, (k, v) in enumerate(INFO):
    t.set_cell_border_fill(r, 0, SOFT_BF)
    fill(t.cell(r, 0), k, size=10, bold=True, align=CENTER)
    fill(t.cell(r, 1), v, size=10)

# ── 당일 진행 순서 ───────────────────────────────────
total = sum(s[3] for s in STEPS)
section_title(f"1. 당일 진행 순서 (총 약 {total}분)")
para("※ 3번(20분)을 제외한 소요시간은 권장 기준이며 사업장 여건에 맞게 조정합니다.",
     size=9, color="#595959")
t = table(len(STEPS) + 1, 5, [5, 18, 10, 6, 48])
header_row(t, ["순서", "단계", "장소", "시간", "진행 내용"])
for r, (no, name, place, mins, items, _todo) in enumerate(STEPS, start=1):
    fill(t.cell(r, 0), no, size=11, bold=True, color=NAVY, align=CENTER)
    fill(t.cell(r, 1), name, size=10, bold=True)
    fill(t.cell(r, 2), place, align=CENTER)
    fill(t.cell(r, 3), f"{mins}분", align=CENTER)
    fill(t.cell(r, 4), [f"• {i}" for i in items])
    if no == "3":
        for c in range(5):
            t.set_cell_border_fill(r, c, SOFT_BF)

# ── 점검표 체크 방법·주의사항 ────────────────────────
section_title("2. 대책제안점검표 체크 방법·주의사항 (3단계에서 참여자에게 안내)")
t = table(len(CHECK_GUIDE), 2, [1, 5])
for r, (k, items) in enumerate(CHECK_GUIDE):
    t.set_cell_border_fill(r, 0, SOFT_BF)
    fill(t.cell(r, 0), k, size=10, bold=True, align=CENTER)
    fill(t.cell(r, 1), [f"• {i}" for i in items])

# ── 단계별 담당자 할 일 ──────────────────────────────
section_title("3. 단계별 담당자 할 일")
t = table(len(STEPS) + 1, 3, [6, 20, 40])
header_row(t, ["순서", "단계", "담당자 할 일"])
for r, (no, name, *_rest, todo) in enumerate(STEPS, start=1):
    fill(t.cell(r, 0), no, bold=True, align=CENTER)
    fill(t.cell(r, 1), name)
    fill(t.cell(r, 2), todo)

# ── 사전 준비물 ──────────────────────────────────────
section_title("4. 사전 준비물 체크")
# 1쪽에 맞추도록 준비물을 2열로 나눠 배치한다.
half = (len(PREP) + 1) // 2
t = table(half + 1, 4, [8, 1.5, 8, 1.5])
header_row(t, ["준비물", "확인", "준비물", "확인"])
for i, item in enumerate(PREP):
    r, c = i % half + 1, i // half * 2
    fill(t.cell(r, c), item)
    fill(t.cell(r, c + 1), "□", size=11, align=CENTER)

# ── 마무리 후 할 일 ──────────────────────────────────
section_title("5. 위험성평가 후 할 일")
t = table(len(AFTER) + 1, 2, [1, 5])
header_row(t, ["시점", "할 일"])
for r, (when, what) in enumerate(AFTER, start=1):
    t.set_cell_border_fill(r, 0, SOFT_BF)
    fill(t.cell(r, 0), when, bold=True, align=CENTER)
    fill(t.cell(r, 1), what)

gap()
para("※ 위험성평가는 노동자가 참여해야 합니다(산업안전보건법 제36조). "
     "참석자 명단과 진행 사진은 반드시 보관하세요.", size=9, color="#595959")

out = Path(__file__).parent / "위험성평가_당일운영절차_안내지.hwpx"
doc.save_to_path(out)
print(out)
