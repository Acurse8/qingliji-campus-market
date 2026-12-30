# -*- coding: utf-8 -*-
"""生成《Web技术及应用开发》期末大作业报告（Word）。"""

import json
import os
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH,
    WD_LINE_SPACING,
    WD_TAB_ALIGNMENT,
    WD_TAB_LEADER,
)
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE = r"D:\deepseek-harness\workspace\qingliji-campus-market"
SHOTS = os.path.join(BASE, "docs", "screenshots")
DIAGRAMS = os.path.join(BASE, "docs", "diagrams")
OUTPUT = os.path.join(BASE, "docs", "24_王灿_20241120156_Web技术及应用开发期末大作业报告.docx")
TOC_PAGES_FILE = os.path.join(BASE, "docs", "toc_pages.json")
HEADINGS = []

INK = RGBColor(0x14, 0x3C, 0x32)
JADE = RGBColor(0x1F, 0x7A, 0x5C)
GRAY = RGBColor(0x66, 0x66, 0x66)
LIGHT_GRAY = RGBColor(0x8A, 0x8A, 0x8A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BODY_FONT_CN = "宋体"
BODY_FONT_EN = "Times New Roman"
HEAD_FONT_CN = "黑体"
HEAD_FONT_EN = "Arial"

doc = Document()


# ----------------------------------------------------------------------------
# 基础工具
# ----------------------------------------------------------------------------
def set_run_font(run, cn=BODY_FONT_CN, en=BODY_FONT_EN, size=12, bold=False, color=None):
    run.font.name = en
    rpr = run._element.get_or_add_rPr()
    rpr.rFonts.set(qn("w:eastAsia"), cn)
    run.font.size = Pt(size)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def setup_section(section):
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.header_distance = Cm(1.5)
    section.footer_distance = Cm(1.5)


def add_page_field(paragraph, size=10.5):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "begin")
    run._r.append(fld)

    run = paragraph.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    run._r.append(instr)

    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "separate")
    run._r.append(fld)

    run = paragraph.add_run("1")
    set_run_font(run, size=size, color=GRAY)

    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "end")
    run._r.append(fld)


def set_page_number_format(section, fmt=None, start=None):
    sect_pr = section._sectPr
    pg_num = sect_pr.find(qn("w:pgNumType"))
    if pg_num is None:
        pg_num = OxmlElement("w:pgNumType")
        cols = sect_pr.find(qn("w:cols"))
        if cols is not None:
            cols.addprevious(pg_num)
        else:
            sect_pr.append(pg_num)
    if fmt:
        pg_num.set(qn("w:fmt"), fmt)
    if start is not None:
        pg_num.set(qn("w:start"), str(start))


def add_body(segments, indent=True, space_after=3, line=1.5, size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Pt(size * 2) if indent else Pt(0)
    pf.line_spacing = line
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.widow_control = True
    if isinstance(segments, str):
        segments = [(segments, False)]
    for text, bold in segments:
        run = p.add_run(text)
        set_run_font(run, size=size, bold=bold)
    return p


def P(text, **kwargs):
    return add_body(text, **kwargs)


def PR(segments, **kwargs):
    return add_body(segments, **kwargs)


def H1(text, page_break=False):
    HEADINGS.append({"level": 1, "text": text})
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.page_break_before = bool(page_break)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, cn=HEAD_FONT_CN, en=HEAD_FONT_EN, size=16, bold=True, color=INK)
    return p


def H2(text):
    HEADINGS.append({"level": 2, "text": text})
    p = doc.add_paragraph(style="Heading 2")
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, cn=HEAD_FONT_CN, en=HEAD_FONT_EN, size=13.5, bold=True, color=INK)
    return p


def H3(text):
    HEADINGS.append({"level": 3, "text": text})
    p = doc.add_paragraph(style="Heading 3")
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, cn=HEAD_FONT_CN, en=HEAD_FONT_EN, size=12, bold=True, color=INK)
    return p


def spacer(points=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(points)
    run = p.add_run("")
    run.font.size = Pt(1)
    return p


def add_caption_table(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, cn=HEAD_FONT_CN, en=HEAD_FONT_EN, size=10.5, bold=True, color=INK)
    return p


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_table_borders(table, color="D9D2C3"):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


def set_cell_margins(table, top=38, bottom=38, left=70, right=70):
    tbl_pr = table._tbl.tblPr
    margins = OxmlElement("w:tblCellMar")
    for side, value in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        margins.append(el)
    tbl_pr.append(margins)


def set_col_widths(table, widths):
    table.autofit = False
    for row in table.rows:
        for idx, width in enumerate(widths):
            if idx < len(row.cells):
                row.cells[idx].width = Cm(width)
    for idx, width in enumerate(widths):
        if idx < len(table.columns):
            table.columns[idx].width = Cm(width)


def add_table(caption, headers, rows, widths, font_size=10, center_cols=None, bold_first_col=False):
    if caption:
        add_caption_table(caption)
    center_cols = set(center_cols or [])
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    set_cell_margins(table)

    header_cells = table.rows[0].cells
    for i, text in enumerate(headers):
        cell = header_cells[i]
        cell.text = ""
        shade_cell(cell, "1F7A5C")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(str(text))
        set_run_font(run, cn=HEAD_FONT_CN, en=HEAD_FONT_EN, size=font_size, bold=True, color=WHITE)

    for row_idx, row in enumerate(rows):
        cells = table.add_row().cells
        for i, text in enumerate(row):
            cell = cells[i]
            cell.text = ""
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if row_idx % 2 == 1:
                shade_cell(cell, "F8F4EA")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.2
            run = p.add_run(str(text))
            set_run_font(
                run,
                size=font_size,
                bold=bold_first_col and i == 0,
            )

    set_col_widths(table, widths)

    # 表头重复 + 行内不分页
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)
    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        cant_split.set(qn("w:val"), "true")
        tr_pr.append(cant_split)

    spacer(6)
    return table


def add_figure(filename, caption, width_cm=15.5):
    path = os.path.join(SHOTS, filename)
    if not os.path.exists(path):
        path = os.path.join(DIAGRAMS, filename)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(path, width=Cm(width_cm))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(0)
    cap.paragraph_format.space_after = Pt(8)
    run = cap.add_run(caption)
    set_run_font(run, cn=HEAD_FONT_CN, en=HEAD_FONT_EN, size=10.5, color=GRAY)
    return p


def add_code(code, size=8.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.35)
    pf.right_indent = Cm(0.2)
    pf.space_before = Pt(3)
    pf.space_after = Pt(7)
    pf.line_spacing = 1.0
    pf.keep_together = True

    p_pr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F5F2EA")
    p_pr.append(shd)

    p_bdr = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "14")
    left.set(qn("w:space"), "7")
    left.set(qn("w:color"), "1F7A5C")
    p_bdr.append(left)
    p_pr.append(p_bdr)

    lines = code.strip("\n").split("\n")
    for idx, line in enumerate(lines):
        run = p.add_run(line)
        set_run_font(run, cn=BODY_FONT_CN, en="Consolas", size=size, color=RGBColor(0x22, 0x33, 0x2E))
        if idx < len(lines) - 1:
            run.add_break()
    return p


def add_rule(color="1F7A5C", size=10):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    p_pr = p._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    p_bdr.append(bottom)
    p_pr.append(p_bdr)
    return p


def add_toc_static(entries):
    """用从 PDF 回读的页码生成静态目录，避免打开文档时目录为空。"""
    toc_paragraphs = []
    for entry in entries:
        level = int(entry["level"])
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(2.5 if level == 1 else 0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pf.left_indent = Cm({1: 0.0, 2: 0.75, 3: 1.5}.get(level, 0.0))
        pf.right_indent = Cm(0)
        pf.tab_stops.add_tab_stop(Cm(15.9), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

        run = p.add_run(entry["text"])
        set_run_font(
            run,
            cn=HEAD_FONT_CN if level == 1 else BODY_FONT_CN,
            en=HEAD_FONT_EN if level == 1 else BODY_FONT_EN,
            size={1: 10.5, 2: 9.5, 3: 9}[level],
            bold=(level == 1),
            color=INK,
        )
        run = p.add_run("\t" + str(entry["page"]))
        set_run_font(
            run,
            cn=BODY_FONT_CN,
            en=BODY_FONT_EN,
            size={1: 10, 2: 9.5, 3: 9}[level],
            bold=(level == 1),
            color=INK,
        )
        toc_paragraphs.append(p)
    return toc_paragraphs


# ----------------------------------------------------------------------------
# 文档基础设置
# ----------------------------------------------------------------------------
normal = doc.styles["Normal"]
normal.font.name = BODY_FONT_EN
normal._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT_CN)
normal.font.size = Pt(12)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)

for name, size, before, after in (
    ("Heading 1", 16, 16, 8),
    ("Heading 2", 13.5, 12, 6),
    ("Heading 3", 12, 10, 4),
):
    style = doc.styles[name]
    style.font.name = HEAD_FONT_EN
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = INK
    style.element.rPr.rFonts.set(qn("w:eastAsia"), HEAD_FONT_CN)
    style.paragraph_format.space_before = Pt(before)
    style.paragraph_format.space_after = Pt(after)
    style.paragraph_format.line_spacing = 1.25

setup_section(doc.sections[0])


# ----------------------------------------------------------------------------
# 封面
# ----------------------------------------------------------------------------
cover = doc.sections[0]

