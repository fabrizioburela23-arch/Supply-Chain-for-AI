"""core/report_pdf.py — el INFORME en PDF hecho en el SERVIDOR (2026-11-29, pedido de Fabrizio: «mándame ese informe
por correo»). engine/report.js imprime en el navegador; para adjuntarlo a un correo hace falta el archivo, así que se
arma aquí con reportlab a partir del MISMO sobre kblocks/1 que vio la persona: textos, cifras clave, tablas, gráficos
de línea y barras (los demás bloques van como su texto alternativo con las cifras verificadas) y las fuentes.
Sin IA y sin cifras nuevas.

    build_pdf(env, question, lang='es', answer='') → bytes (PDF)
"""
import io
import re
from datetime import datetime, timezone

from core.genui.util import fmt_unit

INK, MUTE, ACCENT, LINE = '#111216', '#6b6f7d', '#2F6BEA', '#d9dae3'


def _safe(s):
    """reportlab con Helvetica = WinAnsi: lo que no cabe (emojis, flechas) se cambia o se quita."""
    s = str(s or '')
    for a, b in (('→', '->'), ('←', '<-'), ('≥', '>='), ('≤', '<='), ('≈', '~'), ('−', '-'), ('✅', ''), ('⚠', '!')):
        s = s.replace(a, b)
    return ''.join(ch for ch in s if ch in '\n\t' or _cp1252(ch))


def _cp1252(ch):
    try:
        ch.encode('cp1252')
        return True
    except UnicodeEncodeError:
        return False


def _esc(s):
    return _safe(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def _md(s):
    """Markdown mínimo → marcado de reportlab: **negrita**, _cursiva_/*cursiva*, [F1] tal cual."""
    t = _esc(s)
    t = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'(^|\s)_([^_]+)_(?=\s|$|[.,;:])', r'\1<i>\2</i>', t)
    t = re.sub(r'(^|\s)\*([^*\s][^*]*)\*(?=\s|$|[.,;:])', r'\1<i>\2</i>', t)
    return t


def _lab(x, lang):
    if isinstance(x, dict):
        return str(x.get(lang) or x.get('es') or x.get('en') or '')
    return str(x or '')


def _val(v, unit, lang):
    if isinstance(v, dict):
        if 'label' in v and 'v' not in v:
            return _lab(v.get('label'), lang)
        if v.get('v') is None:
            return '—'
        return fmt_unit(v['v'], v.get('unit') or unit, lang, v.get('currency'))
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return fmt_unit(v, unit, lang, None)
    return '—' if v is None else str(v)


def _line_chart(d, width):
    from reportlab.graphics.charts.lineplots import LinePlot
    from reportlab.graphics.shapes import Drawing, String
    from reportlab.lib import colors
    series = [s for s in (d.get('series') or []) if isinstance(s, dict) and s.get('points')][:3]
    if not series:
        return None
    dr = Drawing(width, 170)
    lp = LinePlot()
    lp.x, lp.y, lp.width, lp.height = 36, 22, width - 50, 130
    data, palette = [], [ACCENT, '#d03b3b', '#0ca30c']
    for s in series:
        pts = [p for p in s['points'] if isinstance(p, (list, tuple)) and len(p) >= 2 and isinstance(p[1], (int, float))]
        data.append([(i, float(p[1])) for i, p in enumerate(pts)])
    lp.data = data
    for i in range(len(data)):
        lp.lines[i].strokeColor = colors.HexColor(palette[i % 3])
        lp.lines[i].strokeWidth = 1.4
    lp.xValueAxis.visibleLabels = False
    lp.yValueAxis.labels.fontSize = 7
    dr.add(lp)
    first = series[0]['points']
    dr.add(String(36, 8, _safe(str(first[0][0])[:10]), fontSize=7, fillColor=colors.HexColor(MUTE)))
    dr.add(String(width - 14, 8, _safe(str(first[-1][0])[:10]), fontSize=7, textAnchor='end', fillColor=colors.HexColor(MUTE)))
    return dr


def _bar_chart(d, width, lang):
    from reportlab.graphics.charts.barcharts import HorizontalBarChart
    from reportlab.graphics.shapes import Drawing
    from reportlab.lib import colors
    items = [it for it in (d.get('items') or []) if isinstance(it, dict) and isinstance(it.get('v'), (int, float))][:12]
    if not items:
        return None
    h = 18 * len(items) + 30
    dr = Drawing(width, h)
    bc = HorizontalBarChart()
    bc.x, bc.y, bc.width, bc.height = 150, 12, width - 170, h - 24
    bc.data = [[float(it['v']) for it in reversed(items)]]
    bc.categoryAxis.categoryNames = [_safe(_lab(it.get('label') or (it.get('entity') or {}).get('label'), lang))[:28]
                                     for it in reversed(items)]
    bc.categoryAxis.labels.fontSize = 7
    bc.valueAxis.labels.fontSize = 7
    bc.bars[0].fillColor = colors.HexColor(ACCENT)
    bc.bars[0].strokeColor = None
    dr.add(bc)
    return dr


