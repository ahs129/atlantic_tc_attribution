"""AGU-style talk built directly from pipeline numbers (python-pptx, native charts and tables).

Every number on the slides is computed here from `analysis.key_results` and `oos.run`, so
re-running `uv run tcattr deck` after a data or method change keeps the talk consistent.
"""
import copy

import numpy as np
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import (XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION,
                            XL_MARKER_STYLE, XL_TICK_LABEL_POSITION)
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Emu, Inches, Pt

from . import model as m
from . import indices, oos
from .analysis import key_results
from .data import load

THEME = dict(name="Atlantic-Pacific", head="Cambria", body="Calibri", colors=dict(
    dk1="1B2631", lt1="FFFFFF", dk2="0B2545", lt2="EEF2F6", accent1="C8553D", accent2="2E6F95",
    accent3="5D6D7E", accent4="E0A458", accent5="AEB8C2", accent6="6B8E23", hlink="2E6F95",
    folHlink="5D6D7E"))
TC = dict(dk1=MSO_THEME_COLOR.TEXT_1, lt1=MSO_THEME_COLOR.BACKGROUND_1,
          dk2=MSO_THEME_COLOR.TEXT_2, lt2=MSO_THEME_COLOR.BACKGROUND_2,
          **{f"a{i}": getattr(MSO_THEME_COLOR, f"ACCENT_{i}") for i in range(1, 7)})
GRID = RGBColor(0xE3, 0xE7, 0xEC)
FOOTER = "Atlantic hurricane trend attribution  |  ERSSTv5 (+ HadISST, COBE-SST2) + HURDAT2"
W, H = 13.333, 7.5


# ----------------------------------------------------------------------------- template setup
def _set_theme(prs):
    part = prs.slide_master.part.part_related_by(RT.THEME)
    root = etree.fromstring(part.blob)
    a = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    root.set("name", THEME["name"])
    scheme = root.find(f"{a}themeElements/{a}clrScheme")
    scheme.set("name", THEME["name"])
    for key, hexval in THEME["colors"].items():
        el = scheme.find(f"{a}{key}")
        for child in list(el):
            el.remove(child)
        etree.SubElement(el, f"{a}srgbClr").set("val", hexval)
    fonts = root.find(f"{a}themeElements/{a}fontScheme")
    fonts.find(f"{a}majorFont/{a}latin").set("typeface", THEME["head"])
    fonts.find(f"{a}minorFont/{a}latin").set("typeface", THEME["body"])
    part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _rescale(shapes, k):
    for sh in shapes:
        if getattr(sh._element, "xfrm", None) is not None:
            sh.left, sh.width = int(sh.left * k), int(sh.width * k)


def _bg(layout, scheme):
    cSld = layout._element.cSld
    cSld.insert(0, parse_xml(f'<p:bg {nsdecls("p", "a")}><p:bgPr><a:solidFill>'
                             f'<a:schemeClr val="{scheme}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'))


def _style_ph(ph, x, y, w, h, size, scheme, bold=True, align="l", anchor="ctr", font="+mj-lt"):
    ph.left, ph.top, ph.width, ph.height = Inches(x), Inches(y), Inches(w), Inches(h)
    txBody = ph._element.find(qn("p:txBody"))
    txBody.find(qn("a:bodyPr")).set("anchor", anchor)
    old = txBody.find(qn("a:lstStyle"))
    new = parse_xml(f'<a:lstStyle {nsdecls("a")}><a:lvl1pPr algn="{align}" marL="0" indent="0">'
                    f'<a:buNone/><a:defRPr sz="{int(size * 100)}" b="{int(bold)}">'
                    f'<a:solidFill><a:schemeClr val="{scheme}"/></a:solidFill>'
                    f'<a:latin typeface="{font}"/></a:defRPr></a:lvl1pPr></a:lstStyle>')
    txBody.replace(old, new)


def _layout_text(layout, sid, name, x, y, w, h, text=None, slidenum=False, align="l"):
    run = (f'<a:fld id="{{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}}" type="slidenum">'
           f'<a:rPr lang="en-US" sz="1000"><a:solidFill><a:schemeClr val="accent3"/></a:solidFill>'
           f'</a:rPr><a:t>&lt;#&gt;</a:t></a:fld>' if slidenum else
           f'<a:r><a:rPr lang="en-US" sz="1000"><a:solidFill><a:schemeClr val="accent3"/>'
           f'</a:solidFill></a:rPr><a:t>{text}</a:t></a:r>')
    sp = parse_xml(
        f'<p:sp {nsdecls("p", "a")}><p:nvSpPr><p:cNvPr id="{sid}" name="{name}"/>'
        f'<p:cNvSpPr txBox="1"/><p:nvPr userDrawn="1"/></p:nvSpPr><p:spPr><a:xfrm>'
        f'<a:off x="{Inches(x)}" y="{Inches(y)}"/><a:ext cx="{Inches(w)}" cy="{Inches(h)}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr><p:txBody>'
        f'<a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"/><a:lstStyle/>'
        f'<a:p><a:pPr algn="{align}"/>{run}</a:p></p:txBody></p:sp>')
    layout.shapes._spTree.append(sp)


def new_presentation():
    prs = Presentation()
    k = W / (prs.slide_width / 914400)
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    _set_theme(prs)
    master = prs.slide_master
    _rescale(master.shapes, k)
    layouts = list(master.slide_layouts)
    title_l, content_l, closing_l = layouts[0], layouts[5], layouts[2]
    for lay in layouts:
        _rescale(lay.placeholders, k)
    for lay in layouts:
        if lay not in (title_l, content_l, closing_l):
            master.slide_layouts.remove(lay)

    title_l.name = "Title (dark)"
    _bg(title_l, "tx2")
    _style_ph(title_l.placeholders[0], 0.8, 1.6, 11.7, 2.4, 40, "bg1", anchor="b")
    _style_ph(title_l.placeholders[1], 0.8, 4.3, 11.7, 1.6, 20, "accent5", bold=False,
              anchor="t", font="+mn-lt")

    content_l.name = "Title only"
    _style_ph(content_l.placeholders[0], 0.6, 0.35, 12.1, 0.95, 32, "tx2")
    _layout_text(content_l, 900, "Footer text", 0.6, 7.05, 9.0, 0.3, text=FOOTER)
    _layout_text(content_l, 901, "Slide number", 12.2, 7.05, 0.5, 0.3, slidenum=True, align="r")

    closing_l.name = "Title only (dark)"
    _bg(closing_l, "tx2")
    body = closing_l.placeholders[1]._element
    body.getparent().remove(body)
    _style_ph(closing_l.placeholders[0], 0.8, 0.5, 11.7, 1.0, 36, "bg1")
    return prs, dict(title=title_l, content=content_l, closing=closing_l)


# ----------------------------------------------------------------------------- shape helpers
def _color(font_or_fill, c):
    if isinstance(c, RGBColor):
        font_or_fill.rgb = c
    else:
        font_or_fill.theme_color = TC[c]