def cover_p(text, size=14, bold=False, color=None, before=0, after=0, spacing=1.4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = spacing
    run = p.add_run(text)
    set_run_font(run, cn=(HEAD_FONT_CN if bold else BODY_FONT_CN), en=(HEAD_FONT_EN if bold else BODY_FONT_EN), size=size, bold=bold, color=color)
    return p


spacer(16)
logo_p = doc.add_paragraph()
logo_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
logo_p.paragraph_format.space_after = Pt(4)
logo_p.add_run().add_picture(os.path.join(DIAGRAMS, "logo.png"), width=Cm(1.9))

cover_p("云南大学软件学院", size=21, bold=True, color=INK, before=4, after=4, spacing=1.3)
cover_p("《Web技术及应用开发》期末大作业", size=15.5, bold=False, color=JADE, after=3)
add_rule()

spacer(18)
cover_p("青鲤集", size=38, bold=True, color=JADE, after=2, spacing=1.2)
cover_p("——校园闲置物品交易平台的设计与实现", size=19, bold=True, color=INK, after=6, spacing=1.4)
cover_p("Design and Implementation of a Campus Second-hand Marketplace Based on Vue 3 and Node.js", size=10.5, color=GRAY, after=4)

spacer(30)
info_lines = [
    "姓　　名：王　灿",
    "学　　号：20241120156",
    "专　　业：网络空间安全",
    "班　　级：3 班",
    "指导教师：",
]
for line in info_lines:
    cover_p(line, size=14, color=INK, after=3, spacing=1.42)

spacer(24)
cover_p("2026 年 12 月", size=13, color=GRAY, after=0)
spacer(8)
cover_p("云南大学 · 软件学院", size=11, color=GRAY, after=0)


# ----------------------------------------------------------------------------
# 成绩考核表
# ----------------------------------------------------------------------------
sec_grade = doc.add_section(WD_SECTION.NEW_PAGE)
setup_section(sec_grade)
sec_grade.top_margin = Cm(2.0)
sec_grade.bottom_margin = Cm(2.0)
sec_grade.footer.is_linked_to_previous = False
sec_grade.header.is_linked_to_previous = False

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(2)
p.paragraph_format.space_after = Pt(2)
run = p.add_run("成 绩 考 核 表")
set_run_font(run, cn=HEAD_FONT_CN, en=HEAD_FONT_EN, size=21, bold=True, color=INK)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(6)
run = p.add_run("《Web技术及应用开发》期末大作业 · 每人一份，请填写自评分，其它为教师填写")
set_run_font(run, size=9.5, color=GRAY)

# 信息表
info_table = doc.add_table(rows=4, cols=4)
info_table.style = "Table Grid"
info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
info_table.autofit = False
set_table_borders(info_table)
set_cell_margins(info_table, 42, 42, 80, 80)
set_col_widths(info_table, [2.7, 5.2, 2.7, 5.2])

info_rows = [
    ("姓　　名", "王　灿", "学　　号", "20241120156"),
    ("专　　业", "网络空间安全", "班　　级", "3 班"),
    ("项目名称", "青鲤集——校园闲置物品交易平台的设计与实现", "", ""),
    ("指导教师", "", "成　　绩", ""),
]
for r_idx, row in enumerate(info_rows):
    for c_idx, text in enumerate(row):
        if r_idx == 2 and c_idx in (2, 3):
            continue
        cell = info_table.cell(r_idx, c_idx)
        cell.text = ""
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        if r_idx == 2 and c_idx == 1:
            cell = cell.merge(info_table.cell(r_idx, 3))
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.2
        run = p.add_run(text)
        if c_idx in (0, 2):
            shade_cell(cell, "F4EFE3")
            set_run_font(run, cn=HEAD_FONT_CN, en=HEAD_FONT_EN, size=10.5, bold=True, color=INK)
        else:
            set_run_font(run, size=10.5)
        if r_idx == 0 and c_idx == 1:
            set_run_font(run, size=10.5, bold=True)

spacer(6)

add_caption_table("表 0-1  《Web技术及应用开发》期末大作业评分表")
rubric_rows = [
    ("1. 需求规格说明", "需求背景与目标明确，用户角色与使用场景完整，功能需求和非功能需求清晰，图表规范、文字表达质量高。", "15", "14", ""),
    ("2. 系统架构设计", "技术路线合理，客户端与服务端架构、数据交换方式、认证方式与部署结构说明清楚，架构图专业。", "20", "18", ""),
    ("3. API 设计及实现", "RESTful 接口设计规范、列表明细完整，服务端代码结构清晰，具备参数校验、错误处理与权限控制。", "25", "22", ""),
    ("4. 前端详细设计", "项目结构、路由、页面、组件、脚本与样式组织合理，MVVM 与组件化设计说明充分。", "20", "18", ""),
    ("5. 项目实现", "使用主流前端框架完成业务实现，组件化与 MVVM 落地，通过 AJAX 与服务器通信，功能可运行并通过测试。", "20", "18", ""),
    ("总　　分", "", "100", "90", ""),
]
add_table(
    "",
    ["评估项", "评估标准", "满分", "自评分", "教师评分"],
    rubric_rows,
    [3.0, 8.2, 1.4, 1.4, 1.8],
    font_size=8.8,
    center_cols={2, 3, 4},
    bold_first_col=True,
)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(3)
p.paragraph_format.space_after = Pt(3)
p.paragraph_format.line_spacing = 1.3
p.paragraph_format.first_line_indent = Pt(20)
run = p.add_run("自评说明：")
set_run_font(run, size=10, bold=True)
run = p.add_run(
    "项目完成了需求分析、系统架构、RESTful API、Vue 3 前端、SQLite 数据库、部署与测试的完整闭环，"
    "功能可运行、代码结构清晰，接口与界面自动化检查全部通过；图片上传、实时私信、刷新令牌与审核日志等仍有提升空间。"
)
set_run_font(run, size=10)

p = doc.add_paragraph()
p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p.paragraph_format.space_before = Pt(5)
run = p.add_run("学生签名：王　灿　　　　日期：2026 年 12 月 30 日")
set_run_font(run, size=10)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(2)
run = p.add_run("教师评语：")
set_run_font(run, cn=HEAD_FONT_CN, en=HEAD_FONT_EN, size=10.5, bold=True)

comment_table = doc.add_table(rows=1, cols=1)
comment_table.style = "Table Grid"
comment_table.alignment = WD_TABLE_ALIGNMENT.CENTER
comment_table.autofit = False
set_table_borders(comment_table)
set_col_widths(comment_table, [15.6])
cell = comment_table.cell(0, 0)
p = cell.paragraphs[0]
run = p.add_run("")
set_run_font(run, size=10.5)
# 用行高占位
tr_pr = comment_table.rows[0]._tr.get_or_add_trPr()
tr_height = OxmlElement("w:trHeight")
tr_height.set(qn("w:val"), str(int(2.6 / 2.54 * 1440)))
tr_height.set(qn("w:hRule"), "atLeast")
tr_pr.append(tr_height)

p = doc.add_paragraph()
p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p.paragraph_format.space_before = Pt(4)
run = p.add_run("任课教师（签名）：__________________　　日期：______ 年 ____ 月 ____ 日")
set_run_font(run, size=10)


# ----------------------------------------------------------------------------
# 目录
# ----------------------------------------------------------------------------
sec_toc = doc.add_section(WD_SECTION.NEW_PAGE)
setup_section(sec_toc)
sec_toc.header.is_linked_to_previous = False
sec_toc.footer.is_linked_to_previous = False
set_page_number_format(sec_toc, fmt="lowerRoman", start=1)
add_page_field(sec_toc.footer.paragraphs[0])

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(0)
run = p.add_run("目　　录")
set_run_font(run, cn=HEAD_FONT_CN, en=HEAD_FONT_EN, size=22, bold=True, color=INK)
toc_rule = add_rule()
toc_rule.paragraph_format.space_before = Pt(1)
toc_rule.paragraph_format.space_after = Pt(2)

toc_entries = None
if os.path.exists(TOC_PAGES_FILE):
    with open(TOC_PAGES_FILE, "r", encoding="utf-8") as fh:
        toc_entries = json.load(fh)

if toc_entries:
    add_toc_static(toc_entries)
else:
    placeholder = doc.add_paragraph()
    placeholder.paragraph_format.space_before = Pt(12)
    run = placeholder.add_run("（目录页码将在最终构建时写入。）")
    set_run_font(run, size=10.5, color=GRAY)


# ----------------------------------------------------------------------------
# 正文
# ----------------------------------------------------------------------------
sec_body = doc.add_section(WD_SECTION.NEW_PAGE)
setup_section(sec_body)
sec_body.footer.is_linked_to_previous = False
set_page_number_format(sec_body, fmt="decimal", start=1)
add_page_field(sec_body.footer.paragraphs[0])

sec_body.header.is_linked_to_previous = False
header_p = sec_body.header.paragraphs[0]
header_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = header_p.add_run("《Web技术及应用开发》期末大作业  ·  青鲤集校园闲置交易平台")
set_run_font(run, size=9, color=GRAY)
p_pr = header_p._p.get_or_add_pPr()
p_bdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "4")
bottom.set(qn("w:space"), "2")
bottom.set(qn("w:color"), "CFE0D8")
p_bdr.append(bottom)
p_pr.append(p_bdr)


# ============================== 第 1 章 ==============================
H1("1 需求规格说明")
H2("1.1 项目背景与目标")
P("在高校校园里，教材、文具、台灯、收纳箱、单车、数码配件等物品的使用周期往往只有一两个学期。每到开学季，新生需要购买二手教材和生活用品；每到毕业季，毕业生又需要集中处理带不走的物品。这种时间上的错位带来了大量可流转的闲置资源。")
P("目前同学们主要依托班级群、二手交易群、校园墙等渠道发布信息。这些渠道使用门槛低，但存在明显问题：信息按时间流排列，很快被聊天记录淹没，难以检索；物品成色、价格、交易校区等关键信息格式不统一；缺少预订与成交状态记录，同一件物品可能被多人重复询问；交易纠纷发生后也难以追溯。")
P("针对上述问题，本项目设计并实现了“青鲤集”校园闲置物品交易平台。平台面向云南大学在校学生，围绕“发布—发现—沟通—成交—管理”的流转过程，提供闲置发布、分类检索、收藏、私信、预订、订单状态流转和个人中心等功能，并为管理员提供数据看板与商品上下架能力。")
P("项目的设计目标可以概括为四点：一是用现代前端技术实现一个结构清晰、可维护的单页应用；二是通过 RESTful API 与服务器端进行 JSON 数据交换，完整覆盖登录认证和业务数据；三是采用 MVVM 和组件化设计，将视图、状态与数据访问分离；四是在界面和交互上贴近校园用户的使用习惯，支持手机端浏览。")
P("需要说明的是，平台不接入在线支付、物流配送和实名认证，交易以校内当面验货为主，平台只承担信息发布、沟通撮合和状态记录职责。图片支持外链地址，缺省时使用分类插画封面。这一范围取舍既符合课程周期，也符合“最小必要”的个人信息处理原则；支付、实名与即时通信可作为后续扩展方向。")

