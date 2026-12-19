"""Build the AGU26 Bright STaRS online iPoster (editable PPTX).  All numbers are read from
../analysis/outputs/results.json (nothing typed by hand)."""
import json, os, math, re
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, 'figures')
R = json.load(open(os.path.join(HERE, '..', 'corrected', 'outputs', 'results_corrected.json')))
pr = R['params_raw_units']; alpha, b1, b2, b3 = pr['alpha'], pr['beta1'], pr['beta2'], pr['beta3']
S_ = R['scenarios']; D_ = R['desc']; K_ = R['k_stats']; F_ = R['fit']; RES = R['residual']; SMP = R['sample']; SRC = R['source']
kbar = S_['mean_weather']['k']; Ub10, Pb10 = D_['wind_mean_ms'] * 10, D_['precip_mean_mm'] * 10
share = [b3 / kbar * 100, b1 * Ub10 / kbar * 100, b2 * Pb10 / kbar * 100]
RT = R['return_tendency']
NAVY, TEAL, GOLD = RGBColor(0x0b, 0x2a, 0x4a), RGBColor(0x0a, 0x8f, 0x9c), RGBColor(0xd0, 0x8a, 0x2e)
INK, MUTE, BG, WHITE = RGBColor(0x16, 0x23, 0x3a), RGBColor(0x5b, 0x6b, 0x7d), RGBColor(0xee, 0xf2, 0xf6), RGBColor(255, 255, 255)
FONT = 'Arial'

prs = Presentation(); prs.slide_width, prs.slide_height = Inches(48), Inches(27)
s = prs.slides.add_slide(prs.slide_layouts[6])
bg = s.background.fill; bg.solid(); bg.fore_color.rgb = BG

def rect(x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line: sh.line.color.rgb = line; sh.line.width = Pt(1.5)
    else: sh.line.fill.background()
    sh.shadow.inherit = False
    return sh

def text(x, y, w, h, paras, size=28, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.08, after=8):
    """paras: list of str or (str, dict) ; dict keys: size,bold,color,italic,bullet,after"""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame
    tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.03)
    first = True
    for p_ in paras:
        t, o = (p_, {}) if isinstance(p_, str) else p_
        p = tf.paragraphs[0] if first else tf.add_paragraph(); first = False
        p.alignment = align; p.line_spacing = spacing; p.space_after = Pt(o.get('after', after))
        if o.get('bullet'):
            pPr = p._p.get_or_add_pPr(); pPr.set('marL', str(int(Inches(0.5)))); pPr.set('indent', str(-int(Inches(0.5))))
            from lxml import etree
            bu = etree.SubElement(pPr, '{http://schemas.openxmlformats.org/drawingml/2006/main}buChar'); bu.set('char', '•')
        # allow **bold** segments
        parts = re.split(r'(\*\*.*?\*\*)', t)
        for seg in parts:
            if not seg: continue
            r = p.add_run(); isb = seg.startswith('**'); r.text = seg.strip('*') if isb else seg
            f = r.font; f.name = FONT; f.size = Pt(o.get('size', size)); f.bold = o.get('bold', bold) or isb
            f.italic = o.get('italic', False); f.color.rgb = o.get('color', color)
    return tb

def panel(x, y, w, h, title, accent=NAVY):
    rect(x, y, w, h, WHITE, MSO_SHAPE.RECTANGLE, line=RGBColor(0xd5, 0xdd, 0xe6))
    rect(x, y, w, 0.95, accent)
    rect(x, y, 0.22, 0.95, GOLD)
    text(x + 0.5, y + 0.0, w - 0.7, 0.95, [title], size=38, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    return y + 1.1

def pic(name, x, y, w=None, h=None, alt=None):
    path = os.path.join(FIG, name); iw, ih = Image.open(path).size
    if w and not h: h = w * ih / iw
    if h and not w: w = h * iw / ih
    p = s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    if alt: p._element.nvPicPr.cNvPr.set('descr', alt)
    return p, h

def table(x, y, w, rows, colw, size=24, rowh=0.62, header=True):
    nr, nc = len(rows), len(rows[0])
    gs = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(rowh * nr)); tbl = gs.table
    gs._element.graphic.graphicData.tbl.tblPr.set('bandRow', '0')
    for j, cw in enumerate(colw): tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(rowh)
        for j, val in enumerate(row):
            c = tbl.cell(i, j); c.fill.solid(); c.fill.fore_color.rgb = NAVY if (header and i == 0) else (WHITE if i % 2 else BG)
            c.margin_left = c.margin_right = Inches(0.1); c.margin_top = c.margin_bottom = Inches(0.04); c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame; tf.paragraphs[0].alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = tf.paragraphs[0].add_run(); r.text = str(val); f = r.font; f.name = FONT; f.size = Pt(size)
            f.bold = (header and i == 0); f.color.rgb = WHITE if (header and i == 0) else INK
    return rowh * nr

