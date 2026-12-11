#!/usr/bin/env python3
"""Build the analysts' results report as a formatted Word file.

Runs pandoc on the Markdown report, then formats the .docx with python-docx:
narrow margins, grey borders and a shaded header row on every table, and for the
per-candidate table (the one with a "Phone screen (H / skill)" column):
  - fixed column widths; the two score columns in Courier New and never wrapped;
  - the phone-screen cell shaded light red where the reviewer said Yes and the skill No;
  - the Concerns cell split onto two lines (AI-use, then written answers).
Markdown can't hold these, so rerun this after every edit to the .md.

Word ignores table and cell settings that are out of schema order (LibreOffice
doesn't), so every setting is inserted in the order the schema requires.

Usage:
    python3 tests/scripts/build_report_docx.py reports/report-excel-skill-final-check.md
    (writes the .docx next to the .md; needs pandoc and python-docx)
"""
import subprocess
import sys
from pathlib import Path

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

MAIN_HEADER = 'Phone screen (H / skill)'
WIDTHS_CM = [3.4, 3.4, 2.4, 6.4, 1.8]     # human scores, skill scores, phone screen, reason, concerns
SCORE_FONT = 'Courier New'                # on every Mac and Windows machine
RED = 'F8D7DA'
GREY = 'E7E6E6'
BORDER = 'BFBFBF'
TWIPS_PER_CM = 567

# Child order required by the WordprocessingML schema
TBLPR = ['tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize', 'tblStyleColBandSize',
         'tblW', 'jc', 'tblCellSpacing', 'tblInd', 'tblBorders', 'shd', 'tblLayout', 'tblCellMar', 'tblLook',
         'tblCaption', 'tblDescription']
TCPR = ['cnfStyle', 'tcW', 'gridSpan', 'hMerge', 'vMerge', 'tcBorders', 'shd', 'noWrap', 'tcMar',
        'textDirection', 'tcFitText', 'vAlign', 'hideMark']


def put(parent, tag, order, **attrs):
    """Add (or replace) child w:<tag>, then re-sort the children into schema order."""
    old = parent.find(qn('w:' + tag))
    if old is not None:
        parent.remove(old)
    el = OxmlElement('w:' + tag)
    for k, v in attrs.items():
        el.set(qn('w:' + k), v)
    parent.append(el)
    rank = {qn('w:' + t): i for i, t in enumerate(order)}
    kids = list(parent)
    for k in kids:
        parent.remove(k)
    for k in sorted(kids, key=lambda k: rank.get(k.tag, len(order))):
        parent.append(k)
    return el


def shade(cell, fill):
    put(cell._tc.get_or_add_tcPr(), 'shd', TCPR, val='clear', color='auto', fill=fill)


def set_borders(table):
    b = put(table._tbl.tblPr, 'tblBorders', TBLPR)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        x = OxmlElement('w:' + edge)
        for k, v in (('val', 'single'), ('sz', '4'), ('space', '0'), ('color', BORDER)):
            x.set(qn('w:' + k), v)
        b.append(x)


def set_widths(table, widths_cm):
    tblPr = table._tbl.tblPr
    put(tblPr, 'tblW', TBLPR, w=str(int(sum(widths_cm) * TWIPS_PER_CM)), type='dxa')
    put(tblPr, 'tblLayout', TBLPR, type='fixed')
    for col, w in zip(table._tbl.tblGrid.findall(qn('w:gridCol')), widths_cm):
        col.set(qn('w:w'), str(int(w * TWIPS_PER_CM)))
    for row in table.rows:
        for cell, w in zip(row.cells, widths_cm):
            put(cell._tc.get_or_add_tcPr(), 'tcW', TCPR, w=str(int(w * TWIPS_PER_CM)), type='dxa')


def set_font(run, name, size):
    run.font.name = name
    run.font.size = Pt(size)
    fonts = run._r.get_or_add_rPr().get_or_add_rFonts()
    for attr in ('ascii', 'hAnsi', 'cs', 'eastAsia'):
        fonts.set(qn('w:' + attr), name)


def format_docx(path):
    d = docx.Document(path)
    for s in d.sections:
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(1.8)
        s.header_distance = s.footer_distance = Cm(1.0)   # pgMar needs all attributes in Word
        s.gutter = Cm(0)
    shaded = split = 0
    for t in d.tables:
        header = [c.text for c in t.rows[0].cells]
        main = MAIN_HEADER in header
        set_borders(t)
        for c in t.rows[0].cells:
            shade(c, GREY)
            for run in c.paragraphs[0].runs:
                run.bold = True
        for row in t.rows:
            for c in row.cells:
                for para in c.paragraphs:
                    para.paragraph_format.space_before = Pt(1)
                    para.paragraph_format.space_after = Pt(1)
                    for run in para.runs:
                        run.font.size = Pt(9 if main else 10)
        if not main:
            continue
        set_widths(t, WIDTHS_CM)
        k, j = header.index(MAIN_HEADER), header.index('Concerns')
        for row in t.rows[1:]:
            for c in row.cells[:2]:
                put(c._tc.get_or_add_tcPr(), 'noWrap', TCPR)
                for run in c.paragraphs[0].runs:
                    set_font(run, SCORE_FONT, 10)
                    run.text = run.text.replace(' ', ' ')   # no break between scores
            if row.cells[k].text.replace(' ', '') == 'Yes/No':
                shade(row.cells[k], RED)
                shaded += 1
            c = row.cells[j]
            if ' · ' in c.text:
                ai, wa = c.text.split(' · ', 1)
                para = c.paragraphs[0]
                for run in para.runs[1:]:
                    run._r.getparent().remove(run._r)
                run = para.runs[0]
                run.text = ai
                run.add_break()
                run.add_text(wa)
                split += 1
    d.save(path)
    return shaded, split


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith('.md'):
        sys.exit(__doc__)
    md = Path(sys.argv[1])
    out = md.with_suffix('.docx')
    subprocess.run(['pandoc', str(md), '-o', str(out)], check=True)
    shaded, split = format_docx(str(out))
    print(f'{out}: {shaded} cell(s) shaded, {split} concerns cell(s) split')


if __name__ == '__main__':
    main()