H2("1.2 用户角色与使用场景")
P("系统包含普通用户和管理员两类角色。普通用户可以同时是买家和卖家：既可以发布自己的闲置，也可以浏览、收藏、预订他人的闲置。管理员负责查看运营数据、查看用户列表以及对商品执行上下架操作。两类角色的区别在服务端和前端路由两层同时校验。")
add_table(
    "表 1-1  用户角色与核心诉求",
    ["角色", "典型用户", "核心诉求", "主要功能"],
    [
        ("普通用户（买家）", "想买二手教材、数码、生活用品的同学", "快速找到合适物品，交易安心", "搜索、筛选、详情、收藏、预订、私信"),
        ("普通用户（卖家）", "即将毕业或想清理闲置的同学", "把闲置快速转给需要的同学", "发布、编辑、上下架、订单处理、私信"),
        ("管理员", "平台运营与内容维护人员", "掌握运行情况，处理异常商品", "数据看板、用户列表、商品上下架"),
    ],
    [3.0, 4.6, 4.0, 4.2],
    font_size=9.5,
    bold_first_col=True,
)
P("典型使用场景如下：场景一，开学前，大一学生在集市中搜索“高数”，按价格排序后查看几本教材的成色和校区，收藏其中一本并预订，双方在图书馆门口完成面交；场景二，毕业前夕，大四学生把台灯、收纳箱和吉他拍照后依次发布，在个人中心回复买家的预订，完成交易后物品自动变为已售出；场景三，管理员发现某件商品描述违规，在运营看板中下架该商品，并查看最近注册用户和订单分布。")
P("这三类场景分别覆盖了“发现—预订”“发布—成交”“管理—处置”的完整闭环，也是后文功能设计和测试用例的主要依据。")

H2("1.3 功能需求")
P("将上述场景拆解为功能模块，可以得到图 1-1 所示的功能结构。系统功能围绕用户与认证、闲置管理、交易与沟通、个人中心与运营四个部分组织。")
add_figure("func.png", "图 1-1  青鲤集功能结构图", 15.5)
P("各模块的具体功能点见表 1-2。优先级分为必须、应该和可以：必须项构成可运行的核心闭环，应该项提升使用体验，可以项作为扩展留白。")
add_table(
    "表 1-2  功能需求清单",
    ["模块", "功能点", "说明", "优先级"],
    [
        ("用户与认证", "注册", "用户名 3—20 位且唯一，密码 6—32 位并用 bcrypt 哈希存储", "必须"),
        ("用户与认证", "登录 / 退出", "校验密码后签发 7 天有效的 JWT，前端保存登录态", "必须"),
        ("用户与认证", "个人资料", "修改昵称、常驻校区和联系方式", "必须"),
        ("用户与认证", "角色权限", "普通用户与管理员；管理端接口仅管理员可访问", "必须"),
        ("闲置管理", "发布闲置", "填写标题、描述、分类、成色、价格、原价、校区和图片地址", "必须"),
        ("闲置管理", "编辑与删除", "仅发布者或管理员可操作；已预订/售出的闲置不可编辑", "应该"),
        ("闲置管理", "上架与下架", "在“在售”与“已下架”之间切换，下架物品不出现在公开列表", "必须"),
        ("闲置管理", "浏览与详情", "分页列表、浏览量统计、同类推荐", "必须"),
        ("闲置管理", "搜索与筛选", "标题/描述模糊搜索，分类、成色、校区组合筛选", "必须"),
        ("闲置管理", "排序", "最新、最多浏览、价格升序、价格降序", "应该"),
        ("交易与沟通", "收藏", "收藏/取消收藏，列表和详情显示收藏数", "应该"),
        ("交易与沟通", "发起预订", "填写留言；同一物品仅允许一条活跃订单", "必须"),
        ("交易与沟通", "订单流转", "接受、拒绝、完成、取消；联动物品状态", "必须"),
        ("交易与沟通", "私信", "围绕物品的买卖双方会话，支持历史消息与未读计数", "应该"),
        ("个人中心", "我的发布", "查看状态、编辑、上下架、删除", "必须"),
        ("个人中心", "订单记录", "区分我买到的、我卖出的及各自可执行操作", "必须"),
        ("个人中心", "收藏与消息", "收藏列表、会话列表", "应该"),
        ("运营管理", "数据看板", "在售/已售/用户/订单、分类分布和订单状态分布", "应该"),
        ("运营管理", "用户与商品管理", "最近用户列表、商品上下架", "应该"),
        ("公共数据", "首页统计", "在售数量、用户数、完成订单数和分类在售数量", "必须"),
    ],
    [2.2, 2.8, 9.0, 1.8],
    font_size=9,
    center_cols={3},
    bold_first_col=True,
)

H2("1.4 非功能需求")
P("性能方面，系统面向校园网络和小规模并发。物品列表使用 SQLite 索引与 LIMIT/OFFSET 分页，pageSize 上限为 48，避免一次加载全部数据；前端按路由懒加载，首屏只加载必要代码。在本机回环环境对列表、搜索、统计接口各进行 60 次请求测量，平均响应时间分别为 2.21 ms、1.39 ms、1.24 ms，P95 分别为 3.61 ms、1.96 ms、1.84 ms。该数据不含首次冷启动与页面渲染时间，仅用于说明接口在本机条件下的开销。")
P("安全方面，密码使用 bcrypt 哈希，登录后签发 7 天有效期的 JWT；服务端对每个受保护接口执行身份与角色校验，对涉及资源归属的操作校验 seller_id、buyer_id 和当前订单状态；所有 SQL 使用参数绑定，避免拼接注入；前端模板默认转义输出，不使用 v-html；错误响应只返回可读的 message，不泄露堆栈。需要承认，token 存放在 localStorage 中理论上会放大 XSS 风险，后续可改为 HttpOnly Cookie 并配合 CSRF 防护。")
P("易用性方面，关键流程均有加载、空数据、错误与成功提示；按钮在不可用时给出禁用态；弹窗支持 Esc 关闭；表单提供占位符与错误信息；移动端在 390×844 视口下无横向溢出。可维护性方面，前端按视图、组件、状态、接口分层，后端按业务域拆分路由，分类与状态映射集中在 constants.js，环境变量、种子数据与冒烟测试均可独立运行。兼容性方面，使用标准 Fetch、ES Module 与 CSS Grid/Flex，面向现代浏览器。")
add_table(
    "表 1-3  非功能需求与落地方式",
    ["类别", "要求", "落地方式"],
    [
        ("性能", "列表与统计快速响应，不一次加载全部数据", "状态/分类/卖家索引，LIMIT/OFFSET 分页，pageSize 上限 48，路由懒加载"),
        ("安全", "身份可信、越权不可为、输入可控", "bcryptjs 哈希，JWT 校验，角色与归属校验，参数绑定，统一错误响应"),
        ("易用性", "信息清晰、状态可感知、手机可用", "加载/空/错误态，Toast，禁用态，响应式断点，Esc 关闭弹窗"),
        ("兼容性", "现代浏览器自适应", "标准 Fetch，ES Module，Vite 构建，Grid/Flex 布局"),
        ("可维护性", "分层清晰、配置集中", "视图/组件/状态/api 分层，constants，.env，种子数据与 smoke-test"),
        ("隐私", "最少收集个人信息", "不采集实名与支付信息；联系方式仅登录后可见；缺省分类封面"),
    ],
    [2.2, 5.4, 8.2],
    font_size=9.5,
    bold_first_col=True,
)

H2("1.5 可行性与实施约束")
P("技术可行性：Vue 3、Vite、Tailwind CSS、Pinia、Vue Router 都是成熟的前端方案；Node.js 24 内置 node:sqlite，无需额外编译原生数据库驱动；Express 5 提供轻量路由与中间件；JWT 与 bcryptjs 可直接通过 npm 获取。上述技术在本机 Windows 11 环境均可安装并运行。")
P("经济可行性：项目全部使用开源软件，开发、构建与部署均可在普通个人电脑上完成，无额外软件采购成本。操作可行性：交互流程与校园二手交易的习惯一致，用户无需学习新的交易概念；管理员端以看板与表格为主，操作路径短。")
P("社会与伦理影响：平台促进物品循环利用，减少毕业季浪费；同时应避免将交易引向校外和诈骗，因此界面反复提示校内面交、验货后确认，不提供在线支付；联系方式仅对登录用户可见，且不收集身份证、银行卡等敏感信息。平台的管理能力也有限，仅支持上下架和统计，后续可增加举报、审核日志与违规处置规则。")
P("受课程周期限制，系统定位为单机单库的教学项目：数据库为本地 SQLite 文件，服务为单进程 Node.js，未做集群与容器化；图片以 URL 方式录入，未接入对象存储与文件上传；私信通过按需拉取消息，未使用 WebSocket 实时推送。这些制约不影响核心业务闭环，将在第 5.5 节进一步讨论改进方案。")

# ============================== 第 2 章 ==============================
H1("2 系统架构设计")