# ================= HEADER =================
rect(0, 0, 48, 3.4, NAVY); rect(0, 3.4, 48, 0.12, GOLD)
text(1.0, 0.1, 36.5, 2.3, ['Modeling Meteorological Controls on PM2.5 Recovery in Orange County, California Using a First-Order Accumulation-Removal System'],
     size=58, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)
text(1.0, 2.35, 36.5, 0.9, ['**Ashton Jung**  ·  Troy High School, Fullerton, California, USA'], size=34, color=RGBColor(0xdb, 0xe6, 0xf2))
rect(38.3, 0.3, 8.7, 2.8, RGBColor(0x12, 0x3a, 0x63))
text(38.5, 0.38, 8.3, 2.65, [('AGU26', dict(size=44, bold=True, color=GOLD, after=2)), ('Bright STaRS', dict(size=34, bold=True, color=WHITE, after=2)),
     ('Bright Students Training as Research Scientists', dict(size=19, color=RGBColor(0xdb, 0xe6, 0xf2), after=6)), ('Abstract ID 2070542  ·  Online poster', dict(size=24, bold=True, color=WHITE))], align=PP_ALIGN.CENTER)

# ================= LAYOUT =================
TOP, BOT, MX, GUT = 3.9, 24.5, 0.9, 0.7
CW = (48 - 2 * MX - 2 * GUT) / 3
X = [MX + i * (CW + GUT) for i in range(3)]
IN, PGAP, TITLE_H = 0.35, 0.25, 1.1
def est_text_h(paras, size, width, after=6, spacing=1.08):
    tot = 0
    for p_ in paras:
        t, o = (p_, {}) if isinstance(p_, str) else p_
        sz = o.get('size', size); w = width - (0.5 if o.get('bullet') else 0) - 0.1
        n = len(re.sub(r'\*\*', '', t)); cpl = max(10, int(w * 72 / (sz * 0.46)))
        lines = math.ceil(n / cpl)
        tot += lines * sz * 1.12 * spacing / 72 + o.get('after', after) / 72
    return tot + 0.1

def item_h(it, sc):
    k = it[0]; w = CW - 2 * IN
    if k == 'text': return est_text_h(it[1], it[2], w, it[3] if len(it) > 3 else 6)
    if k == 'pic':
        iw, ih = Image.open(os.path.join(FIG, it[1])).size; ww = (CW - 2 * it[2]) * sc if it[2] is not None else w
        return ww * ih / iw + 0.12
    if k == 'eqs':
        tot = 0
        for nm in it[1]:
            iw, ih = Image.open(os.path.join(FIG, nm)).size; ww = min(w - 0.4, iw / 300 * 1.0 * sc); tot += ww * ih / iw + 0.22
        return tot
    if k == 'table': return it[1] * 0.58 + 0.1
    if k == 'gap': return it[1]

def panel_content_h(items, sc): return sum(item_h(i, sc) for i in items) + 0.2

