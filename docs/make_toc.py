# -*- coding: utf-8 -*-
"""从导出的 PDF 回读各级标题所在页码，生成静态目录数据 toc_pages.json。"""

import json
import os
import re
import sys

from pypdf import PdfReader

BASE = r"D:\deepseek-harness\workspace\qingliji-campus-market"
STRUCTURE = os.path.join(BASE, "docs", "report_structure.json")
OUTPUT = os.path.join(BASE, "docs", "toc_pages.json")
PDF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "docs", "report-pass1.pdf")


def normalize(text):
    text = text.replace("\u3000", " ").replace("\u00a0", " ")
    text = re.sub(r"[\s\u200b\u200c\u200d\ufeff]+", "", text)
    return text


with open(STRUCTURE, "r", encoding="utf-8") as fh:
    headings = json.load(fh)

reader = PdfReader(PDF)
page_count = len(reader.pages)
texts = [normalize(page.extract_text() or "") for page in reader.pages]

# 正文每页都有带项目名的页眉；封面、成绩表和目录页没有，据此避开目录中的同名标题
header_key = normalize("青鲤集校园闲置交易平台")
body_heading_key = normalize("1 需求规格说明")
body_start = None
for index, text in enumerate(texts):
    if header_key in text and body_heading_key in text:
        body_start = index
        break
if body_start is None:
    raise SystemExit("未能在 PDF 中定位正文起始页")

entries = []
search_from = body_start
missing = []
for heading in headings:
    key = normalize(heading["text"])
    found = None
    for index in range(search_from, page_count):
        if key in texts[index]:
            found = index
            break
    if found is None:
        # 个别标题可能被断行或提取噪声影响，退回从正文起点顺序查找
        for index in range(body_start, page_count):
            if key in texts[index]:
                found = index
                break
    if found is None:
        missing.append(heading["text"])
        continue
    entries.append(
        {
            "level": heading["level"],
            "text": heading["text"],
            "page": found - body_start + 1,
        }
    )
    search_from = found

if missing:
    print("未找到的标题：", missing)
    raise SystemExit(1)

with open(OUTPUT, "w", encoding="utf-8") as fh:
    json.dump(entries, fh, ensure_ascii=False, indent=2)

print(f"PDF 共 {page_count} 页，正文起始于第 {body_start + 1} 页（PDF 页码），标题 {len(entries)} 个。")
for entry in entries:
    print(f"  {'  ' * (entry['level'] - 1)}{entry['text']} .... {entry['page']}")
print("已写入：", OUTPUT)