H2("2.1 技术选型")
P("系统采用前后端分离的 B/S 架构：客户端为 Vue 3 单页应用，服务端为 Node.js + Express 提供的 RESTful API，两端通过 HTTP 和 JSON 交换数据。前端代码由 Vite 构建，样式使用 Tailwind CSS 4，路由采用 Vue Router，登录态由 Pinia 管理；服务端使用 node:sqlite 读写本地数据库，使用 JWT 完成无状态认证，使用 bcryptjs 存储密码哈希。")
P("选择这些技术主要基于三点考虑：第一，Vue 的组合式 API 与 Pinia、Vue Router 配合自然，适合实现课程要求的 MVVM 与组件化[1][4][5]；第二，Vite 开发启动快，生产构建支持按路由拆分代码[2]；第三，Tailwind CSS 的原子类与 @theme 变量便于在保持视觉一致的同时快速迭代[3]。服务端选择 Express 而非更重的框架，是因为本项目接口规模适中，Express 的路由与中间件足以表达清楚，且依赖少、启动快[6]。数据库使用 Node 内置的 node:sqlite，避免原生模块编译问题，便于在 Windows 环境直接运行[7]。")
add_table(
    "表 2-1  技术选型",
    ["层次", "技术", "版本", "选型理由"],
    [
        ("前端框架", "Vue", "3.5.48", "组合式 API，响应式数据与组件化"),
        ("构建工具", "Vite", "8.4.6", "开发冷启动快，生产构建与路由代码分割"),
        ("CSS 框架", "Tailwind CSS", "4.3.5", "原子类与 @theme 自定义设计变量"),
        ("状态管理", "Pinia", "4.1.1", "轻量，与 Vue 组合式 API 契合"),
        ("路由", "Vue Router", "5.7.7", "路由懒加载、导航守卫、History 模式"),
        ("服务端运行时", "Node.js", "24.21.0", "内置 node:sqlite，生态成熟"),
        ("Web 框架", "Express", "5.3.0", "路由与中间件简洁，易于组织 REST API"),
        ("数据库", "node:sqlite", "Node 内置", "零额外依赖，单文件便于课程演示"),
        ("认证", "jsonwebtoken + bcryptjs", "9.0.3 / 3.0.3", "JWT 签发校验与密码哈希"),
        ("界面测试", "Playwright-core", "1.66.1", "驱动本机 Edge 做端到端界面验证"),
    ],
    [2.4, 4.4, 2.3, 6.7],
    font_size=9.5,
    bold_first_col=True,
)

H2("2.2 总体架构")
P("系统总体架构如图 2-1 所示，自上而下分为表现层、通信层、服务层和数据层。表现层由页面、组件、路由、状态与样式构成；通信层封装 fetch 请求、Token 注入与错误解析；服务层按业务域拆分认证、闲置、收藏、订单、私信、统计和管理路由；数据层由 users、items、favorites、orders、messages 五张表组成。")
add_figure("arch.png", "图 2-1  系统总体架构图", 15.5)
P("一次典型的页面访问流程如下：浏览器请求前端页面，生产环境下由 Express 托管 web/dist 并返回 index.html；Vue Router 根据路径懒加载对应视图；视图在 onMounted 或路由参数变化时调用 api/http.js 中的 request；request 从 localStorage 读取 Token 并附带 Authorization 头，服务端中间件解析 JWT、查询用户、校验角色与归属；路由处理函数通过参数化 SQL 读写 SQLite，最终以 JSON 返回；视图根据响应更新响应式状态，模板自动重新渲染。")
P("在开发环境下，Vite 运行在 5173 端口，/api 请求通过 server.proxy 转发到 Express 的 3001 端口，避免跨域配置；生产环境下先执行 npm run build 生成 web/dist，再启动 Express，后端在检测到 dist 目录时自动托管静态资源，并对非 /api 路径返回 index.html，以支持 History 路由刷新。")

H2("2.3 前后端数据交换方式")
P("前后端统一使用 JSON 作为数据交换格式，请求头 Content-Type 为 application/json，认证信息放在 Authorization: Bearer <token> 中。客户端使用浏览器原生 Fetch API 发起 AJAX 请求[8]，按语义使用 GET、POST、PUT、PATCH、DELETE。成功时返回相应资源，列表查询返回数组或带分页信息的对象；失败时返回统一的 {\"message\": \"...\"} 结构，并配合 HTTP 状态码表达错误类别。")
add_table(
    "表 2-2  HTTP 状态码与响应约定",
    ["状态码", "含义", "响应示例"],
    [
        ("200 / 201", "请求成功 / 资源创建成功", "返回资源对象或分页对象"),
        ("400", "参数缺失或格式不合法", "{\"message\":\"价格需为 0 到 999999 之间的数字\"}"),
        ("401", "未登录或登录失效", "{\"message\":\"请先登录后再操作\"}"),
        ("403", "已登录但无权限", "{\"message\":\"只能编辑自己发布的闲置\"}"),
        ("404", "资源不存在", "{\"message\":\"这件闲置不存在或已被删除\"}"),
        ("409", "状态冲突或唯一性冲突", "{\"message\":\"这件闲置当前不可预订\"}"),
        ("500", "未预期错误", "{\"message\":\"服务器内部错误，请稍后再试\"}"),
    ],
    [2.0, 5.0, 8.8],
    font_size=9.5,
    center_cols={0},
    bold_first_col=True,
)
P("列表接口支持 q、category、condition、campus、sort、page、pageSize 等查询参数，其中 pageSize 上限为 48；查询结果统一返回 items、total、page、pageSize、totalPages 五个字段。下面是一次分页查询的示例。")
add_code(
    '''GET /api/items?category=digital&sort=price_asc&page=1&pageSize=12

HTTP/1.1 200 OK
{
  "items": [
    { "id": 4, "title": "罗技 M330 静音无线鼠标", "price": 55, "status": "on_sale" }
  ],
  "total": 14, "page": 1, "pageSize": 12, "totalPages": 2
}'''
)
P("字段命名方面，数据库使用 snake_case，接口返回使用 camelCase，由 server/src/serializers.js 统一转换；价格以数字返回，时间使用 ISO 8601 字符串，前端再由 utils/format.js 转为本地日期和相对时间。这样既保持了数据库的常规写法，也让前端使用更自然。")

H2("2.4 认证与权限设计")
P("认证流程如下：（1）注册时服务端校验用户名唯一性和密码长度，用 bcryptjs 的 hashSync 生成哈希后写入 users[10]；（2）登录时按用户名查询用户，用 compareSync 校验密码，通过后用 jsonwebtoken 签发 token，载荷包含用户 id 和 role，有效期 7 天[9]；（3）受保护接口读取 Authorization 头，verify 后按 id 查询用户，挂到 req.user；（4）需要角色的接口再校验 role，涉及资源归属的接口校验 seller_id、buyer_id 或订单参与方；（5）前端在 Pinia 中保存 token 与 user，路由守卫按 meta.requiresAuth 和 meta.requiresAdmin 拦截未授权访问，收到 401 时触发全局事件退出登录。")
P("权限划分见表 2-3。需要强调的是，前端的隐藏按钮只是体验优化，真正的权限判断全部在服务端完成：例如普通用户直接调用管理员接口会得到 403；非发布者尝试编辑物品会得到 403；未登录用户访问订单会得到 401。")
add_table(
    "表 2-3  权限划分",
    ["资源 / 操作", "未登录", "普通用户", "管理员"],
    [
        ("浏览集市与物品详情", "允许", "允许", "允许"),
        ("发布、编辑、删除自己的闲置", "禁止", "允许（本人）", "允许"),
        ("预订他人闲置、管理自己的订单", "禁止", "允许（参与方）", "参与订单时允许"),
        ("收藏、私信、个人中心", "禁止", "允许", "允许"),
        ("运营看板、用户列表、商品上下架", "禁止", "禁止", "允许"),
    ],
    [6.0, 2.8, 3.6, 3.4],
    font_size=9.5,
    center_cols={1, 2, 3},
    bold_first_col=True,
)
P("JWT 密钥通过环境变量 JWT_SECRET 注入，代码中提供开发默认值；部署时应替换为随机长字符串。JWT 无状态、易扩展，但也存在无法主动吊销的缺点；当前系统通过 7 天短期有效期和 401 自动退出缓解，后续可引入刷新令牌与黑名单。")

H2("2.5 部署结构")
P("工程分为 server 与 web 两个子目录，根目录 package.json 提供统一脚本。server 负责 API、数据库和种子数据；web 负责页面与构建；docs 存放报告、截图和配图；server/data 下的 SQLite 文件在 .gitignore 中排除，首次启动时自动建表并写入演示数据。表 2-4 给出了主要目录的职责。")
add_table(
    "表 2-4  工程目录与职责",
    ["路径", "职责"],
    [
        ("package.json", "根脚本：install:all、dev:server、dev:web、seed、build、start"),
        ("server/src/index.js", "Express 入口：CORS、JSON、日志、路由挂载、静态托管与错误中间件"),
        ("server/src/db.js", "SQLite 连接、数据表与索引初始化、外键开关"),
        ("server/src/seed.js", "种子用户、17 件闲置、收藏、订单与私信"),
        ("server/src/utils.js", "JWT、鉴权中间件、HttpError、参数校验与统一包装"),
        ("server/src/serializers.js", "数据库字段到接口 camelCase 字段的转换"),
        ("server/src/routes/", "auth、items、favorites、orders、messages、stats、admin 七个路由模块"),
        ("server/scripts/smoke-test.mjs", "30 项接口冒烟断言"),
        ("web/src/main.js", "创建应用、挂载 Pinia 与 Router、启动前恢复登录态"),
        ("web/src/router/", "路由表、懒加载、登录与管理员守卫、页面标题"),
        ("web/src/stores/auth.js", "Pinia 认证状态与登录、注册、退出、资料更新"),
        ("web/src/views/", "9 个路由级页面"),
        ("web/src/components/", "18 个通用、业务与个人中心组件"),
        ("web/src/api/http.js", "Fetch 封装、Token 注入、错误处理、401 事件"),
        ("web/src/assets/main.css", "Tailwind 入口、主题变量、组件类与动画"),
        ("docs/", "报告、截图、配图与构建脚本"),
    ],
    [5.2, 10.6],
    font_size=9,
    bold_first_col=True,
)
P("开发部署时，先安装依赖，分别启动 server 与 web，Vite 代理 /api；生产部署时，先构建 web，再启动 server，Express 会托管 web/dist 并处理前端路由回退。相关命令与演示账号在第 5.4 节给出。")