def draw_panel(x, y, h, title, items, sc, accent=NAVY):
    yy = panel(x, y, CW, h, title, accent)
    for it in items:
        k = it[0]; w = CW - 2 * IN
        if k == 'text':
            hh = est_text_h(it[1], it[2], w, it[3] if len(it) > 3 else 6)
            text(x + IN, yy, w, hh + 0.2, it[1], size=it[2], after=it[3] if len(it) > 3 else 6); yy += hh
        elif k == 'pic':
            iw, ih = Image.open(os.path.join(FIG, it[1])).size; ww = (CW - 2 * it[2]) * sc; hh = ww * ih / iw
            pic(it[1], x + (CW - ww) / 2, yy, w=ww, alt=it[3]); yy += hh + 0.12
        elif k == 'eqs':
            for nm in it[1]:
                iw, ih = Image.open(os.path.join(FIG, nm)).size; ww = min(w - 0.4, iw / 300 * 1.0 * sc)
                pic(nm, x + IN + 0.25, yy, w=ww, alt='Model equation'); yy += ww * ih / iw + 0.22
        elif k == 'table':
            table(x + IN, yy, w, it[2], it[3], size=it[4] if len(it) > 4 else 24, rowh=0.58); yy += it[1] * 0.58 + 0.1
        elif k == 'gap': yy += it[1]

def draw_column(ci_, panels):
    """panels: list of (title, items, accent). Find the largest figure scale that fits, then stretch to the bottom."""
    avail = BOT - TOP - PGAP * (len(panels) - 1)
    lo, hi = 0.3, 1.0
    need = lambda sc: sum(TITLE_H + panel_content_h(p[1], sc) for p in panels)
    if need(hi) <= avail: sc = hi
    else:
        for _ in range(40):
            mid = (lo + hi) / 2
            if need(mid) <= avail: lo = mid
            else: hi = mid
        sc = lo
    extra = max(0, avail - need(sc)) / len(panels)
    y = TOP
    for title, items, accent in panels:
        h = TITLE_H + panel_content_h(items, sc) + extra
        draw_panel(X[ci_], y, h, title, items, sc, accent); y += h + PGAP
    print(f'column {ci_}: scale {sc:.2f}; need@1.0={need(1.0):.1f} need@0.8={need(0.8):.1f} avail={avail:.1f}; panels@1.0:', [round(TITLE_H + panel_content_h(p[1], 1.0),1) for p in panels])

def S(paras, size, after=6): return ('text', paras, size, after)


rows_par = [['Parameter', 'Estimate', 'Unit'],
            ['α  (baseline accumulation)', f'{alpha:.4f}', 'µg m⁻³ d⁻¹'],
            ['β₁  (wind)', f'{b1:.6f}', f'd⁻¹ per 0.1 m s⁻¹ ({b1*10:.4f} per m s⁻¹)'],
            ['β₂  (precipitation)', f'{b2:.6f}', f'd⁻¹ per 0.1 mm ({b2*10:.4f} per mm)'],
            ['β₃  (background loss)', f'{b3:.6f}', 'd⁻¹']]
rows_sc = [['Weather scenario', 'U (m s⁻¹)', 'P (mm)', 'k (d⁻¹)', 'C* (µg m⁻³)', 'Days to remove 90%']]
for key, lab in [('calm_dry', 'Calm, dry (wind 10th pct.)'), ('mean_weather', 'Mean weather'), ('windy_dry', 'Windy, dry (wind 90th pct.)'), ('rainy_mean_wind', 'Heavy rain (wet-day 90th pct.)')]:
    e = S_[key]; rows_sc.append([lab, f"{e['U_tenths_ms']/10:.1f}", f"{e['P_tenths_mm']/10:.1f}", f"{e['k']:.3f}", f"{e['equilibrium']:.1f}", f"{e['t90_days']:.1f}"])
AB = R['submitted_abstract']
rows_ab = [['', 'Submitted abstract', 'This poster'],
           ['Weather station', 'USW00023187', 'USW00093184 (John Wayne Airport)'],
           ['Daily records (N)', f"{AB['N']:,}", f"{SMP['N_days']:,}"],
           ['Pairs (C(t), C(t+1))', '4,104', f"{SMP['N_pairs']:,}"],
           ['RMSE / MAE (µg m⁻³)', f"{AB['rmse']:.2f} / {AB['mae']:.2f}", f"{F_['rmse']:.2f} / {F_['mae']:.2f}"]]
lo, hi = RT[0], RT[-1]
PK = R['peaks']
def S(paras, size, after=8): return ('text', paras, size, after)