def build_pdf(env, question, lang='es', answer=''):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    lang = 'en' if lang == 'en' else 'es'
    es = lang == 'es'
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=16 * mm,
                            bottomMargin=16 * mm, title=_safe(question)[:120] or 'Khipus', author='Khipus Finance Intelligence')
    W = A4[0] - 32 * mm
    st = {
        'mast': ParagraphStyle('mast', fontName='Helvetica-Bold', fontSize=8, textColor=colors.HexColor(MUTE), leading=10),
        'title': ParagraphStyle('title', fontName='Times-Roman', fontSize=22, leading=26, textColor=colors.HexColor(INK),
                                spaceBefore=8, spaceAfter=4),
        'date': ParagraphStyle('date', fontName='Helvetica', fontSize=8, textColor=colors.HexColor(MUTE), spaceAfter=10),
        'body': ParagraphStyle('body', fontName='Helvetica', fontSize=10, leading=14.5, textColor=colors.HexColor(INK),
                               alignment=TA_LEFT, spaceAfter=5),
        'h': ParagraphStyle('h', fontName='Helvetica-Bold', fontSize=11, leading=14, spaceBefore=8, spaceAfter=4,
                            textColor=colors.HexColor(INK)),
        'small': ParagraphStyle('small', fontName='Helvetica', fontSize=7.5, leading=10, textColor=colors.HexColor(MUTE)),
        'cell': ParagraphStyle('cell', fontName='Helvetica', fontSize=8.5, leading=11),
        'big': ParagraphStyle('big', fontName='Helvetica-Bold', fontSize=15, leading=18, textColor=colors.HexColor(INK)),
    }
    now = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    story = [Paragraph('KHIPUS FINANCE INTELLIGENCE · ' + ('INFORME' if es else 'REPORT'), st['mast']),
             Table([['']], colWidths=[W], rowHeights=[1.2], style=[('LINEABOVE', (0, 0), (-1, -1), 1.2, colors.HexColor(INK))]),
             Paragraph(_esc(question or ('Informe de Khipus' if es else 'Khipus report'))[:300], st['title']),
             Paragraph(now, st['date'])]
    blocks = (env or {}).get('blocks') if isinstance(env, dict) else None
    if not blocks:
        blocks = [{'type': 'text', 'data': {'md': answer or ''}}]
    for b in blocks:
        if not isinstance(b, dict):
            continue
        t, d = b.get('type'), b.get('data') or {}
        title = _lab(b.get('title'), lang)
        part = []
        if t == 'text':
            for line in str(d.get('md') or '').split('\n'):
                line = line.strip()
                if not line:
                    continue
                if re.match(r'^[-*•]\s+', line):
                    part.append(Paragraph(_md(re.sub(r'^[-*•]\s+', '', line)), st['body'], bulletText='•'))
                else:
                    part.append(Paragraph(_md(line), st['body']))
            story += part
            continue
        if t in ('actions',):
            continue
        if t == 'sources':
            story.append(Paragraph('Fuentes' if es else 'Sources', st['h']))
            for it in (d.get('items') or [])[:12]:
                txt = ' · '.join(x for x in (it.get('id'), it.get('label'), str(it.get('as_of') or '')[:16]) if x)
                if it.get('url'):
                    txt += ' — ' + str(it['url'])[:120]
                story.append(Paragraph(_esc(txt), st['small']))
            continue
        if title:
            part.append(Paragraph(_esc(title), st['h']))
        sub = _lab(b.get('subtitle'), lang)
        if sub:
            part.append(Paragraph(_esc(sub), st['small']))
        if t == 'metric.tiles':
            items = (d.get('items') or [])[:6]
            if items:
                cells = [[Paragraph(_esc(_val(it.get('value'), None, lang)), st['big']) for it in items],
                         [Paragraph(_esc(_lab(it.get('label'), lang)), st['small']) for it in items]]
                tb = Table(cells, colWidths=[W / len(items)] * len(items))
                tb.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor(LINE)),
                                        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor(LINE)),
                                        ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('TOPPADDING', (0, 0), (-1, -1), 6)]))
                part.append(tb)
        elif t == 'table':
            cols = (d.get('columns') or [])[:6]
            rows = [r for r in (d.get('rows') or []) if isinstance(r, dict)][:25]
            if cols and rows:
                data = [[Paragraph('<b>' + _esc(_lab(c.get('label'), lang)) + '</b>', st['cell']) for c in cols]]
                for r in rows:
                    data.append([Paragraph(_esc(_val(r.get(c.get('key')), (c.get('values') or {}).get('unit'), lang)),
                                           st['cell']) for c in cols])
                tb = Table(data, colWidths=[W / len(cols)] * len(cols), repeatRows=1)
                tb.setStyle(TableStyle([('LINEBELOW', (0, 0), (-1, 0), 0.8, colors.HexColor(INK)),
                                        ('LINEBELOW', (0, 1), (-1, -1), 0.3, colors.HexColor(LINE))]))
                part.append(tb)
        elif t == 'chart.line':
            ch = _line_chart(d, W)
            if ch:
                part.append(ch)
        elif t == 'chart.bar':
            ch = _bar_chart(d, W, lang)
            if ch:
                part.append(ch)
        alt = _lab(b.get('alt'), lang)
        if t not in ('metric.tiles', 'table') and alt:
            part.append(Paragraph(_esc(alt), st['small'] if t in ('chart.line', 'chart.bar') else st['body']))
        if t == 'callout':
            for key, lab in (('pros', 'A favor' if es else 'For'), ('cons', 'En contra' if es else 'Against')):
                for x in (d.get(key) or [])[:5]:
                    if isinstance(x, dict) and x.get('text'):
                        part.append(Paragraph(_esc(x['text']), st['body'], bulletText=('+' if key == 'pros' else '-')))
        if part:
            part.append(Spacer(1, 6))
            story.append(KeepTogether(part))
    story += [Spacer(1, 10), Paragraph(_esc(
        'Elaborado con Khipus Finance Intelligence · cada cifra con su fuente y hora. Información, no recomendación de '
        'inversión.' if es else 'Made with Khipus Finance Intelligence · every figure with its source and time. '
        'Information, not investment advice.'), st['small'])]
    doc.build(story)
    return buf.getvalue()