H2("2.6 数据库设计")
P("数据库采用 SQLite，文件位于 server/data/qingliji.db。服务启动时执行 initDb 创建表、索引和检查约束，并在用户表为空时调用 seedIfEmpty 写入 5 个用户、17 件闲置、若干收藏、订单和私信。数据库开启外键约束 PRAGMA foreign_keys = ON。")
add_table(
    "表 2-5  数据表设计",
    ["表名", "主要字段", "说明"],
    [
        ("users", "id, username, password_hash, nickname, campus, contact, role, avatar_color, created_at", "用户与角色；username 唯一，role 限定 user/admin"),
        ("items", "id, seller_id, title, description, price, original_price, category, condition, campus, image, status, views, created_at, updated_at", "闲置物品；status 限定 on_sale/reserved/sold/off_shelf，seller_id 外键"),
        ("favorites", "user_id, item_id, created_at", "收藏关系；(user_id, item_id) 联合主键，删除时级联"),
        ("orders", "id, item_id, buyer_id, seller_id, status, message, reply, created_at, updated_at", "交易订单；status 限定五种状态，item_id 外键 RESTRICT"),
        ("messages", "id, item_id, sender_id, receiver_id, content, read_at, created_at", "物品维度的私信；item_id 外键级联，read_at 为空表示未读"),
    ],
    [2.2, 8.2, 5.4],
    font_size=9,
    bold_first_col=True,
)
P("关系上，一个用户可以发布多件闲置，也可以作为买家或卖家参与多个订单；一件闲置可以对应多条订单和私信，但同一时刻只允许存在一条 pending 或 accepted 的活跃订单，这一约束在业务层检查；收藏是用户与物品之间的多对多关系，通过联合主键表实现。为提升查询性能，items 表在 status、category、seller_id 上建立索引，orders 表在 item_id、buyer_id、seller_id 上建立索引，messages 表在 item_id、receiver_id 上建立索引。")
add_code(
    '''CREATE TABLE items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  seller_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title TEXT NOT NULL, price REAL NOT NULL,
  status TEXT NOT NULL DEFAULT 'on_sale'
    CHECK (status IN ('on_sale','reserved','sold','off_shelf')),
  ...
);
CREATE TABLE orders (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  item_id INTEGER NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
  buyer_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  status TEXT NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending','accepted','rejected','completed','cancelled')),
  ...
);'''
)


# ============================== 第 3 章 ==============================
H1("3 API 设计与实现")

H2("3.1 设计原则")
P("API 设计遵循 REST 风格：URL 表示资源，HTTP 方法表示动作，状态码表示结果。路由统一以 /api 为前缀，按资源划分为 auth、items、favorites、orders、messages、stats、admin 七个模块；数据使用 JSON；认证使用无状态 JWT；服务端不保存会话。")
P("在实现上，后端没有使用 NestJS，而是采用更轻量的 Express 路由 + 中间件组织方式。每个路由文件只负责一个业务域，通过 authRequired、authOptional、adminRequired 获取用户身份，通过 requireString、toPositiveInt 和 parseItemInput 做参数校验，通过 wrap 统一捕获同步/异步异常，再交给全局错误中间件转换为 HTTP 响应。")

H2("3.2 API 列表")
P("系统共提供 24 个接口，其中公开接口 6 个（含健康检查和统计），需登录接口 15 个，管理员接口 3 个；部分公开接口在携带 Token 时会额外返回收藏状态或联系方式。完整列表见表 3-1。")
api_rows = [
    ("GET", "/api/health", "公开", "健康检查"),
    ("POST", "/api/auth/register", "公开", "注册并返回 token 与用户"),
    ("POST", "/api/auth/login", "公开", "校验用户名密码并登录"),
    ("GET", "/api/auth/me", "需登录", "获取当前用户"),
    ("PUT", "/api/auth/me", "需登录", "修改昵称、校区、联系方式"),
    ("GET", "/api/items", "公开（可选登录）", "分页、搜索、筛选、排序"),
    ("GET", "/api/items/mine", "需登录", "我的发布，可按状态筛选"),
    ("GET", "/api/items/:id", "公开（可选登录）", "详情、卖家、收藏状态、同类推荐"),
    ("POST", "/api/items", "需登录", "发布闲置"),
    ("PUT", "/api/items/:id", "需登录（本人/管理员）", "编辑物品"),
    ("PATCH", "/api/items/:id/status", "需登录（本人/管理员）", "上架 / 下架"),
    ("DELETE", "/api/items/:id", "需登录（本人/管理员）", "删除无订单记录的物品"),
    ("POST", "/api/items/:id/favorite", "需登录", "收藏 / 取消收藏"),
    ("GET", "/api/favorites", "需登录", "收藏列表"),
    ("GET", "/api/orders", "需登录", "我的订单（买到的与卖出的）"),
    ("POST", "/api/orders", "需登录", "发起预订"),
    ("PATCH", "/api/orders/:id", "需登录（买卖双方）", "接受 / 拒绝 / 完成 / 取消"),
    ("GET", "/api/messages/conversations", "需登录", "会话列表与未读数"),
    ("GET", "/api/messages", "需登录", "指定物品与对方的聊天记录，并标记已读"),
    ("POST", "/api/messages", "需登录", "发送私信"),
    ("GET", "/api/stats", "公开", "首页统计与分类在售数量"),
    ("GET", "/api/admin/overview", "管理员", "运营看板数据"),
    ("GET", "/api/admin/users", "管理员", "用户列表"),
    ("PATCH", "/api/admin/items/:id/status", "管理员", "商品上下架"),
]
add_table(
    "表 3-1  API 列表",
    ["方法", "路径", "认证", "说明"],
    api_rows,
    [1.4, 5.9, 3.0, 5.5],
    font_size=8.5,
    center_cols={0},
)

H2("3.3 关键接口实现")
H3("3.3.1 认证与鉴权")
P("登录接口先校验用户名和密码，再签发 JWT。鉴权中间件从 Authorization 头读取 Bearer Token，校验签名和过期时间后查询用户；若用户不存在或 Token 无效则返回 401。以下代码摘自 server/src/routes/auth.js 与 server/src/utils.js。")
add_code(
    '''const user = db.prepare('SELECT * FROM users WHERE username = ?').get(username);
if (!user || !bcrypt.compareSync(password, user.password_hash)) {
  throw new HttpError(401, '用户名或密码不正确');
}
res.json({ token: signToken(user), user: toUser(user) });

// utils.js
export function signToken(user) {
  return jwt.sign({ sub: String(user.id), role: user.role }, JWT_SECRET, {
    expiresIn: '7d',
  });
}
export function authRequired(req, res, next) {
  const user = resolveUser(req);
  if (!user) return next(new HttpError(401, '请先登录后再操作'));
  req.user = user;
  return next();
}'''
)
P("密码哈希使用 bcryptjs，注册时 cost 为 10；token 只保存用户 id 和角色，不保存密码等敏感信息。")

H3("3.3.2 搜索筛选与分页")
P("物品列表接口由 server/src/routes/items.js 实现。代码根据查询参数动态拼接 WHERE 条件，但所有值都通过 ? 占位符绑定；排序字段来自白名单 SORT_SQL，避免把用户输入拼进 SQL。")
add_code(
    '''const where = [];
const params = [];
where.push('i.status = ?');
params.push(req.query.status === 'sold' ? 'sold' : 'on_sale');
const q = String(req.query.q || '').trim();
if (q) {
  where.push('(i.title LIKE ? OR i.description LIKE ?)');
  params.push(`%${q}%`, `%${q}%`);
}
if (category && CATEGORY_KEYS.includes(category)) {
  where.push('i.category = ?');
  params.push(category);
}
const total = Number(db.prepare(
  `SELECT COUNT(*) AS count FROM items i ${whereSql}`
).get(...params).count);
const rows = db.prepare(
  `${ITEM_SELECT} ${whereSql} ORDER BY ${orderBy} LIMIT ? OFFSET ?`
).all(...params, pageSize, (page - 1) * pageSize);'''
)
P("排序支持 latest、hot、price_asc、price_desc 四种；pageSize 被限制在 1—48 之间，页码最小为 1。查询总数和当前页分别执行，返回 total、totalPages 供前端渲染分页。")

H3("3.3.3 订单状态机")
P("订单与物品状态联动是本项目的核心业务规则。订单状态包括 pending、accepted、rejected、completed、cancelled，物品状态包括 on_sale、reserved、sold、off_shelf。二者关系如图 3-1 所示：卖家接受预订后订单变为 accepted、物品变为 reserved；买家或卖家确认完成后订单变为 completed、物品变为 sold；取消或拒绝时，若物品处于 reserved 则恢复为 on_sale。")
add_figure("order-flow.png", "图 3-1  订单状态流转图", 15.5)
P("服务端在 PATCH /api/orders/:id 中根据 action 和当前状态校验参与者身份。以下为订单处理的核心片段：")
add_code(
    '''if (action === 'accept') {
  if (!isSeller) throw new HttpError(403, '只有卖家可以接受预订');
  if (order.status !== 'pending') throw new HttpError(409, '当前订单状态不能接受');
  if (item.status !== 'on_sale') throw new HttpError(409, '物品当前状态无法接受预订');
  db.prepare("UPDATE orders SET status = 'accepted', updated_at = ? WHERE id = ?").run(now, id);
  db.prepare("UPDATE items SET status = 'reserved', updated_at = ? WHERE id = ?").run(now, item.id);
} else if (action === 'complete') {
  if (order.status !== 'accepted') throw new HttpError(409, '只有已接受的订单才能完成');
  db.prepare("UPDATE orders SET status = 'completed', updated_at = ? WHERE id = ?").run(now, id);
  db.prepare("UPDATE items SET status = 'sold', updated_at = ? WHERE id = ?").run(now, item.id);
} else if (action === 'cancel') {
  if (!['pending', 'accepted'].includes(order.status)) {
    throw new HttpError(409, '当前订单状态不能取消');
  }
  db.prepare("UPDATE orders SET status = 'cancelled', updated_at = ? WHERE id = ?").run(now, id);
  if (item.status === 'reserved') {
    db.prepare("UPDATE items SET status = 'on_sale', updated_at = ? WHERE id = ?").run(now, item.id);
  }
}'''
)
P("创建订单时还检查了四个条件：物品存在、物品处于 on_sale、买家不是卖家、该物品没有 pending 或 accepted 的活跃订单。这样可以避免同一件物品被重复预订，也防止卖家给自己下单。")