# ---------- COLUMN A ----------
draw_column(0, [
 ('Research Question & Data', [
   S([('**Question.** Can daily PM2.5 in Orange County be described by a first-order accumulation–removal model in which wind, precipitation and a background term set the removal rate? Meteorology modulates PM2.5 [1–3].', {})], 27, 18),
   S([('**PM2.5:** U.S. EPA Air Quality System daily means; Anaheim and Mission Viejo monitors averaged to one county value per day', dict(bullet=True)),
      ('**Weather:** NOAA GHCN-Daily wind speed and precipitation, John Wayne Airport (USW00093184)', dict(bullet=True)),
      (f"**Sample:** {SMP['N_days']:,} complete days, 1 Jan 2014 – 16 Dec 2025; {SMP['N_pairs']:,} pairs of consecutive days (C(t), C(t+1)). Means: PM2.5 {D_['pm25_mean']:.1f} µg m⁻³, wind {D_['wind_mean_ms']:.1f} m s⁻¹, precipitation {D_['precip_mean_mm']:.2f} mm d⁻¹", dict(bullet=True)),
      ], 26, 7)], NAVY),
 ('Model', [
   ('pic', 'c_fig1_schematic.png', 2.3, 'Schematic: baseline accumulation feeds PM2.5; wind, precipitation and background loss remove it'),
   S(['C: PM2.5 (µg m⁻³); U: wind; P: precipitation; α: baseline accumulation (µg m⁻³ d⁻¹); β₁, β₂, β₃ ≥ 0. Removal rate k = β₁U + β₂P + β₃ (d⁻¹).'], 25, 4),
   ('eqs', ['eq_continuous.png', 'eq_discrete.png', 'eq_equilibrium.png']),
   S(['For fixed weather and k > 0, C* is the unique, stable equilibrium; the one-day update is stable when 0 < k < 2.'], 25, 4)], NAVY),
 ('Methods', [
   S([('**Estimation:** least squares on C(t+1) − C(t) = α − k·C(t), β ≥ 0 (all estimates positive); wind and precipitation in units of 0.1 m s⁻¹ and 0.1 mm.', dict(bullet=True)),
      (f"**Fit statistics:** RMSE and MAE of one-day-ahead predictions over all {SMP['N_pairs']:,} pairs.", dict(bullet=True)),
      ('**Simulation:** a +25 µg m⁻³ pulse above C* with weather held fixed; recovery is the time to remove 90% of the pulse.', dict(bullet=True)),
      (f"**Update to the abstract:** weather is now from John Wayne Airport (USW00093184), not {AB['station']}, with consecutive-day pairs only; same model. RMSE/MAE: {F_['rmse']:.2f}/{F_['mae']:.2f} here, {AB['rmse']:.2f}/{AB['mae']:.2f} in the abstract.", dict(bullet=True))], 24, 6)], NAVY)])

# ---------- COLUMN B ----------
draw_column(1, [
 ('Results: One-Day-Ahead Fit', [
   ('pic', 'c_fig2_fit_timeseries.png', 0.1, 'Observed and fitted PM2.5: monthly means and a daily record'),
   S([f"**RMSE {F_['rmse']:.2f} and MAE {F_['mae']:.2f} µg m⁻³** (N = {F_['n']:,} pairs). The mean residual is zero by construction of least squares; lag-1 residual autocorrelation is {RES['lag1_autocorr']:.2f}. The fit follows the long-term level and underestimates sharp peaks."], 26)], NAVY),
 ('Results: Fit Diagnostics & Return Tendency', [
   ('pic', 'c_fig3_fit_and_return.png', 0.1, 'Observed versus fitted next-day PM2.5 and mean next-day change versus concentration'),
   S([f"Mean next-day change falls from **+{lo['mean_dC']:.1f}** (C < 5) to **{hi['mean_dC']:.1f} µg m⁻³** (C ≥ 25). For observed C(t+1) ≥ 25 µg m⁻³ ({PK['n_pairs_obs_ge_25']} pairs), the fit was too low in {PK['share_underpredicted']*100:.0f}%."], 26)], NAVY),
 ('Estimated Parameters', [
   ('table', len(rows_par), rows_par, [4.5, 2.4, 7.3], 23),
   S([f"At mean weather k = {kbar:.3f} d⁻¹: background loss {share[0]:.0f}%, wind {share[1]:.0f}%, precipitation {share[2]:.0f}% of removal."], 25, 4)], NAVY)])