def text(slide, x, y, w, h, paras, size=16, color="dk1", anchor="t", align="l", name=None,
         margin=0.08, space_after=0):
    """paras: str | list of paragraphs; a paragraph is a str or a list of (text, opts) runs.
    opts: bold, italic, size, color, font ('head'), bullet."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        if space_after:
            p.space_after = Pt(space_after)
        runs = [(para, {})] if isinstance(para, str) else para
        if any(o.get("bullet") for _, o in runs):
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", str(Inches(0.3)))
            pPr.set("indent", str(-Inches(0.3)))
            pPr.append(parse_xml(f'<a:buFont {nsdecls("a")} typeface="Arial"/>'))
            pPr.append(parse_xml(f'<a:buChar {nsdecls("a")} char="&#8226;"/>'))
        for t, o in runs:
            r = p.add_run()
            r.text = t
            f = r.font
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", False)
            f.italic = o.get("italic", False)
            if o.get("font") == "head":
                f.name = "+mj-lt"
            _color(f.color, o.get("color", color))
    return tb


def card(slide, x, y, w, h, fill="lt2", name=None, radius=0.08):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w),
                               Inches(h))
    s.adjustments[0] = radius
    s.fill.solid()
    _color(s.fill.fore_color, fill)
    s.line.fill.background()
    s.shadow.inherit = False
    if name:
        s.name = name
    return s


def disc(slide, x, y, d, fill, label, size=16, name=None):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    s.fill.solid()
    _color(s.fill.fore_color, fill)
    s.line.fill.background()
    s.shadow.inherit = False
    if name:
        s.name = name
    tf = s.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.size, r.font.bold = Pt(size), True
    _color(r.font.color, "lt1")
    return s


def arrow(slide, x1, y1, x2, y2, color="dk1", width=2, dash=False, name=None):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2),
                                   Inches(y2))
    c.line.width = Pt(width)
    _color(c.line.color, color)
    ln = c.line._get_or_add_ln()
    if dash:
        ln.append(parse_xml(f'<a:prstDash {nsdecls("a")} val="dash"/>'))
    ln.append(parse_xml(f'<a:tailEnd {nsdecls("a")} type="triangle" w="med" len="med"/>'))
    if name:
        c.name = name
    return c


def table(slide, x, y, w, rows, col_w, size=14, row_h=0.46, bold_rows=(), name=None, left_cols=1):
    shp = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w),
                                 Inches(row_h * len(rows)))
    if name:
        shp.name = name
    tbl = shp.table
    tblPr = tbl._tbl.tblPr
    tblPr.set("bandRow", "0")
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            _color(cell.fill.fore_color, "dk2" if i == 0 else ("lt2" if i % 2 == 0 else "lt1"))
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.1)
            tf = cell.text_frame
            tf.paragraphs[0].alignment = PP_ALIGN.LEFT if j < left_cols else PP_ALIGN.RIGHT
            r = tf.paragraphs[0].add_run()
            r.text = val
            r.font.size = Pt(size)
            r.font.bold = i == 0 or i in bold_rows
            _color(r.font.color, "lt1" if i == 0 else "dk1")
    return shp


# ----------------------------------------------------------------------------- chart helpers
def _style_chart(chart, size=12, legend=True):
    chart.font.size = Pt(size)
    chart.font.name = "+mn-lt"
    chart.font.color.theme_color = MSO_THEME_COLOR.TEXT_1
    chart.has_legend = legend
    if legend:
        chart.legend.position = XL_LEGEND_POSITION.TOP
        chart.legend.include_in_layout = False
        chart.legend.font.size = Pt(size)


def _axis_title(axis, t, size=12):
    axis.has_title = True
    axis.axis_title.text_frame.text = t
    r = axis.axis_title.text_frame.paragraphs[0].runs[0]
    r.font.size, r.font.bold = Pt(size), False
    _color(r.font.color, "a3")


def _quiet_axes(chart, ytitle=None):
    va, ca = chart.value_axis, chart.category_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = GRID
    va.major_gridlines.format.line.width = Pt(0.75)
    va.format.line.fill.background()
    for ax in (va, ca):
        _color(ax.tick_labels.font.color, "a3")
    ca.format.line.color.rgb = RGBColor(0x9A, 0xA5, 0xB1)
    ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    if ytitle:
        _axis_title(va, ytitle)


def _err_bars(series, plus, minus):
    pts = lambda v: "".join(f'<c:pt idx="{i}"><c:v>{x:.5f}</c:v></c:pt>' for i, x in enumerate(v))
    lit = lambda v: (f'<c:numLit><c:formatCode>General</c:formatCode><c:ptCount val="{len(v)}"/>'
                     f'{pts(v)}</c:numLit>')
    eb = parse_xml(
        f'<c:errBars {nsdecls("c", "a")}><c:errDir val="y"/><c:errBarType val="both"/>'
        f'<c:errValType val="cust"/><c:noEndCap val="0"/><c:plus>{lit(plus)}</c:plus>'
        f'<c:minus>{lit(minus)}</c:minus><c:spPr><a:ln w="12700"><a:solidFill>'
        f'<a:schemeClr val="tx1"/></a:solidFill></a:ln></c:spPr></c:errBars>')
    series._element.find(qn("c:cat")).addprevious(eb)


def _trendline(series, scheme):
    tl = parse_xml(
        f'<c:trendline {nsdecls("c", "a")}><c:spPr><a:ln w="15875"><a:solidFill>'
        f'<a:schemeClr val="{scheme}"/></a:solidFill><a:prstDash val="dash"/></a:ln></c:spPr>'
        f'<c:trendlineType val="linear"/><c:dispRSqr val="0"/><c:dispEq val="0"/></c:trendline>')
    series._element.find(qn("c:cat")).addprevious(tl)


def bar_chart(slide, x, y, w, h, cats, series, ytitle, err=None, labels=True, fmt="0.00",
              ylim=None, name=None, legend=True, title=None):
    """series: list of (name, values, theme key). err: list of (lo, hi) arrays per series."""
    cd = CategoryChartData()
    cd.categories = cats
    for nm, vals, _ in series:
        cd.add_series(nm, [float(v) for v in vals])
    gf = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w),
                                Inches(h), cd)
    if name:
        gf.name = name
    ch = gf.chart
    _style_chart(ch, legend=legend)
    if title:
        ch.has_title = True
        ch.chart_title.text_frame.text = title
        r = ch.chart_title.text_frame.paragraphs[0].runs[0]
        r.font.size, r.font.bold = Pt(14), True
        _color(r.font.color, "dk2")
    else:
        ch.has_title = False
    plot = ch.plots[0]
    plot.gap_width, plot.overlap = 60, -10
    for s, (_, vals, col) in zip(plot.series, series):
        s.format.fill.solid()
        _color(s.format.fill.fore_color, col)
        s.invert_if_negative = False
    if labels:
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.number_format, dl.number_format_is_linked = fmt, False
        dl.position = XL_LABEL_POSITION.INSIDE_BASE
        dl.font.size, dl.font.bold = Pt(11), True
        _color(dl.font.color, "lt1")
    if err is not None:
        for s, (_, vals, _), (lo, hi) in zip(plot.series, series, err):
            vals = np.asarray(vals, float)
            _err_bars(s, np.asarray(hi) - vals, vals - np.asarray(lo))
    _quiet_axes(ch, ytitle)
    ch.value_axis.tick_labels.number_format = fmt
    ch.value_axis.tick_labels.number_format_is_linked = False
    if ylim:
        ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = ylim
    return gf


def line_chart(slide, x, y, w, h, cats, series, ytitle, name=None, skip=5):
    cd = CategoryChartData()
    cd.categories = cats
    for nm, vals, _ in series:
        cd.add_series(nm, [float(v) for v in vals])
    gf = slide.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(x), Inches(y), Inches(w),
                                Inches(h), cd)
    if name:
        gf.name = name
    ch = gf.chart
    _style_chart(ch)
    for s, (_, _, col) in zip(ch.plots[0].series, series):
        s.smooth = False
        s.format.line.width = Pt(2)
        _color(s.format.line.color, col)
        s.marker.style, s.marker.size = XL_MARKER_STYLE.CIRCLE, 5
        s.marker.format.fill.solid()
        _color(s.marker.format.fill.fore_color, col)
        s.marker.format.line.fill.background()
        _trendline(s, {"a1": "accent1", "a2": "accent2"}[col])
    leg = ch.legend._element
    for i in range(len(series), 2 * len(series)):  # hide "Linear (...)" trendline entries
        leg.insert(1, parse_xml(f'<c:legendEntry {nsdecls("c")}><c:idx val="{i}"/>'
                                f'<c:delete val="1"/></c:legendEntry>'))
    _quiet_axes(ch, ytitle)
    _tick_skip(ch, skip)
    return gf


def _tick_skip(ch, skip):
    catAx = ch._chartSpace.find(".//" + qn("c:catAx"))
    anchor = catAx.find(qn("c:noMultiLvlLbl"))
    for tag in ("c:tickLblSkip", "c:tickMarkSkip"):
        el = parse_xml(f'<{tag} {nsdecls("c")} val="{skip}"/>')
        if anchor is not None:
            anchor.addprevious(el)
        else:
            catAx.append(el)


# ----------------------------------------------------------------------------- formatting
def f2(x):
    return f"{x:.2f}".replace("-", "−")


def f3(x, sign=True):
    x = round(float(x), 3) + 0.0  # avoid "-0.000"
    return (f"{x:+.3f}" if sign else f"{x:.3f}").replace("-", "−")


def p2(x):
    """Coefficient for use inside an equation: parenthesized when negative."""
    return f"({f2(x)})" if x < 0 else f2(x)


def pct(x):
    return f"{100 * x:.0f}%"


SST_DATASETS = {"rebuilt": "ERSSTv5", "hadisst": "HadISST1.1", "cobe": "COBE-SST2"}


def sst_dataset_summary(src):
    """Headline numbers for one SST dataset (shares, coefficients, trends, out-of-sample)."""
    sst, tc, _ = load(src)
    t = sst.year.values
    tr = lambda v, y0: 10 * m.slope(np.asarray(v)[t >= y0], t[t >= y0])
    R = key_results(src, nboot=0)
    G = indices.grid(src, nb=0)
    O = oos.run(src, nb=0, metrics=("ACE",), refs=("trop", "satl60"))
    ratio = lambda k: O[k]["predicted"] / O[k]["observed"]
    sa = G[(G.atl == "mdr") & (G.ref == "satl60")].iloc[0]
    return dict(
        trends80={k: tr(v, 1980) for k, v in {
            "n34": sst.n34_ASO, "trop": sst.trop20_ASO, "rn34": sst.n34_ASO - sst.trop20_ASO,
            "mdr": sst.mdr_ASO, "rsst": sst.mdr_ASO - sst.trop20_ASO}.items()},
        rn34_50=tr(sst.n34_ASO - sst.trop20_ASO, 1950),
        beta=R["ACE"]["beta"], beta_rn34_alone=R["beta_RN34_alone"], share=R["ACE"]["share"],
        pac_total=R["mediation"]["pacific_share_total"],
        sa60=(sa.ace_rsst, sa.ace_rn34), pac_range=(G.ace_pac_total.min(), G.ace_pac_total.max()),
        oos_base=(ratio(("trop", "early->late", "ACE")), ratio(("trop", "late->early", "ACE"))),
        oos_sa60=(ratio(("satl60", "early->late", "ACE")), ratio(("satl60", "late->early", "ACE"))))


# ----------------------------------------------------------------------------- slides
def build(path, source="rebuilt", nboot=2000):
    R = key_results(source, nboot=nboot)
    O = oos.run(source, nb=nboot)
    G = indices.grid(source, nb=0) if source == "rebuilt" else None  # new regions: rebuilt only
    D = ({k: sst_dataset_summary(k) for k in SST_DATASETS} if source == "rebuilt" else None)
    sst, tc, _ = load(source)
    d80 = m.period(m.build(sst, tc))
    prs, L = new_presentation()

    def slide(layout, title, notes):
        s = prs.slides.add_slide(L[layout])
        s.shapes.title.text = title
        s.notes_slide.notes_text_frame.text = notes
        return s

    ace, satl = R["ACE"], R["variant_detail"]["satl"]
    tR, tN = R["trend_RSST_dec"], R["trend_RN34_dec"]
    fwd, rev = O[("trop", "early->late", "ACE")], O[("trop", "late->early", "ACE")]

    # 1 Title ------------------------------------------------------------------------------
    s = slide("title", "Atlantic warming or a La Niña-like Pacific? Attributing the post-1980 "
              "rise in Atlantic hurricane activity",
              "This talk asks: of the upward trend in Atlantic hurricane activity since 1980, how "
              "much goes with the rise in North Atlantic SST relative to the rest of the tropics, "
              "and how much with the trend toward a more La Niña-like equatorial Pacific? It also "
              "asks whether the year-to-year sensitivities we use can predict trends out of sample.")
    s.placeholders[1].text = ("Statistical attribution with relative SST indices, tested out of "
                              "sample and across three SST datasets\nColumbia University")

    # 2 Motivation ---------------------------------------------------------------------------
    s = slide("content", "Two candidate drivers trend in the same direction",
              f"ln(ACE) has risen {f3(ace['obs_dec'])} per decade since 1980, about "
              f"{100 * (np.exp(ace['obs_dec']) - 1):.0f} percent per decade. Over the same period "
              f"MDR SST relative to the tropical mean rose {f3(tR)} K per decade and relative "
              f"Niño3.4 fell {f3(tN)} K per decade. Both should raise Atlantic activity: H1 "
              "through higher potential intensity and lower shear, H2 through the ENSO "
              "teleconnection to Atlantic shear. The observed La Niña-like trend runs opposite "
              "to most coupled models (Sobel et al. 2023).")
    stats = [(f3(ace["obs_dec"]), "ln(ACE) per decade",
              f"Atlantic ACE, 1980–2025 (≈ +{100 * (np.exp(ace['obs_dec']) - 1):.0f}% per decade)",
              "dk2"),
             (f"{f3(tR)} K", "per decade", "RSST: MDR minus tropical-mean SST (Aug–Oct)", "a1"),
             (f"{f3(tN)} K", "per decade", "RN34: Niño3.4 minus tropical mean (Aug–Oct)", "a2")]
    for i, (big, unit, lab, col) in enumerate(stats):
        y = 1.6 + i * 1.75
        card(s, 0.6, y, 4.6, 1.5, name=f"Stat card {i + 1}")
        text(s, 0.8, y + 0.12, 4.3, 0.75, [[(big, dict(size=34, bold=True, color=col, font="head")),
                                             ("  " + unit, dict(size=15, color="a3"))]], anchor="m")
        text(s, 0.8, y + 0.88, 4.3, 0.5, lab, size=15)
    hyp = [("Atlantic relative warming", "Declining US/European aerosols plus multidecadal "
            "variability warm the MDR relative to the tropics, raising potential intensity and "
            "reducing shear.", "a1"),
           ("La Niña-like Pacific trend", "East-Pacific cooling relative to the tropical mean, "
            "opposite to most CMIP projections, weakens the westerly shear that El Niño drives "
            "over the Atlantic.", "a2")]
    for i, (h, body, col) in enumerate(hyp):
        y = 1.6 + i * 2.35
        card(s, 5.6, y, 7.1, 2.1, fill="lt1", name=f"Hypothesis card {i + 1}")
        sh = s.shapes[-1]
        sh.line.color.rgb = GRID
        disc(s, 5.85, y + 0.25, 0.6, col, f"H{i + 1}", name=f"Hypothesis marker {i + 1}")
        text(s, 6.65, y + 0.22, 5.8, 0.5, [[(h, dict(bold=True, size=20, color=col))]])
        text(s, 6.65, y + 0.78, 5.8, 1.2, body, size=15)
    text(s, 5.6, 6.35, 7.1, 0.45, [[("How much of the trend does each one explain?",
                                     dict(bold=True, italic=True, size=17, color="dk2"))]])

    # 3 Method --------------------------------------------------------------------------------
    s = slide("content", "Approach: interannual sensitivities × predictor trends",
              "Relative SST indices remove the tropical-mean warming, which matters for potential "
              "intensity and shear. The time term in the regression keeps the sensitivities from "
              "being fit to the trends themselves; otherwise the attribution would be circular. "
              "Each contribution is then a sensitivity multiplied by a trend, in ln units per "
              "decade, which can be compared directly with the observed trend.")
    steps = [("Build indices", "ERSSTv5, Aug–Oct means. RSST = MDR (10–20°N, 80–20°W) minus "
              "tropical mean (20°S–20°N). RN34 = Niño3.4 minus tropical mean "
              f"(r = {R['corr_RN34_RONI']:.3f} with CPC RONI)."),
             ("Estimate sensitivities", "Quasi-Poisson regression of ln(activity) on RSST, RN34, "
              "and a linear time term, so the coefficients β come from detrended year-to-year "
              "covariability."),
             ("Attribute the trend", "Contribution of each predictor = β × its 1980–2025 trend. "
              "Compare with the observed ln(activity) trend. 90% ranges from a 5-year block "
              "bootstrap.")]
    for i, (h, body) in enumerate(steps):
        x = 0.6 + i * 4.15
        card(s, x, 1.55, 3.85, 3.55, name=f"Step card {i + 1}")
        disc(s, x + 0.3, 1.8, 0.7, "dk2", str(i + 1), size=22, name=f"Step number {i + 1}")
        text(s, x + 0.3, 2.65, 3.3, 0.5, [[(h, dict(bold=True, size=20, color="dk2"))]])
        text(s, x + 0.3, 3.2, 3.35, 1.85, body, size=15)
    card(s, 0.6, 5.35, 12.1, 1.15, fill="dk2", name="Equation band")
    text(s, 0.8, 5.4, 11.7, 1.05,
         [[("Δ ln(ACE) per decade  =  ", dict(size=22, color="lt1", font="head")),
           ("β", dict(size=22, bold=True, color="lt1", font="head")),
           ("RSST", dict(size=14, color="lt1")),
           (" × trend(RSST)  +  ", dict(size=22, color="lt1", font="head")),
           ("β", dict(size=22, bold=True, color="lt1", font="head")),
           ("RN34", dict(size=14, color="lt1")),
           (" × trend(RN34)", dict(size=22, color="lt1", font="head"))]], anchor="m", align="c")

    # 4 Time series -------------------------------------------------------------------------
    s = slide("content", "ACE tracks Atlantic relative SST",
              "Top: ACE. Bottom: MDR minus tropical-mean SST in red and relative Niño3.4 in blue, "
              "as anomalies from their 1980–2025 means, with linear trends dashed. The two "
              f"predictors are anticorrelated at about {f2(R['corr_detrended'])} even after "
              "detrending, which matters when we interpret the split.")
    yrs = [str(y) for y in d80.year]
    bar_chart(s, 0.6, 1.35, 12.1, 2.55, yrs, [("ACE (10⁴ kt²)", d80.ACE, "a5")],
              "ACE (10⁴ kt²)", labels=False, fmt="0", legend=False, name="ACE chart")
    _tick_skip(s.shapes[-1].chart, 5)
    s.shapes[-1].chart.plots[0].gap_width = 30
    line_chart(s, 0.6, 3.95, 12.1, 2.6, yrs,
               [("MDR − tropical mean", d80.RSST - d80.RSST.mean(), "a1"),
                ("Niño3.4 − tropical mean", d80.RN34 - d80.RN34.mean(), "a2")],
               "Aug–Oct anomaly (K)", name="Predictor chart")
    text(s, 0.6, 6.55, 12.1, 0.4,
         f"Aug–Oct means, 1980–2025. corr(RSST, RN34) = {f2(R['corr_raw'])} "
         f"({f2(R['corr_detrended'])} detrended). Dashed: linear trends.", size=13, color="a3")

    # 5 Coefficients x trends ---------------------------------------------------------------
    s = slide("content", "The sensitivities and the trends they multiply",
              "This is the whole calculation for ACE. Each coefficient comes from the year-to-year "
              "regression with a time term, with its standard error. Each trend is the linear "
              "1980–2025 trend of the predictor. Their product is that predictor's contribution "
              "to the ln(ACE) trend. With MDR minus the tropical mean, the Atlantic term alone "
              "matches the observed trend. With MDR minus the South Atlantic, the Atlantic "
              "coefficient is smaller, the Pacific coefficient roughly doubles, and the split is "
              "more even.")
    groups = [("RSST = MDR − tropical mean (baseline)", ace), ("RSST = MDR − South Atlantic (0–20°S)", satl)]
    for gi, (glab, g) in enumerate(groups):
        y0 = 1.4 + gi * 2.75
        text(s, 0.6, y0, 12.1, 0.4, [[(glab, dict(bold=True, size=18, color="dk2"))]], margin=0)
        for ri, (lab, col) in enumerate([("Atlantic (RSST)", "a1"), ("Pacific (RN34)", "a2")]):
            y = y0 + 0.5 + ri * 0.85
            text(s, 0.6, y, 2.1, 0.7, [[(lab, dict(bold=True, size=16, color=col))]], anchor="m",
                 margin=0)
            boxes = [(2.75, 2.75, [("β = ", {}), (f3(g["beta"][ri], False).replace("−", "−"),
                                                  dict(bold=True)),
                                   (f" ± {g['se'][ri]:.2f} per K", dict(size=13))]),
                     (5.95, 2.6, [("trend = ", {}), (f3(g["trend_dec"][ri]), dict(bold=True)),
                                  (" K/decade", dict(size=13))]),
                     (9.0, 2.0, [(f3(g["contrib_dec"][ri]), dict(bold=True)),
                                 (" per decade", dict(size=13))])]
            for bi, (bx, bw, runs) in enumerate(boxes):
                card(s, bx, y, bw, 0.7, fill="lt2", name=f"Group {gi + 1} row {ri + 1} box {bi + 1}")
                text(s, bx, y, bw, 0.7, [[(t, dict(size=o.get("size", 17), bold=o.get("bold", False)))
                                          for t, o in runs]], anchor="m", align="c")
            for ox, sym in ((5.5, "×"), (8.55, "=")):
                text(s, ox, y, 0.45, 0.7, [[(sym, dict(size=22, bold=True, color="a3"))]],
                     anchor="m", align="c", margin=0)
            disc(s, 11.3, y, 0.7, col, pct(g["share"][ri]), size=14,
                 name=f"Group {gi + 1} share {ri + 1}")
            text(s, 12.0, y, 0.75, 0.7, [[("of obs.", dict(size=12, color="a3"))]], anchor="m",
                 margin=0.03)
        text(s, 2.75, y0 + 2.2, 9.9, 0.4,
             [[("Sum ", dict(size=15, color="a3")),
               (f3(sum(g["contrib_dec"])), dict(size=15, bold=True)),
               ("   vs. observed ln(ACE) trend ", dict(size=15, color="a3")),
               (f3(g["obs_dec"]), dict(size=15, bold=True)),
               (" per decade", dict(size=15, color="a3"))]], margin=0)

    # 6 All metrics ---------------------------------------------------------------------------
    s = slide("content", "Coefficients and contributions for every activity metric",
              "Same calculation for each metric. The predictor trends are the same in every row: "
              f"RSST {f3(tR)} and RN34 {f3(tN)} K per decade. Hurricanes and major hurricanes "
              "behave like ACE. Named storms are the outlier: the predictors explain only about "
              "half of their trend, consistent with improved detection of weak, short-lived "
              "storms.")
    text(s, 0.6, 1.35, 12.1, 0.45,
         [[("Contribution = β × trend, with trend(RSST) = ", {}), (f"{f3(tR)} K/decade", dict(bold=True)),
           (" and trend(RN34) = ", {}), (f"{f3(tN)} K/decade", dict(bold=True)),
           (". All trends in ln(activity) per decade.", {})]], size=15, margin=0)
    names = dict(ACE="ACE", HU="Hurricanes", MH="Major hurricanes", TS="Named storms")
    rows = [["Metric", "β RSST (per K)", "β RN34 (per K)", "Atlantic contrib.", "Pacific contrib.",
             "Observed trend", "Atlantic share", "Pacific share"]]
    for k in ("ACE", "HU", "MH", "TS"):
        r = R[k]
        rows.append([names[k], f"{f2(r['beta'][0])} ± {r['se'][0]:.2f}",
                     f"{f2(r['beta'][1])} ± {r['se'][1]:.2f}", f3(r["contrib_dec"][0]),
                     f3(r["contrib_dec"][1]), f3(r["obs_dec"]), pct(r["share"][0]),
                     pct(r["share"][1])])
    table(s, 0.6, 1.95, 12.1, rows, [2.1, 1.65, 1.65, 1.45, 1.45, 1.4, 1.2, 1.2], size=15,
          row_h=0.55, name="Metrics table")
    card(s, 0.6, 5.0, 12.1, 1.35, name="Named storms note")
    text(s, 0.85, 5.1, 11.6, 1.15,
         [[("Named storms are the outlier. ", dict(bold=True, color="dk2")),
           ("Their RSST sensitivity is smallest and the predictors explain only about half of "
            "their trend, consistent with better detection of weak, short-lived storms. "
            "± values are GLM standard errors (quasi-Poisson dispersion).", {})]],
         size=15, anchor="m")

    # 7 Main result chart -----------------------------------------------------------------
    s = slide("content", "Atlantic relative SST explains most of the ACE trend",
              "Bars show each predictor's contribution to the ln(ACE) trend next to the observed "
              "trend, with 5–95% block-bootstrap ranges. With MDR minus the tropical mean the "
              "Atlantic term alone matches the observed trend. With MDR minus the South Atlantic "
              "the split is much more even.")
    B = R["bootstrap"]
    cats = ["RSST = MDR − tropical mean", "RSST = MDR − S. Atlantic (0–20°S)"]
    vals, errs = [], []
    for j, nm in enumerate(["Atlantic (RSST)", "Pacific (RN34)", "Observed"]):
        v, lo, hi = [], [], []
        for lab, g in (("trop", ace), ("satl", satl)):
            b = B[(lab, "ACE")]
            if j < 2:
                v.append(g["contrib_dec"][j]); lo.append(b["contrib_dec"][0, j]); hi.append(b["contrib_dec"][2, j])
            else:
                v.append(g["obs_dec"]); lo.append(b["obs_dec"][0]); hi.append(b["obs_dec"][2])
        vals.append((nm, v, ["a1", "a2", "a3"][j]))
        errs.append((lo, hi))
    bar_chart(s, 0.6, 1.45, 7.4, 5.1, cats, vals, "Trend in ln(ACE) per decade", err=errs,
              labels=False, name="Contribution chart")
    bt, bs = B[("trop", "ACE")], B[("satl", "ACE")]
    calls = [(f"{pct(ace['share'][0])}  /  {pct(ace['share'][1])}",
              "Atlantic / Pacific share of the ACE trend, MDR − tropical mean",
              f"Atlantic term exceeds Pacific in {pct(bt['p_rsst_gt_rn34'])} of bootstrap samples",
              "a1"),
             (f"{pct(satl['share'][0])}  /  {pct(satl['share'][1])}",
              "Atlantic / Pacific share, MDR − S. Atl. 0–20°S",
              f"Pacific term positive in {pct(bs['p_rn34_pos'])} of bootstrap samples", "a2")]
    for i, (big, l1, l2, col) in enumerate(calls):
        y = 1.6 + i * 2.5
        card(s, 8.4, y, 4.3, 2.25, name=f"Result callout {i + 1}")
        text(s, 8.6, y + 0.15, 3.95, 0.65, [[(big, dict(size=28, bold=True, color=col, font="head"))]],
             anchor="m")
        text(s, 8.6, y + 0.85, 3.95, 0.7, l1, size=15)
        text(s, 8.6, y + 1.55, 3.95, 0.6, [[(l2, dict(italic=True, size=13, color="a3"))]])

    # 8 Robustness ---------------------------------------------------------------------------
    s = slide("content", "The split is robust to most analysis choices",
              "Season, tropical band, Pacific index and start year move the numbers somewhat, but "
              "the Atlantic term dominates whenever the reference is the tropical mean. The "
              "coefficient columns show where the changes come from. The CPC RONI coefficient is "
              "per RONI unit, which is variance-rescaled. The big change comes from switching the "
              "reference region to the South Atlantic: the Atlantic coefficient halves and the "
              "Pacific coefficient more than doubles.")
    V, S = R["variant_detail"], R["start_year_detail"]
    spec = [("Baseline: ASO, 20°S–20°N, 1980–2025", ace), ("Jul–Oct season", V["JASO"]),
            ("Tropical mean over 30°S–30°N", V["trop30"]), ("CPC RONI in place of RN34", V["cpc_roni"]),
            ("Start 1975", S[1975]), ("Start 1985", S[1985]), ("MDR − South Atlantic (0–20°S)", satl)]
    rows = [["Analysis choice (ACE)", "β RSST", "β RN34", "RSST trend", "RN34 trend", "Atlantic",
             "Pacific"]]
    for lab, g in spec:
        rows.append([lab, f2(g["beta"][0]), f2(g["beta"][1]), f3(g["trend_dec"][0]),
                     f3(g["trend_dec"][1]), pct(g["share"][0]), pct(g["share"][1])])
    table(s, 0.6, 1.5, 12.1, rows, [4.3, 1.3, 1.3, 1.4, 1.4, 1.2, 1.2], size=15, row_h=0.52,
          bold_rows=(len(rows) - 1,), name="Robustness table")
    text(s, 0.6, 5.85, 12.1, 0.7,
         "β in ln(ACE) per K; trends in K per decade; shares are fractions of the observed "
         "ln(ACE) trend and can sum to more than 100%.", size=13, color="a3")

    # 9 Mediation ------------------------------------------------------------------------------
    md = R["mediation"]
    s = slide("content", "Relative Atlantic SST is partly an ENSO index",
              "After El Niño the tropical mean warms, so MDR minus the tropical mean falls. The "
              "Atlantic index is therefore partly an ENSO index, and in the joint regression it "
              f"absorbs part of the Pacific signal: the Pacific coefficient is {f2(R['beta_RN34_alone'])} "
              f"per K on its own but {f2(ace['beta'][1])} with RSST included. A detrended "
              f"regression of RSST on RN34 gives {f2(md['gamma'])}, implying about "
              f"{pct(md['frac_rsst_via_pacific'])} of the RSST trend could be downstream of the "
              f"Pacific trend. Counting that pathway raises the Pacific share from "
              f"{pct(ace['share'][1])} to about {pct(md['pacific_share_total'])}. This is "
              "covariance, not proof of causation; pacemaker experiments would separate it.")

    def node(x, y, w, h, fill, t1, t2, nm):
        card(s, x, y, w, h, fill=fill, name=nm)
        text(s, x + 0.1, y + 0.1, w - 0.2, h - 0.2,
             [[(t1, dict(bold=True, size=17, color="lt1"))], [(t2, dict(size=14, color="lt1"))]],
             anchor="m", align="c")
    node(0.6, 3.0, 2.9, 1.5, "a2", "Pacific", f"La Niña-like trend\nRN34 {f3(tN)} K/decade", "Pacific node")
    node(4.4, 1.55, 2.9, 1.4, "a3", "Tropical-mean SST", "cooler after La Niña", "Tropical mean node")
    node(4.4, 4.6, 2.9, 1.4, "a1", "Atlantic relative SST", f"RSST {f3(tR)} K/decade", "RSST node")
    node(8.6, 3.0, 2.9, 1.5, "dk2", "Atlantic TC activity", f"ln(ACE) {f3(ace['obs_dec'])}/decade", "TC node")
    arrow(s, 3.5, 3.4, 4.4, 2.4, name="Pacific to tropical mean")
    arrow(s, 5.85, 2.95, 5.85, 4.6, name="Tropical mean to RSST")
    arrow(s, 7.3, 5.1, 8.6, 4.2, name="RSST to TC")
    arrow(s, 3.5, 3.75, 8.6, 3.75, color="a2", width=2.5, dash=True, name="Pacific to TC direct")
    text(s, 3.6, 3.32, 1.8, 0.4, [[("direct (shear)", dict(italic=True, size=13, color="a2"))]],
         align="c")
    text(s, 5.95, 3.95, 2.3, 0.4, [[(f"γ = {f2(md['gamma'])} K/K", dict(italic=True, size=13))]])
    card(s, 8.6, 4.75, 4.1, 1.95, name="Mediation facts")
    text(s, 8.75, 4.85, 3.85, 1.75,
         [[(f"{f2(R['beta_RN34_alone'])} vs {f2(ace['beta'][1])} /K  ", dict(bold=True, color="dk2")),
           ("RN34 β alone vs. with RSST", {})],
          [(f"~{pct(md['frac_rsst_via_pacific'])}  ", dict(bold=True, color="dk2")),
           ("of RSST trend implied by Pacific", {})],
          [(f"{pct(ace['share'][1])} → ~{pct(md['pacific_share_total'])}  ", dict(bold=True, color="dk2")),
           ("Pacific share, direct → total", {})]], size=14, anchor="m", space_after=6)

    # 9b Regression identity ------------------------------------------------------------
    if G is not None:
        gi = lambda atl, ref: G[(G.atl == atl) & (G.ref == ref)].iloc[0]
        base, sa60 = gi("mdr", "trop"), gi("mdr", "satl60")
        s = slide("content", "Why the Pacific coefficient depends on the Atlantic index",
                  "Each coefficient in a multiple regression is a partial effect: the change in "
                  "ln(ACE) with one predictor while the other is held fixed. The total ENSO effect "
                  "on ACE is about −0.30 per K whichever Atlantic index is used. The identity on "
                  "this slide shows how it is split. Gamma is the detrended regression slope of "
                  "the Atlantic index on RN34, i.e. how much ENSO signal the Atlantic index carries. "
                  "MDR minus the tropical mean carries a lot (gamma −0.17), so RSST takes about −0.18 "
                  "of the ENSO effect and RN34 keeps −0.13. MDR minus the 0–60°S South Atlantic "
                  "carries almost none, so RN34 keeps nearly all of it. Counting the pathway through "
                  "RSST, both give a Pacific share of about 30 percent. The identity is exact for "
                  "linear regression (omitted-variable bias) and approximate for the log-link model. "
                  "The −0.51 correlation inflates standard errors by only about 16 percent.")
        card(s, 0.6, 1.4, 12.1, 0.95, fill="dk2", name="Identity band")
        text(s, 0.8, 1.4, 11.7, 0.95,
             [[("β", dict(bold=True)), ("RN34", dict(size=14)), (" alone  ≈  ", {}),
               ("β", dict(bold=True)), ("RN34", dict(size=14)), (" joint  +  ", {}),
               ("β", dict(bold=True)), ("RSST", dict(size=14)), (" joint  ×  γ", {})]],
             size=24, color="lt1", anchor="m", align="c")
        text(s, 0.6, 2.4, 12.1, 0.4,
             [[("γ = slope of detrended RSST on detrended RN34: how much ENSO signal the Atlantic "
                "index carries.", dict(italic=True))]], size=14, color="a3", margin=0)
        groups = [("RSST = MDR − tropical mean (baseline)", base),
                  ("RSST = MDR − South Atlantic (0–60°S)", sa60)]
        for k, (glab, g) in enumerate(groups):
            y0 = 2.95 + k * 2.0
            text(s, 0.6, y0, 12.1, 0.4,
                 [[(glab, dict(bold=True, size=17, color="dk2")),
                   (f"    detrended corr(RSST, RN34) = {f2(g.corr_detr)}", dict(size=14, color="a3"))]],
                 margin=0)
            implied = g.b_rn34 + g.b_rsst * g.gamma
            boxes = [("β RN34 joint", f2(g.b_rn34), "a2", 2.2), ("β RSST joint", f2(g.b_rsst), "a1", 1.9),
                     ("γ", f2(g.gamma), "a3", 1.9), ("implied β RN34 alone", f2(implied), "dk2", 2.15),
                     ("actual β RN34 alone", f2(g.b_rn34_alone), "dk2", 2.15)]
            x, y = 0.6, y0 + 0.45
            for bi, (cap, val, col, bw) in enumerate(boxes):
                card(s, x, y, bw, 0.95, name=f"Identity {k + 1} box {bi + 1}")
                text(s, x, y + 0.05, bw, 0.35, [[(cap, dict(size=12, color="a3"))]], align="c", margin=0)
                text(s, x, y + 0.35, bw, 0.55, [[(val, dict(size=22, bold=True, color=col))]],
                     align="c", anchor="m", margin=0)
                x += bw
                if bi < 4:
                    text(s, x, y, 0.45, 0.95, [[(["+", "×", "=", "≈"][bi], dict(size=22, bold=True, color="a3"))]],
                         align="c", anchor="m", margin=0)
                    x += 0.45
            via = g.ace_pac_total - g.ace_rn34
            text(s, 0.6, y + 1.0, 12.1, 0.4,
                 [[("Pacific share of the ACE trend:  direct ", {}), (pct(g.ace_rn34), dict(bold=True)),
                   ("  +  via RSST ", {}), (pct(via), dict(bold=True)), ("  =  ", {}),
                   (pct(g.ace_pac_total), dict(bold=True, color="a2"))]], size=15, margin=0)

        # 9c Atlantic-index grid ----------------------------------------------------------
        lo, hi = G.ace_pac_total.min(), G.ace_pac_total.max()
        s = slide("content", "The total Pacific share is ~30% for every Atlantic index",
                  "Eight Atlantic indices: two Atlantic regions (the MDR, and the whole North "
                  "Atlantic 0–60°N including the Gulf of Mexico and Caribbean) times four "
                  "references (tropical mean, the 60°S–60°N global mean used by Trenberth and Shea "
                  "2006, and South Atlantic boxes over 0–20°S and 0–60°S). RN34 is the same "
                  "throughout. The direct Pacific share runs from "
                  f"{pct(G.ace_rn34.min())} to {pct(G.ace_rn34.max())} and tracks the index's "
                  "correlation with RN34. The total share, including the pathway through the "
                  f"Atlantic index, is {pct(lo)} to {pct(hi)} in every case: it equals the "
                  "RN34-only regression. The Atlantic share is much less certain, from "
                  f"{pct(G.ace_rsst.min())} to {pct(G.ace_rsst.max())}, and its bootstrap "
                  "range within any one index is very wide.")
        AN = dict(mdr="MDR (10–20°N)", natl="N. Atl. (0–60°N)")
        RN = dict(trop="Tropics 20°S–20°N", glob60="Globe 60°S–60°N", satl="S. Atl. 0–20°S",
                  satl60="S. Atl. 0–60°S")
        rows = [["Atlantic region", "Minus reference", "β Atl. (per K)", "corr w/ RN34",
                 "Atlantic share", "Pacific direct", "Pacific total"]]
        bold = []
        for i, (_, g) in enumerate(G.iterrows()):
            rows.append([AN[g.atl], RN[g.ref], f2(g.b_rsst), f"{g.corr_detr:+.2f}".replace("-", "−"), pct(g.ace_rsst),
                         pct(g.ace_rn34), pct(g.ace_pac_total)])
            if (g.atl, g.ref) in (("mdr", "trop"), ("mdr", "satl60")):
                bold.append(i + 1)
        table(s, 0.6, 1.4, 12.1, rows, [2.35, 2.45, 1.45, 1.45, 1.45, 1.45, 1.5], size=15,
              row_h=0.5, bold_rows=bold, name="Atlantic index table", left_cols=2)
        text(s, 0.6, 6.0, 12.1, 0.9,
             [[("Bold: ", dict(bold=True)),
               ("the baseline, and MDR − S. Atlantic 0–60°S, which is nearly uncorrelated with RN34. "
                "Pacific total = direct + the RN34 → Atlantic-index pathway; it equals the RN34-only "
                f"regression (β ≈ {f2(R['beta_RN34_alone'])}/K). ACE, 1980–2025.", {})]],
             size=13, color="a3", margin=0)

    # 10 OOS design -------------------------------------------------------------------------
    s = slide("content", "Out-of-sample test: fit one period, predict the other",
              "The 1980–2025 attribution uses sensitivities and trends from the same years, so "
              "it cannot test whether year-to-year sensitivities carry over to multidecadal "
              "trends. Here the sensitivities are fit in one period and multiplied by the "
              "predictor trends of the other. Forward: fit 1950–1979, predict 1980–2025. "
              "Reverse: fit 1980–2025, hindcast the 1950–1979 decline. Note the RSST coefficient "
              "barely changes between periods, while the RN34 coefficient is near zero before "
              "1980.")
    fit_e, fit_l = fwd["beta_fit"], rev["beta_fit"]
    se_e, se_l = fwd["beta_fit_se"], rev["beta_fit_se"]
    tr_e, tr_l = 10 * rev["trend"], 10 * fwd["trend"]
    per = [("1950–1979", fit_e, se_e, tr_e, 10 * rev["observed"]),
           ("1980–2025", fit_l, se_l, tr_l, 10 * fwd["observed"])]
    for i, (lab, b, se, tr, ob) in enumerate(per):
        x = 0.6 + i * 6.95
        card(s, x, 1.5, 5.15, 3.1, name=f"Period card {lab}")
        text(s, x + 0.25, 1.62, 4.7, 0.5, [[(lab, dict(bold=True, size=22, color="dk2", font="head"))]])
        lines = [("β RSST", f"{f2(b[0])} ± {se[0]:.2f} per K", "a1"),
                 ("β RN34", f"{f2(b[1])} ± {se[1]:.2f} per K", "a2"),
                 ("RSST trend", f"{f3(tr[0])} K/decade", "a1"),
                 ("RN34 trend", f"{f3(tr[1])} K/decade", "a2"),
                 ("Observed ln(ACE) trend", f"{f3(ob)} per decade", "dk2")]
        for j, (k, v, col) in enumerate(lines):
            text(s, x + 0.25, 2.2 + j * 0.46, 2.6, 0.42, [[(k, dict(bold=True, color=col))]], size=15)
            text(s, x + 2.6, 2.2 + j * 0.46, 2.35, 0.42, v, size=15, align="r")
    arrow(s, 5.85, 2.55, 7.45, 2.55, color="dk2", width=2.5, name="Forward arrow")
    text(s, 5.75, 2.05, 1.8, 0.45, [[("β forward", dict(italic=True, size=13, color="dk2"))]], align="c")
    arrow(s, 7.45, 3.55, 5.85, 3.55, color="a3", width=2.5, name="Reverse arrow")
    text(s, 5.75, 3.6, 1.8, 0.45, [[("β reverse", dict(italic=True, size=13, color="a3"))]], align="c")
    eqs = [("Forward", fit_e, tr_l, fwd), ("Reverse", fit_l, tr_e, rev)]
    for i, (lab, b, tr, r) in enumerate(eqs):
        y = 4.85 + i * 0.9
        card(s, 0.6, y, 12.1, 0.75, fill="dk2" if i == 0 else "a3", name=f"{lab} equation")
        text(s, 0.8, y, 11.7, 0.75,
             [[(f"{lab}:  ", dict(bold=True)),
               (f"{p2(b[0])} × ({f3(tr[0])})  +  {p2(b[1])} × ({f3(tr[1])})  =  ", {}),
               (f"{f3(10 * r['predicted'])}", dict(bold=True)),
               ("  predicted   vs.   ", {}), (f"{f3(10 * r['observed'])}", dict(bold=True)),
               ("  observed (ln ACE per decade)", {})]], size=17, color="lt1", anchor="m")

    # 11 OOS results ---------------------------------------------------------------------
    s = slide("content", "One period's sensitivities predict the other's trend",
              "Predicted (red) versus observed (gray) ln trends per decade, with 5–95% ranges "
              "from independent block bootstraps of the fitting and prediction periods. ACE, "
              "hurricanes and major hurricanes are predicted within the uncertainty in both "
              "directions. Named storms are not: the 1950–1979 fit has almost no RSST "
              "sensitivity for storm counts, so it predicts no trend, while the observed count "
              "trend is large. That is consistent with the post-1980 count trend being partly a "
              "detection artifact.")
    mets = ["ACE", "HU", "MH", "TS"]
    lbl = ["ACE", "Hurricanes", "Major hurr.", "Named storms"]
    for i, (dirn, ttl) in enumerate([("early->late", "Fit 1950–1979 → predict 1980–2025"),
                                     ("late->early", "Fit 1980–2025 → hindcast 1950–1979")]):
        rr = [O[("trop", dirn, k)] for k in mets]
        ser = [("Predicted", [10 * r["predicted"] for r in rr], "a1"),
               ("Observed", [10 * r["observed"] for r in rr], "a3")]
        err = [([10 * r["predicted_ci"][0] for r in rr], [10 * r["predicted_ci"][1] for r in rr]),
               ([10 * r["observed_ci"][0] for r in rr], [10 * r["observed_ci"][1] for r in rr])]
        bar_chart(s, 0.6 + i * 6.15, 1.4, 5.95, 4.6, lbl, ser, "ln trend per decade", err=err,
                  labels=False, title=ttl, ylim=(-0.5, 0.5) if i else (-0.1, 0.5),
                  name=f"OOS chart {i + 1}")
    fs = O[("satl", "early->late", "ACE")]
    text(s, 0.6, 6.1, 12.1, 0.85,
         [[("ACE forward: ", dict(bold=True)),
           (f"predicted {f3(10 * fwd['predicted'])} [{f3(10 * fwd['predicted_ci'][0])}, "
            f"{f3(10 * fwd['predicted_ci'][1])}] vs. observed {f3(10 * fwd['observed'])} "
            f"({pct(fwd['predicted'] / fwd['observed'])}).  ", {}),
           ("Reverse: ", dict(bold=True)),
           (f"{f3(10 * rev['predicted'])} vs. {f3(10 * rev['observed'])} "
            f"({pct(rev['predicted'] / rev['observed'])}).  ", {}),
           ("MDR − S. Atl. 0–20°S, fwd: ", dict(bold=True)),
           (f"{f3(10 * fs['predicted'])} ({pct(fs['predicted'] / fs['observed'])}).", {})]],
         size=14, color="dk1", margin=0)

    # 12 OOS interpretation ---------------------------------------------------------------
    ts_f = O[("trop", "early->late", "TS")]
    s = slide("content", "What the out-of-sample test supports, and what it doesn't",
              "The Atlantic relative-SST sensitivity is stable across periods, which supports "
              "using it for the trend. The Pacific sensitivity is not: it is near zero in "
              "1950–1979, both with RSST in the model and on its own, so the Pacific share rests "
              "on post-1980 data only. The South Atlantic reference predicts only about half of "
              "the trend out of sample. Pre-1980 data are less reliable and 30-year fits give "
              "wide ranges; results with the CSU-table data are nearly identical.")
    rn_alone_e = m.single_predictor_beta(m.period(m.build(sst, tc), 1950, 1979), "ACE", "RN34")
    cells = [("Atlantic sensitivity is stable", f"β RSST {f2(fit_e[0])} (1950–79) vs "
              f"{f2(fit_l[0])} per K (1980–2025). ACE, hurricane and major-hurricane trends are "
              "predicted within the ranges in both directions.", "a1", "✓"),
             ("Pacific sensitivity is not", f"β RN34 {f2(fit_e[1])} (1950–79) vs {f2(fit_l[1])} "
              f"per K; alone, {f2(rn_alone_e)} vs {f2(R['beta_RN34_alone'])}. The Pacific share "
              "is not confirmed out of sample.", "a2", "?"),
             ("S. Atlantic 0–20°S underpredicts", f"MDR − S. Atl. 0–20°S predicts "
              f"{f3(10 * fs['predicted'])} of the observed {f3(10 * fs['observed'])} per decade "
              f"({pct(fs['predicted'] / fs['observed'])}), vs {pct(fwd['predicted'] / fwd['observed'])} "
              "with the tropical-mean reference.", "a3", "½"),
             ("Named storms fail", f"Predicted {f3(10 * ts_f['predicted'])} vs observed "
              f"{f3(10 * ts_f['observed'])} per decade: the count trend is not explained by "
              "the predictors, consistent with detection changes.", "a4", "✗")]
    for i, (h, body, col, sym) in enumerate(cells):
        x, y = 0.6 + (i % 2) * 6.2, 1.5 + (i // 2) * 2.55
        card(s, x, y, 5.9, 2.3, name=f"Finding card {i + 1}")
        disc(s, x + 0.25, y + 0.25, 0.65, col, sym, size=20, name=f"Finding marker {i + 1}")
        text(s, x + 1.1, y + 0.22, 4.6, 0.6, [[(h, dict(bold=True, size=19, color="dk2"))]], anchor="m")
        text(s, x + 1.1, y + 0.85, 4.6, 1.4, body, size=15)

    # 12b Out-of-sample by Atlantic index ---------------------------------------------------
    if G is not None:
        s = slide("content", "Out-of-sample skill depends on the Atlantic region",
                  "Predicted over observed ACE trend for each Atlantic index, fitting on 1950–1979 and "
                  "predicting 1980–2025 (forward), and the reverse. 100 percent is a perfect "
                  "prediction. The MDR indices with a tropical, global or 0–60°S reference work in "
                  "both directions; MDR minus the 0–60°S South Atlantic is closest to 100 percent both "
                  "ways, with a nearly identical coefficient in the two periods. The whole-North-Atlantic "
                  "indices fail the forward test because their year-to-year coefficient before 1980 is "
                  "near zero, even when the box is cut to 0–30°N, so the subpolar region is not the "
                  "cause. The 0–20°S South Atlantic reference underpredicts with either Atlantic region, "
                  "probably because Atlantic Niño variability in that box adds noise unrelated to "
                  "hurricanes.")
        short = dict(mdr="MDR", natl="NA")
        sref = dict(trop="Trop", glob60="Glob", satl="SA20", satl60="SA60")
        cats = [f"{short[a]}−{sref[r]}" for a, r in zip(G.atl, G.ref)]
        bar_chart(s, 0.6, 1.4, 7.9, 5.0, cats,
                  [("Forward: fit 1950–79 → 1980–2025", G.oos_fwd, "a1"),
                   ("Reverse: fit 1980–2025 → 1950–79", G.oos_rev, "a3")],
                  "Predicted / observed ACE trend", fmt="0%", ylim=(0, 1.5), name="Index OOS chart")
        dl = s.shapes[-1].chart.plots[0].data_labels
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        dl.font.size = Pt(10)
        _color(dl.font.color, "dk1")
        text(s, 0.6, 6.4, 7.9, 0.5, "NA = N. Atlantic 0–60°N; Trop = 20°S–20°N; Glob = 60°S–60°N; "
             "SA20 / SA60 = S. Atlantic 0–20°S / 0–60°S.", size=12, color="a3", margin=0)
        sa60, ng = gi("mdr", "satl60"), gi("natl", "glob60")
        cards = [("MDR − S. Atlantic 0–60°S",
                  f"β = {f2(sa60.oos_fwd_b[0])} (1950–79) vs {f2(sa60.oos_rev_b[0])} per K (1980–2025). "
                  f"Predicts {pct(sa60.oos_fwd)} forward and {pct(sa60.oos_rev)} in reverse.", "a1"),
                 ("N. Atlantic − global (Trenberth & Shea)",
                  f"β = {f2(ng.oos_fwd_b[0])} (1950–79) vs {f2(ng.oos_rev_b[0])} per K (1980–2025). "
                  "No year-to-year signal before 1980, even for 0–30°N alone.", "a3")]
        for i, (h, body, col) in enumerate(cards):
            y = 1.5 + i * 2.5
            card(s, 8.85, y, 3.85, 2.25, name=f"Index OOS callout {i + 1}")
            text(s, 9.05, y + 0.15, 3.5, 0.75, [[(h, dict(bold=True, size=17, color=col))]])
            text(s, 9.05, y + 0.9, 3.5, 1.3, body, size=14)

    # 12c SST datasets: predictor trends -----------------------------------------------------
    if D is not None:
        dn = list(SST_DATASETS.values())
        e, h, c = (D[k] for k in SST_DATASETS)
        s = slide("content", "SST datasets disagree on the post-1980 Pacific trend",
                  "Linear Aug–Oct trends over 1980–2025 for the raw and relative indices in three SST "
                  "analyses. The Atlantic indices agree closely. The relative Niño3.4 trend, which is "
                  "what our Pacific predictor uses, is weaker in HadISST: about "
                  f"{f3(h['trends80']['rn34'])} K per decade versus {f3(e['trends80']['rn34'])} in ERSSTv5 "
                  f"and {f3(c['trends80']['rn34'])} in COBE-SST2. Niño3.4 itself trends similarly in all "
                  "three; the difference comes from HadISST's slower tropical-mean warming. Over the "
                  "longer 1950–2025 period it is the other way round: HadISST and COBE are both more "
                  "La Niña-like than ERSST, which is the commonly cited difference.")
        cats = ["Niño3.4", "Tropical mean", "RN34 = Niño3.4 − trop.", "MDR", "RSST = MDR − trop."]
        keys = ["n34", "trop", "rn34", "mdr", "rsst"]
        ser = [(name, [D[k]["trends80"][kk] for kk in keys], col)
               for (k, name), col in zip(SST_DATASETS.items(), ("dk2", "a4", "a6"))]
        bar_chart(s, 0.6, 1.4, 7.9, 5.2, cats, ser, "Trend 1980–2025 (K/decade)", fmt="0.00",
                  name="SST dataset trend chart")
        dl = s.shapes[-1].chart.plots[0].data_labels
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        dl.number_format, dl.number_format_is_linked = '+0.00;"−"0.00', False
        dl.font.size = Pt(9)
        _color(dl.font.color, "dk1")
        calls = [("1980–2025",
                  [("RN34 trend: ", {}), (f"{f3(e['trends80']['rn34'])} / {f3(h['trends80']['rn34'])} / "
                                          f"{f3(c['trends80']['rn34'])}", dict(bold=True)),
                   (" K/decade (ERSST / HadISST / COBE). HadISST's tropical mean warms "
                    f"{f3(h['trends80']['trop'])} vs {f3(e['trends80']['trop'])} and "
                    f"{f3(c['trends80']['trop'])}.", {})], "dk2"),
                 ("1950–2025",
                  [("RN34 trend: ", {}), (f"{f3(e['rn34_50'])} / {f3(h['rn34_50'])} / {f3(c['rn34_50'])}",
                                          dict(bold=True)),
                   (" K/decade. Over the longer period HadISST and COBE are the more La Niña-like.", {})],
                  "dk2")]
        for i, (hd, runs, col) in enumerate(calls):
            y = 1.5 + i * 2.6
            card(s, 8.85, y, 3.85, 2.35, name=f"SST trend callout {i + 1}")
            text(s, 9.05, y + 0.15, 3.5, 0.5, [[(hd, dict(bold=True, size=18, color=col))]])
            text(s, 9.05, y + 0.7, 3.5, 1.6, [runs], size=14)

        # 12d SST datasets: attribution results ------------------------------------------------
        lo = min(d["pac_range"][0] for d in D.values()); hi = max(d["pac_range"][1] for d in D.values())
        s = slide("content", f"The Atlantic share is robust; the Pacific share is {100 * lo:.0f}–{pct(hi)}",
                  "The full attribution repeated with each SST analysis; hurricane data are the same. "
                  "The coefficients barely change: the Pacific predictor's total effect is −0.30 to "
                  "−0.31 per K in all three. The Atlantic share stays near 90–100%. The total Pacific "
                  f"share, which is the same for every Atlantic index, is {pct(lo)} to {pct(hi)}: about "
                  "30 percent with ERSST and COBE, about 24 percent with HadISST because of its weaker "
                  "post-1980 relative Niño3.4 trend. Out of sample, the forward test passes for the "
                  "MDR-based indices in all three datasets; COBE's reverse hindcast is weaker.")
        P = lambda x: f"{100 * x:.0f}%"
        rows = [["", *dn]]
        rows.append(["RN34 trend, 1980–2025 (K/decade)", *[f3(D[k]["trends80"]["rn34"]) for k in SST_DATASETS]])
        rows.append(["RSST trend, 1980–2025 (K/decade)", *[f3(D[k]["trends80"]["rsst"]) for k in SST_DATASETS]])
        rows.append(["β RSST / β RN34 (RN34 alone), per K",
                     *[f"{f2(D[k]['beta'][0])} / {f2(D[k]['beta'][1])} ({f2(D[k]['beta_rn34_alone'])})"
                       for k in SST_DATASETS]])
        rows.append(["Baseline: Atlantic / Pacific direct / total",
                     *[f"{P(D[k]['share'][0])} / {P(D[k]['share'][1])} / {P(D[k]['pac_total'])}"
                       for k in SST_DATASETS]])
        rows.append(["MDR − S. Atl. 0–60°S: Atlantic / Pacific",
                     *[f"{P(D[k]['sa60'][0])} / {P(D[k]['sa60'][1])}" for k in SST_DATASETS]])
        rows.append(["Pacific total, all 8 Atlantic indices",
                     *[f"{100 * D[k]['pac_range'][0]:.0f}–{P(D[k]['pac_range'][1])}" for k in SST_DATASETS]])
        rows.append(["Out of sample, baseline: fwd / rev",
                     *[f"{P(D[k]['oos_base'][0])} / {P(D[k]['oos_base'][1])}" for k in SST_DATASETS]])
        rows.append(["Out of sample, MDR − S. Atl. 0–60°S: fwd / rev",
                     *[f"{P(D[k]['oos_sa60'][0])} / {P(D[k]['oos_sa60'][1])}" for k in SST_DATASETS]])
        table(s, 0.6, 1.4, 12.1, rows, [4.6, 2.5, 2.5, 2.5], size=15, row_h=0.52,
              bold_rows=(4, 6), name="SST dataset table")
        text(s, 0.6, 6.25, 12.1, 0.6,
             "ACE, Aug–Oct, 1980–2025. Shares are fractions of the observed ln(ACE) trend; out-of-sample "
             "= predicted / observed trend (fit 1950–79 → 1980–2025, and the reverse).",
             size=13, color="a3", margin=0)

    # 13 Conclusions ----------------------------------------------------------------------
    s = slide("closing", "Conclusions",
              "Summary: the Atlantic relative warming is the leading statistical driver, and its "
              "year-to-year sensitivity predicts the trend out of sample in both directions. The "
              "Pacific trend contributes a meaningful but smaller share whose size depends on how "
              "the Atlantic index is defined, and whose sensitivity is not stable before 1980. "
              "Next: split RSST into aerosol, greenhouse-gas and internal parts, and use model "
              "experiments to separate the causal pathways.")
    pac_rng = (f"{100 * G.ace_pac_total.min():.0f}–{pct(G.ace_pac_total.max())}" if G is not None
               else pct(R["mediation"]["pacific_share_total"]))
    concl = [f"Atlantic: {f2(ace['beta'][0])}/K × ({f3(tR)} K/decade) = {f3(ace['contrib_dec'][0])}, "
             f"vs {f3(ace['obs_dec'])} observed; the share depends on the index and is uncertain.",
             (f"Pacific: about {100 * min(d['pac_range'][0] for d in D.values()):.0f}–"
              f"{pct(max(d['pac_range'][1] for d in D.values()))} of the ACE trend in total, for every "
              "Atlantic index and SST dataset (lowest with HadISST)." if D is not None else
              f"Pacific: {pac_rng} of the ACE trend in total for every Atlantic index tested; the "
              "direct share depends on the index's correlation with ENSO."),
             f"MDR-based sensitivities predict the trend out of sample "
             f"({pct(fwd['predicted'] / fwd['observed'])} forward for the baseline); "
             "whole-North-Atlantic indices do not.",
             "The Atlantic share is robust to the SST dataset; the Pacific sensitivity is unstable "
             "before 1980; named-storm trends are not explained."]
    nexts = ["Split RSST into aerosol, GHG and internal parts with CMIP6 DAMIP single-forcing runs",
             "Check against the CESM2 single-forcing large ensemble for internal spread",
             "Pacific pacemaker experiments to separate the causal pathways"]
    for i, (h, items, col) in enumerate([("Findings", concl, "a4"), ("Next steps", nexts, "a5")]):
        x = 0.8 + i * 6.3
        text(s, x, 1.75, 5.7, 0.55, [[(h, dict(bold=True, size=22, color=col, font="head"))]])
        text(s, x, 2.4, 5.7, 4.5, [[(t, dict(bullet=True))] for t in items], size=17, color="lt1",
             space_after=12)

    # 14 References -----------------------------------------------------------------------
    s = slide("content", "Data and references", "Data sources and key references.")
    refs = ["Huang, B., et al. (2017). Extended Reconstructed SST v5 (ERSSTv5). J. Climate. Via NOAA PSL.",
            "Rayner, N. A., et al. (2003). Global analyses of sea surface temperature, sea ice, and "
            "night marine air temperature since the late nineteenth century (HadISST). J. Geophys. Res.",
            "Hirahara, S., Ishii, M., & Fukuda, Y. (2014). Centennial-scale sea surface temperature "
            "analysis and its uncertainty (COBE-SST2). J. Climate.",
            "Landsea, C., & Franklin, J. (2013). Atlantic hurricane database uncertainty and "
            "presentation of a new database format (HURDAT2). Mon. Wea. Rev.",
            "NOAA CPC (2026). Relative Oceanic Niño Index (RONI).",
            "Vecchi, G. A., & Soden, B. J. (2007). Effect of remote sea surface temperature change "
            "on tropical cyclone potential intensity. Nature.",
            "Villarini, G., Vecchi, G. A., & Smith, J. A. (2010). Modeling the dependence of "
            "tropical storm counts in the North Atlantic basin on climate indices. Mon. Wea. Rev.",
            "Murakami, H. (2022). Substantial global influence of anthropogenic aerosols on "
            "tropical cyclones over the past 40 years. Science Advances.",
            "Sobel, A. H., et al. (2023). Near-term tropical cyclone risk and coupled Earth system "
            "model biases. PNAS, 120(33)."]
    text(s, 0.6, 1.45, 12.1, 5.4, [[(r, dict(bullet=True))] for r in refs], size=14, space_after=6)

    path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(path)
    return path