H3("3.3.4 私信与未读")
P("私信以“物品 + 对方用户”为会话维度。发送接口 POST /api/messages 校验物品存在、接收者存在、接收者不是自己、内容长度 1—500；会话列表接口先按时间倒序取出当前用户参与的所有消息，再在内存中按 item_id 与对方用户 id 分组，保留每个会话的最新一条消息并统计未读数；查询指定会话时，服务端会把对方发给当前用户且未读的消息标记 read_at，随后按时间正序返回。")
P("这种实现简单可靠，适合课程项目的规模；缺点是未读统计依赖全量消息分组，数据量大时应改为 SQL 聚合或单独的会话表。前端 ChatPanel 在收到新消息后自动滚动到底部，并通知父组件刷新会话列表。")

H2("3.4 参数校验与错误处理")
P("服务端使用 HttpError 表达可预期的业务错误，由 wrap 捕获后交给统一错误中间件；JSON 解析失败、未知异常也会被转换为统一的 {\"message\": \"...\"} 响应。请求体采用显式白名单校验，不接受前端传来的 status、seller_id 等越权字段。")
add_code(
    '''app.use((err, req, res, next) => {
  if (res.headersSent) return next(err);
  if (err instanceof HttpError) {
    return res.status(err.status).json({ message: err.message });
  }
  if (err?.type === 'entity.parse.failed') {
    return res.status(400).json({ message: '请求体不是合法的 JSON' });
  }
  console.error('[server error]', err);
  return res.status(500).json({ message: '服务器内部错误，请稍后再试' });
});'''
)
P("例如，非发布者编辑物品会收到 HTTP 403 与“只能编辑自己发布的闲置”；物品已有活跃订单时再次预订会收到 HTTP 409 与“这件闲置已有同学正在沟通，换一件看看？”；已有订单记录的物品禁止删除，避免订单历史丢失。")

H2("3.5 接口测试与结果")
P("为验证接口的正确性与权限边界，项目编写了 server/scripts/smoke-test.mjs，通过 Node 原生 fetch 按业务流程顺序执行 30 项断言。测试覆盖公共接口、认证权限、闲置 CRUD、收藏、订单流转、私信和管理端七组场景，结果见表 3-2。")
add_table(
    "表 3-2  接口冒烟测试分组",
    ["测试组", "检查点示例", "检查项数", "结果"],
    [
        ("公共接口", "健康检查、统计、分页、搜索、价格排序、分类筛选", "6", "全部通过"),
        ("认证与权限", "当前用户、未登录 401、错误密码 401", "3", "全部通过"),
        ("发布 / 编辑 / 删除", "发布、非本人编辑 403、本人编辑、详情读取", "4", "全部通过"),
        ("收藏", "收藏、收藏列表、取消收藏", "3", "全部通过"),
        ("订单流转", "发起预订、禁止自购、接受、物品已预订、完成、物品已售出、订单列表", "7", "全部通过"),
        ("私信沟通", "发送、会话列表、读取会话", "3", "全部通过"),
        ("管理端与清理", "看板、普通用户 403、用户列表、有订单禁止删除", "4", "全部通过"),
    ],
    [3.2, 8.9, 2.0, 1.7],
    font_size=9.5,
    center_cols={2, 3},
    bold_first_col=True,
)
P("测试运行命令为 node scripts/smoke-test.mjs。测试会创建测试物品和订单，因此运行结束后执行 npm run seed 可把数据库恢复为干净的演示数据。最终结果为：共 30 项检查，通过 30 项，失败 0 项。")


# ============================== 第 4 章 ==============================
H1("4 前端详细设计")

H2("4.1 项目结构与分层")
P("前端采用“视图—组件—状态—通信”的分层组织，目录与依赖关系如图 4-1 所示。src/views 存放路由级页面，src/components 存放可复用组件，src/stores 存放 Pinia 状态，src/composables 存放组合式逻辑，src/api 封装网络请求，src/utils 与 src/constants.js 提供格式化与枚举映射。")
add_figure("frontend.png", "图 4-1  前端分层结构图", 15.5)
add_table(
    "表 4-1  前端主要目录与职责",
    ["路径", "职责"],
    [
        ("src/main.js", "创建应用、挂载 Pinia 与 Router，启动前恢复登录态"),
        ("src/App.vue", "根组件，包含 Header、RouterView、Footer、ToastHost"),
        ("src/router/index.js", "路由表、懒加载、导航守卫、标题与滚动行为"),
        ("src/stores/auth.js", "Pinia 认证状态与登录、注册、退出、资料更新"),
        ("src/api/http.js", "Fetch 封装、Token 注入、错误处理、401 事件"),
        ("src/views/", "9 个路由页面：首页、集市、详情、发布、个人中心、登录、注册、看板、404"),
        ("src/components/", "18 个组件：布局、展示、交互、业务组件"),
        ("src/components/account/", "个人中心子面板：我的发布、订单、收藏、消息、资料"),
        ("src/composables/toast.js", "全局轻提示队列"),
        ("src/utils/format.js", "价格、日期、相对时间、查询串格式化"),
        ("src/constants.js", "分类、成色、校区、状态与排序映射"),
        ("src/assets/main.css", "Tailwind 入口、主题变量、通用组件类与动画"),
    ],
    [5.2, 10.6],
    font_size=9.5,
    bold_first_col=True,
)

H2("4.2 路由与页面")
P("路由使用 History 模式，除首页外全部按需加载，以减小首屏体积。每条路由通过 meta.title 设置页面标题，通过 meta.requiresAuth 与 meta.requiresAdmin 声明访问条件；未登录访问受保护页面时会跳转到登录页，并通过 redirect 参数在登录后回到原页面。")
add_table(
    "表 4-2  路由表",
    ["路径", "页面组件", "访问条件", "主要功能"],
    [
        ("/", "HomeView", "公开", "Hero 搜索、统计、分类、最新闲置、流程说明"),
        ("/market", "MarketView", "公开", "搜索、筛选、排序、分页、URL 同步"),
        ("/items/:id", "ItemDetailView", "公开", "详情、收藏、预订、私信、同类推荐"),
        ("/publish", "PublishView", "需登录", "发布或编辑闲置，实时预览"),
        ("/account", "AccountView", "需登录", "我的发布、订单、收藏、消息、资料"),
        ("/login", "LoginView", "仅未登录", "登录与演示账号填充"),
        ("/register", "RegisterView", "仅未登录", "注册与表单校验"),
        ("/admin", "AdminView", "需管理员", "数据看板、商品上下架、用户列表"),
        ("/:pathMatch(.*)*", "NotFoundView", "公开", "404 页面"),
    ],
    [3.0, 3.6, 2.6, 6.6],
    font_size=9.5,
    center_cols={0, 2},
    bold_first_col=True,
)
add_code(
    '''router.beforeEach((to) => {
  const auth = useAuthStore();
  if (to.meta.requiresAuth && !auth.isLoggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } };
  }
  if (to.meta.requiresAdmin && !auth.isAdmin) {
    return { name: 'home' };
  }
  if (to.meta.guestOnly && auth.isLoggedIn) {
    return { name: 'home' };
  }
  return true;
});'''
)
P("此外，afterEach 会设置 document.title，scrollBehavior 在普通导航时回到顶部、在浏览器前进后退时恢复滚动位置，404 路径由通配路由渲染 NotFoundView。")

H2("4.3 组件设计")
P("组件设计遵循“高内聚、低耦合、可复用”的原则：组件只通过 props 接收数据、通过 events 向上通知，不直接修改不属于自己的状态；页面级的数据加载放在视图或子面板中；通用展示组件不依赖 Pinia，只有涉及登录态的业务组件才读取 auth store。")
add_table(
    "表 4-3  核心组件",
    ["组件", "作用", "关键接口"],
    [
        ("AppHeader", "顶部导航、用户菜单、移动端菜单", "读取 auth store；RouterLink 导航"),
        ("AppFooter", "站点信息与快捷链接", "无 props"),
        ("ItemCover", "分类插画/外链图片封面，加载失败回退", "props: item"),
        ("ItemCard", "闲置卡片，显示价格、成色、卖家", "props: item, showStatus"),
        ("MarketFilters", "分类、成色、校区筛选", "props: filters, categories；emits: change, reset"),
        ("UiModal", "通用弹窗，支持遮罩点击与 Esc 关闭", "props: open, title, subtitle, maxWidth；emits: close"),
        ("ConfirmDialog", "二次确认弹窗", "props: open, title, message, danger 等；emits: confirm, cancel"),
        ("ChatPanel", "会话消息列表、发送消息、已读处理", "props: itemId, peer；emits: sent"),
        ("AuthShell", "登录/注册左侧品牌与右侧表单布局", "默认插槽"),
        ("ToastHost", "全局 Toast 渲染", "无 props，读取 toast 队列"),
        ("EmptyState / SkeletonCard", "空状态与加载骨架", "各自 props"),
        ("components/account/*", "我的发布、订单、收藏、消息、资料面板", "props: role 等"),
    ],
    [3.6, 5.6, 6.6],
    font_size=9.5,
    bold_first_col=True,
)

