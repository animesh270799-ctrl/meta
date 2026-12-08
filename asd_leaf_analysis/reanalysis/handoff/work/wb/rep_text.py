"""Read step cards, tables and section text from the final re-analysis report (docx)."""
import re
import docx
from docx.table import Table
from docx.text.paragraph import Paragraph


class ReportText:
    def __init__(s, path):
        s.d = docx.Document(path)
        s.items = []                                   # ('p', style, text) or ('t', Table)
        for el in s.d.element.body.iterchildren():
            if el.tag.endswith('}p'):
                p = Paragraph(el, s.d)
                s.items.append(('p', p.style.name if p.style is not None else '', p.text))
            elif el.tag.endswith('}tbl'):
                s.items.append(('t', Table(el, s.d)))

    @staticmethod
    def cell_text(c):
        return '\n'.join(p.text for p in c.paragraphs).strip()

    def rows(s, t):
        out = []
        for r in t.rows:
            cells = []
            for c in r.cells:
                cells.append(s.cell_text(c))
            out.append(cells)
        return out

    def table_after(s, caption_sub):
        """Rows of the first table after the caption paragraph that contains caption_sub."""
        for i, it in enumerate(s.items):
            if it[0] == 'p' and re.match(r'^Table \d+[a-z]?\.', it[2]) and caption_sub in it[2]:
                for jt in s.items[i + 1:i + 4]:
                    if jt[0] == 't': return s.rows(jt[1])
        raise KeyError(caption_sub)

    def cards(s):
        """{step code: (title, [(label, text)])} from the step-card tables."""
        out = {}
        for it in s.items:
            if it[0] != 't': continue
            R = s.rows(it[1])
            if len(R) > 3 and R[0][0] == 'Item' and R[0][1].startswith('Step '):
                title = R[0][1]
                code = title.split(' – ')[0].replace('Step ', '').strip()
                if re.match(r'^\d', code):            # steps renumbered 1 … 7 (8 Dec 2026); the builder still keys on L codes
                    code = 'L' + code
                out[code] = (title, [(r[0], r[1]) for r in R[1:]])
        return out

    def section(s, heading_prefix, stop_styles=('Heading 1', 'Heading 2')):
        """Non-empty paragraph texts after the heading that starts with heading_prefix, up to the next heading."""
        on = False; out = []
        for it in s.items:
            if it[0] == 'p' and it[1].startswith('Heading') and it[2].startswith(heading_prefix):
                on = True; continue
            if on:
                if it[0] == 'p' and it[1] in stop_styles: break
                if it[0] == 'p' and it[2].strip() and not re.match(r'^Table \d+', it[2]): out.append(it[2].strip())
        return out