# ---------- COLUMN C ----------
draw_column(2, [
 ('Stability & Recovery', [
   ('pic', 'c_fig4_stability_recovery.png', 0.1, 'Simulated return to equilibrium and recovery time versus removal strength'),
   ('table', len(rows_sc), rows_sc, [4.6, 1.8, 1.5, 1.6, 2.2, 2.6], 21)], NAVY),
 ('Key Findings', [
   S([('**Observed (from the fit)**', dict(color=TEAL, bold=True, after=3)),
      (f"RMSE {F_['rmse']:.2f} and MAE {F_['mae']:.2f} µg m⁻³ over {F_['n']:,} one-day-ahead predictions", dict(bullet=True)),
      (f"All removal coefficients are positive; background loss accounts for {share[0]:.0f}% of removal at mean weather", dict(bullet=True)),
      (f"Mean next-day change falls from {lo['mean_dC']:+.1f} to {hi['mean_dC']:+.1f} µg m⁻³ as concentration rises", dict(bullet=True)),
      ('**Model implications**', dict(color=TEAL, bold=True, after=3)),
      (f"k = {K_['min']:.2f}–{K_['max']:.2f} d⁻¹ on every day, so |1 − k| < 1: the one-day update is stable under each day's weather", dict(bullet=True)),
      (f"C* = {S_['rainy_mean_wind']['equilibrium']:.1f}–{S_['calm_dry']['equilibrium']:.1f} µg m⁻³ and 90% recovery in {S_['rainy_mean_wind']['t90_days']:.1f}–{S_['calm_dry']['t90_days']:.1f} days across scenarios; stronger removal shortens recovery", dict(bullet=True))], 25, 6)], NAVY),
 ('Limitations', [
   S([('Linear, spatially uniform removal with constant α (no seasonality or emission trends)', dict(bullet=True)),
      ('Weather from one airport station applied to a two-monitor county average', dict(bullet=True)),
      ('Fit statistics are in-sample; peaks are underestimated', dict(bullet=True)),
      (f"{SMP['calendar_gaps_excluded']} calendar gaps in the record are excluded from the pairs", dict(bullet=True)),
      ('**Next:** time-varying α, nonlinear removal, temperature and wildfire terms', dict(bullet=True))], 24, 5)], RGBColor(0x5b, 0x6b, 0x7d))])

# ================= FOOTER =================
rect(0, 24.75, 48, 2.25, NAVY)
text(0.9, 24.78, 46.2, 2.2, [
    ('**References.** [1] Tai, A. P. K., Mickley, L. J., & Jacob, D. J. (2010). Correlations between fine particulate matter (PM2.5) and meteorological variables in the United States: Implications for the sensitivity of PM2.5 to climate change. Atmos. Environ., 44(32), 3976–3984. doi:10.1016/j.atmosenv.2010.06.060   [2] Jacob, D. J., & Winner, D. A. (2009). Effect of climate change on air quality. Atmos. Environ., 43(1), 51–63. doi:10.1016/j.atmosenv.2008.09.051   [3] Tai, A. P. K., Mickley, L. J., Jacob, D. J., et al. (2012). Meteorological modes of variability for fine particulate matter (PM2.5) air quality in the United States. Atmos. Chem. Phys., 12(6), 3131–3145. doi:10.5194/acp-12-3131-2012   Model background: Logan, J. D. (2015). A First Course in Differential Equations. Springer.', dict(size=20, color=RGBColor(0xdb, 0xe6, 0xf2), after=4)),
    ('**Data:** U.S. EPA Air Quality System; NOAA NCEI GHCN-Daily.   **Contact:** ajung0705@gmail.com', dict(size=21, color=WHITE, after=0))], anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)

notes = open(os.path.join(HERE, 'script_3min_FINAL.md'), encoding='utf-8').read()
s.notes_slide.notes_text_frame.text = notes
prs.core_properties.title = 'AGU26 Bright STaRS iPoster - Abstract 2070542'; prs.core_properties.author = 'Ashton Jung'
out = os.path.join(HERE, 'AGU26_iPoster_2070542_FINAL_editable.pptx'); prs.save(out); print('saved', out)