H2("4.4 状态管理与 MVVM")
P("在 Vue 3 的组合式 API 下，MVVM 的映射关系为：Model 是服务端数据与前端状态，包括接口返回的实体、Pinia 中的 token/user，以及组件内 ref/reactive 保存的列表与表单；ViewModel 是组件中的响应式状态、computed 派生数据和事件处理函数，负责把 Model 转换为 View 可用的数据，并把用户输入转换为 API 调用；View 是 template 模板，只负责渲染与绑定事件。表 4-4 给出了具体映射。")
add_table(
    "表 4-4  MVVM 映射",
    ["层次", "实现", "示例"],
    [
        ("Model", "REST API + SQLite 数据 + Pinia/local state", "Item 实体、AuthStore 的 token/user、订单列表"),
        ("ViewModel", "组合式 API 中的 ref/reactive、computed、methods", "MarketView 的 filters 与 pageTokens；PublishView 的 previewItem"),
        ("View", "Vue template", "ItemCard 模板、表单、对话框、列表"),
    ],
    [2.4, 6.6, 6.8],
    font_size=9.5,
    bold_first_col=True,
)
P("以发布页为例，用户在表单中输入的 title、price、category 等字段保存在 reactive 对象中，computed 实时计算 previewItem 传给 ItemCard 预览；点击提交后先执行 validate，再调用 api.post 或 api.put，成功后跳转到详情页。以集市页为例，筛选条件与 URL 查询参数双向同步，route.query 变化触发一次新的分页查询，使页面可分享、可刷新、可后退。")
P("Pinia 的 auth store 负责跨页面共享的登录态：state 包含 token、user、ready；getters 提供 isLoggedIn、isAdmin；actions 提供 restore、login、register、logout、updateProfile；token 同步写入 localStorage，应用启动前调用 restore 恢复用户信息。")
add_code(
    '''export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem(TOKEN_KEY) || '',
    user: null,
    ready: false,
  }),
  getters: {
    isLoggedIn: (s) => Boolean(s.token && s.user),
    isAdmin: (s) => s.user?.role === 'admin',
  },
  actions: {
    setSession({ token, user }) {
      this.token = token; this.user = user;
      localStorage.setItem(TOKEN_KEY, token);
    },
    async restore() { /* 读取 /auth/me，失败则清除登录态 */ },
    async login(payload) {
      const data = await api.post('/auth/login', payload);
      this.setSession(data); return data.user;
    },
    logout() { this.token = ''; this.user = null; localStorage.removeItem(TOKEN_KEY); },
  },
});'''
)
P("这种设计使登录状态只需维护一份，Header、详情页、发布页、个人中心和路由守卫都从同一数据源派生，减少了重复状态与不一致的可能。")

H2("4.5 样式与响应式设计")
P("样式使用 Tailwind CSS 4。在 src/assets/main.css 中通过 @theme 定义 ink、jade、cream、amber 等颜色变量和 font-display 字体族，通过 @layer components 定义 btn-primary、btn-secondary、input-base、card-base 等可复用类；页面中再配合原子类完成布局与间距。这样既保持了整站视觉一致，又避免了为每个页面重复写样式。")
P("视觉上以米白为背景、墨绿为主色、琥珀为强调色，标题使用具有书卷气的衬线字体，Logo 采用一条圆润的青鲤，呼应“青鲤集”的名字。卡片多为圆角、细边框与轻阴影，按钮使用胶囊圆角，整体更接近校园生活类产品而非传统管理后台。")
P("响应式方面，布局在 sm、md、lg 等断点切换：首页 Hero 与集市侧栏在窄屏下改为单列，Header 改为抽屉菜单，筛选器在移动端折叠为按钮，个人中心标签横向滚动，消息页在窄屏下从“列表 + 聊天”切换为单栏并带返回按钮；表格在管理端用横向滚动容器包裹。移动端 390×844 视口下实测无横向溢出。")
P("交互细节上，搜索与表单控件提供占位提示与 focus ring，弹窗带 role=\"dialog\" 与 aria-modal，Esc 可关闭；加载过程使用骨架屏，空数据与错误分别使用 EmptyState 与重试按钮，操作结果通过 Toast 告知；未登录点击收藏会跳到登录页并带回跳地址。")

H2("4.6 关键交互实现")
P("网络请求统一封装在 src/api/http.js。request 函数根据方法、body 和 token 构造 fetch 参数；如果响应非 2xx，尝试解析服务端 message 并抛出 Error；如果是 401，则派发 qingliji:unauthorized 事件，由 App.vue 监听后清除登录态并提示。")
add_code(
    '''export async function request(path, { method = 'GET', body, token } = {}) {
  const headers = {};
  const authToken = token === undefined ? localStorage.getItem(TOKEN_KEY) : token;
  if (authToken) headers.Authorization = `Bearer ${authToken}`;
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  const response = await fetch(`${BASE}${path}`, {
    method, headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const text = await response.text();
  const data = text ? JSON.parse(text) : null;
  if (!response.ok) {
    if (response.status === 401) {
      window.dispatchEvent(new CustomEvent('qingliji:unauthorized'));
    }
    const error = new Error(data?.message || `请求失败（${response.status}）`);
    error.status = response.status;
    throw error;
  }
  return data;
}'''
)
P("集市页的筛选、搜索、排序和分页统一写入 URL 查询参数，changeFilters 使用 router.replace 更新路由，route.query 的监听器负责读取参数并重新请求。这样刷新页面不会丢失条件，也方便把某个分类的链接直接分享给同学。为避免路由变化时重复请求，列表加载只在 route.query 变化时触发，筛选控件本身只负责发起路由更新。")
P("详情页把收藏、预订和私信分成三个独立交互：收藏为一次性 POST 并更新当前商品的 isFavorite 与 favCount；预订打开 UiModal，提交后等待卖家确认；私信打开 ChatPanel，消息发送成功后追加到本地列表。图片加载失败时 ItemCover 自动回退到分类插画，避免出现破图。")

# ============================== 第 5 章 ==============================
H1("5 项目实现")

H2("5.1 开发与运行环境")
P("项目在 Windows 11 上开发，使用 Node.js 24.21.0、pnpm 11.28.5 安装依赖与执行脚本，浏览器为 Microsoft Edge 159。前端实际安装的版本为 Vue 3.5.48、Vite 8.4.6、Tailwind CSS 4.3.5、Pinia 4.1.1、Vue Router 5.7.7；后端为 Express 5.3.0、jsonwebtoken 9.0.3、bcryptjs 3.0.3、dotenv 18.0.10；数据库使用 Node 内置 node:sqlite。界面自动化使用 Playwright-core 1.66.1 驱动本机 Edge[11]。表 5-1 汇总了环境信息。")
add_table(
    "表 5-1  开发与运行环境",
    ["项目", "版本或配置", "说明"],
    [
        ("操作系统", "Windows 11", "开发与测试环境"),
        ("Node.js", "24.21.0", "服务端运行时，内置 node:sqlite"),
        ("包管理", "pnpm 11.28.5", "根脚本同时兼容 npm"),
        ("前端框架", "Vue 3.5.48", "组合式 API"),
        ("构建与样式", "Vite 8.4.6 / Tailwind CSS 4.3.5", "开发构建与原子类样式"),
        ("状态与路由", "Pinia 4.1.1 / Vue Router 5.7.7", "登录态与路由守卫"),
        ("服务端", "Express 5.3.0", "REST API 与静态资源托管"),
        ("数据库", "SQLite（node:sqlite）", "单文件数据库"),
        ("浏览器与测试", "Edge 159 / Playwright-core 1.66.1", "端到端界面验证"),
    ],
    [3.2, 6.2, 6.4],
    font_size=9.5,
    bold_first_col=True,
)
P("根目录 package.json 提供 install:all、dev:server、dev:web、seed、build、start 等脚本，server 提供 dev、start、seed。开发时打开两个终端分别启动前后端；生产构建后只需启动 server。")
add_code(
    '''# 安装依赖（根目录）
npm run install:all
# 重置演示数据（根目录）
npm run seed
# 开发：两个终端分别执行
npm run dev:server
npm run dev:web
# 生产：构建前端并启动一体化服务
npm run build
npm start'''
)

H2("5.2 页面实现效果")
P("以下截图来自浏览器实际运行效果，演示数据为初始种子数据。")
add_figure("home-top.png", "图 5-1  青鲤集首页", 15.2)
P("首页由顶部导航、Hero 搜索、统计卡片、分类入口、最新闲置与流程说明组成。Hero 的搜索框直接把关键词带入集市查询；分类卡片把常见类目暴露在首屏；最新闲置列表调用 /api/items?sort=latest 展示 8 件物品。")
add_figure("market.png", "图 5-2  闲置集市页", 15.2)
P("集市页左侧为分类、成色、校区筛选，右侧为卡片网格与分页；搜索框、筛选条件、排序和页码全部同步到 URL。无结果和加载失败时分别显示空状态与重试按钮。")
add_figure("item-detail-logged.png", "图 5-3  闲置详情页（登录状态）", 15.2)
P("详情页展示封面、状态、原价与节省金额、卖家信息、交易安全提示和同类推荐；登录后显示卖家联系方式与收藏状态，并提供预订与私信入口。")
add_figure("publish.png", "图 5-4  发布闲置页", 15.2)
P("发布页分为基本信息、物品描述、图片地址三部分，右侧使用 ItemCard 实时预览；提交前执行标题、价格、分类、成色、校区和描述校验。")
add_figure("account-messages.png", "图 5-5  个人中心私信消息", 15.2)
P("个人中心以标签页组织我的发布、我买到的、我卖出的、我的收藏、私信消息与个人资料；消息页按会话列出对方与物品，右侧展示聊天记录和输入框。")
add_figure("admin-dashboard.png", "图 5-6  运营看板", 15.2)
P("运营看板汇总在售、已售、用户、完成订单等指标，展示分类在售分布、订单状态分布、最近发布与最近用户；管理员可在表格中下架或重新上架商品。")
add_figure("home-mobile.png", "图 5-7  移动端首页（390×844）", 7.2)
P("移动端采用 390px 宽度验证：导航折叠为菜单，Hero 与卡片改为单列，筛选器折叠到按钮中，页面无横向滚动条。")

H2("5.3 功能测试")
P("界面测试使用 Playwright-core 编写脚本（位于 tests/ui-smoke.mjs，测试依赖单独放在 tests/package.json 中，不进入生产依赖），驱动本机 Edge 对公共页面、登录、收藏、私信、预订、发布、个人中心、管理端和移动端执行 16 项检查，并监听 console error 与 pageerror。测试前用 npm run seed 重置数据，测试后再次重置。结果见表 5-3：16 项全部通过，控制台错误 0 条，移动端横向溢出 0px。")
ui_rows = [
    ("1", "首页主标题与商品卡片显示", "通过"),
    ("2", "集市列表渲染（14 件在售）", "通过"),
    ("3", "搜索“吉他”命中结果", "通过"),
    ("4", "详情页标题与物品信息正确", "通过"),
    ("5", "未登录点击收藏跳转登录页", "通过"),
    ("6", "登录后 Header 显示用户昵称", "通过"),
    ("7", "收藏状态与收藏数切换", "通过"),
    ("8", "私信发送并显示新消息", "通过"),
    ("9", "提交预订请求并提示成功", "通过"),
    ("10", "发布闲置后进入详情页", "通过"),
    ("11", "个人中心“我的发布”渲染", "通过"),
    ("12", "“我买到的”订单列表渲染", "通过"),
    ("13", "私信会话列表与聊天面板渲染", "通过"),
    ("14", "管理员可进入运营看板", "通过"),
    ("15", "移动端首页无横向溢出（0px）", "通过"),
    ("16", "全流程控制台错误数为 0", "通过"),
]
add_table(
    "表 5-3  界面与交互测试",
    ["编号", "检查项", "结果"],
    ui_rows,
    [1.4, 11.4, 3.0],
    font_size=9.5,
    center_cols={0, 2},
)
P("结合第 3.5 节的 30 项接口断言，项目共完成 46 项自动化检查；此外人工检查了首页、集市、详情、登录、注册、404、个人中心各标签页和管理端的视觉与交互。")

H2("5.4 部署与使用说明")
P("开发环境变量：server/.env 中可配置 PORT（默认 3001）和 JWT_SECRET；项目提供 .env.example。生产构建后 web/dist 会被 Express 自动托管，访问 http://localhost:3001 即可同时获得页面与 API；前端开发服务器 http://localhost:5173 通过 proxy 访问 /api。")
P("演示账号见表 5-2。普通同学账号密码均为 12345678，其中 wangcan 用于展示买家/卖家功能，其他账号用于多用户演示；管理员 admin 的密码为 admin123。所有演示数据仅为课程展示，不包含真实个人信息。")
add_table(
    "表 5-2  演示账号",
    ["用户名", "密码", "角色与用途"],
    [
        ("wangcan", "12345678", "普通用户，展示我的发布、订单、收藏与私信"),
        ("linxi", "12345678", "普通用户，种子数据中的卖家与买家"),
        ("zhouyu", "12345678", "普通用户，种子数据中的卖家"),
        ("susu", "12345678", "普通用户，种子数据中的卖家"),
        ("admin", "admin123", "管理员，可进入运营看板并上下架商品"),
    ],
    [3.2, 3.4, 9.2],
    font_size=9.5,
    center_cols={0, 1},
    bold_first_col=True,
)
P("数据库文件位于 server/data/qingliji.db，首次启动时自动创建；执行 npm run seed 会删除并重建演示数据。若只需体验，建议先 seed 再启动。Git 仓库中不提交 node_modules、dist 和数据库文件，克隆后按上述命令即可运行。")
P("项目使用 Git 管理，提交内容包含前端、后端、种子数据脚本、测试脚本、README、报告、截图与设计配图；报告 Word 文件位于 docs 目录，代码压缩包用于提交老师指定网盘。")

H2("5.5 项目特色与不足")
P("项目的主要特色有四点：一是完整闭环，覆盖注册登录、发布、检索、收藏、预订、订单流转、私信和管理；二是前后端分离且边界清晰，REST API、JWT 认证和状态机都在服务端落实；三是组件化与 MVVM 结合，视图、状态、网络请求各司其职；四是视觉与测试并重，使用 Tailwind 自定义主题和品牌插画，并用 30 项接口断言与 16 项界面检查验证主流程。")
P("不足之处包括：图片仅支持外链地址，未实现文件上传与图片压缩；私信按需拉取消息，没有 WebSocket 实时推送；token 存放在 localStorage，没有刷新令牌与主动吊销；没有在线支付、物流、实名认证和举报审核；SQLite 适合单机演示，不适合高并发；管理端目前只支持上下架，缺少审核日志与用户封禁；缺少密码找回与邮箱/短信验证。")
P("后续可以从四个方向改进：接入对象存储实现图片上传与 CDN；引入 WebSocket 或 SSE 实现实时私信和未读推送；将认证升级为 HttpOnly Cookie + 刷新令牌，并增加限流、日志与审计；在数据层使用 PostgreSQL/MySQL 并补充 Docker、CI 与自动化测试。对于课程项目而言，当前版本已经完成了从需求到部署的完整实践。")


# ============================== 第 6 章 ==============================
H1("6 个人工作说明与总结")

H2("6.1 工作分工与个人贡献")
P("本项目为单人独立完成（1 人小组），未与其他同学合作，代码、测试与文档均在同一台机器上完成。具体分工见表 6-1。")
add_table(
    "表 6-1  个人工作分配",
    ["阶段", "工作内容", "产出"],
    [
        ("需求分析与设计", "调研校园二手交易渠道，梳理角色、场景、功能与非功能需求；确定技术路线、架构、数据库与接口约定", "需求清单、功能结构图、架构图、表结构、页面原型"),
        ("后端开发", "实现认证、闲置、收藏、订单、私信、统计、管理 7 个路由模块；编写数据库初始化、种子数据、参数校验与错误处理", "server/src 下 14 个文件，约 1248 行"),
        ("前端开发", "实现 9 个视图、18 个组件、路由守卫、Pinia 状态、Fetch 封装与响应式样式", "web/src 下 36 个文件，约 4053 行"),
        ("测试与联调", "编写并执行 30 项接口冒烟断言、16 项 Playwright 界面检查；修复权限边界、状态联动与移动端布局问题", "smoke-test.mjs、测试截图、测试记录"),
        ("部署与文档", "配置 Vite 代理与 Express 静态托管；编写 README、报告、配图与提交压缩包", "可运行项目、Word 报告、代码压缩包"),
    ],
    [2.8, 9.0, 4.0],
    font_size=9.5,
    bold_first_col=True,
)
P("开发过程中使用了 AI 编程助手作为辅助工具，用于代码初稿生成、错误定位和文字润色。项目选题、功能范围、技术选型、接口与数据结构的确定，以及功能验收、测试执行、报告审定与最终提交由本人完成。我认为在报告中如实说明工具使用情况是必要的，这样成绩对应的个人工作更加清晰。")
P("自评分数为 90 分。自评依据是：需求、架构、API、前端与实现五个方面均有对应设计与代码，项目可在本机一键运行，自动化检查全部通过；扣分主要在于图片上传、实时通信、安全加固和并发能力还没有达到生产级。")

H2("6.2 总结与体会")
P("通过本次大作业，我把课程中的前端框架、CSS 框架、RESTful API、JSON 与 AJAX 等知识串联成了一个可运行的项目。开发前先把需求、角色、数据结构和接口约定写清楚，再分阶段实现，能明显减少返工；前后端分离时，字段命名、错误结构和状态语义需要在接口层提前约定，否则联调会反复修改。")
P("项目也让我更具体地理解了 MVVM 与组件化：数据只有一份来源，派生数据通过 computed 得到，组件通过 props/events 通信，页面只做组合与事件处理；权限和状态必须由服务端兜底，前端隐藏按钮不能替代后端校验。测试方面，接口冒烟测试负责验证业务规则，浏览器自动化测试负责验证页面与交互，两者结合比只看“能打开”更可靠。")
P("后续若有更多时间，我希望补齐图片上传、实时消息、刷新令牌与审核日志，让这个校园闲置平台从课程作品继续走向更完整的产品。")


# ============================== 参考文献 ==============================
H1("参考文献", page_break=True)
refs = [
    "[1] Vue.js. Vue.js 官方文档：简介[EB/OL]. https://cn.vuejs.org/guide/introduction.html，2026-12-29.",
    "[2] Vite. Vite 官方文档：开始[EB/OL]. https://cn.vite.dev/guide/，2026-12-29.",
    "[3] Tailwind Labs. Tailwind CSS Documentation[EB/OL]. https://tailwindcss.com/docs，2026-12-29.",
    "[4] Pinia. Pinia 官方文档[EB/OL]. https://pinia.vuejs.org/，2026-12-29.",
    "[5] Vue Router. Vue Router 官方文档[EB/OL]. https://router.vuejs.org/，2026-12-29.",
    "[6] Express. Express 5.x API Reference[EB/OL]. https://expressjs.com/，2026-12-29.",
    "[7] Node.js. Node.js SQLite Documentation[EB/OL]. https://nodejs.org/api/sqlite.html，2026-12-29.",
    "[8] MDN Web Docs. Fetch API[EB/OL]. https://developer.mozilla.org/zh-CN/docs/Web/API/Fetch_API，2026-12-29.",
    "[9] IETF. RFC 7519: JSON Web Token (JWT)[EB/OL]. https://www.rfc-editor.org/rfc/rfc7519，2026-12-29.",
    "[10] npm. bcryptjs[EB/OL]. https://www.npmjs.com/package/bcryptjs，2026-12-29.",
    "[11] Playwright. Playwright Documentation[EB/OL]. https://playwright.dev/，2026-12-29.",
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.85)
    p.paragraph_format.first_line_indent = Cm(-0.85)
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(ref)
    set_run_font(run, size=10.5)


# ----------------------------------------------------------------------------
# 收尾：保存
# ----------------------------------------------------------------------------
doc.core_properties.title = "青鲤集——校园闲置物品交易平台的设计与实现"
doc.core_properties.author = "王灿"
doc.core_properties.subject = "《Web技术及应用开发》期末大作业报告"
doc.core_properties.keywords = "Vue 3; Node.js; Express; SQLite; RESTful API; MVVM"
doc.core_properties.comments = "云南大学软件学院 Web 技术及应用开发期末大作业"
doc.save(OUTPUT)
with open(os.path.join(BASE, "docs", "report_structure.json"), "w", encoding="utf-8") as fh:
    json.dump(HEADINGS, fh, ensure_ascii=False, indent=2)
print("报告已生成：", OUTPUT)
print("段落数：", len(doc.paragraphs), " 表格数：", len(doc.tables))
