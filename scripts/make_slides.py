"""Builds slides/Midterm2_Japan_Tourism.pptx (export to PDF with PowerPoint or LibreOffice)."""
from pathlib import Path
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "slides" / "img"
INK, INK2, BLUE, ORANGE, LIGHT, WHITE = (RGBColor(0x19, 0x19, 0x19), RGBColor(0x66, 0x66, 0x66), RGBColor(0x25, 0x7D, 0xE0),
                                        RGBColor(0xF4, 0x72, 0x30), RGBColor(0xF3, 0xF5, 0xF8), RGBColor(255, 255, 255))
RED = RGBColor(0xC8, 0x10, 0x2E)
h = pd.read_csv(ROOT / "data/headlines_sentiment.csv")
prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]

def text(s, x, y, w, hh, lines, size=16, color=INK, bold=False, font="Calibri"):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(hh)); tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(lines if isinstance(lines, list) else [lines]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); b = bold
        if isinstance(line, tuple): line, b = line
        r = p.add_run(); r.text = line; r.font.size = Pt(size); r.font.color.rgb = color; r.font.bold = b; r.font.name = font
        p.space_after = Pt(6)
    return tb

def slide(title, num, kicker):
    s = prs.slides.add_slide(BLANK)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.18), prs.slide_height); bar.fill.solid(); bar.fill.fore_color.rgb = RED; bar.line.fill.background()
    text(s, 0.6, 0.3, 12, 0.4, kicker, 13, RED, True)
    text(s, 0.6, 0.6, 12.2, 1.0, title, 26, INK, True)
    text(s, 12.3, 7.0, 0.8, 0.4, str(num), 11, INK2)
    text(s, 0.6, 7.0, 9, 0.4, "Foreign tourism to Japan 2015–2025 · Midterm 2 · Power BI · 2026", 10, INK2)
    return s

def code(s, x, y, w, hh, src, size=11):
    b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(hh)); b.fill.solid(); b.fill.fore_color.rgb = LIGHT; b.line.fill.background()
    tb = text(s, x + 0.15, y + 0.1, w - 0.3, hh - 0.2, src.split("\n"), size, INK, font="Consolas")
    for p in tb.text_frame.paragraphs: p.space_after = Pt(0)

def placeholder(s, x, y, w, hh, label):
    b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(hh)); b.fill.solid(); b.fill.fore_color.rgb = LIGHT
    b.line.color.rgb = INK2; b.line.dash_style = 4; tf = b.text_frame; tf.word_wrap = True; tf.text = label
    for p in tf.paragraphs:
        for r in p.runs: r.font.size = Pt(13); r.font.color.rgb = INK2

def pic(s, name, x, y, w): s.shapes.add_picture(str(IMG / name), Inches(x), Inches(y), width=Inches(w))

# 1 title
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height); bg.fill.solid(); bg.fill.fore_color.rgb = RGBColor(0x1B, 0x1F, 0x2E); bg.line.fill.background()
dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10.2), Inches(1.2), Inches(2.2), Inches(2.2)); dot.fill.solid(); dot.fill.fore_color.rgb = RED; dot.line.fill.background()
text(s, 0.9, 1.6, 9, 0.5, "DATA BRIEFING · TOURISM · JAPAN", 16, RGBColor(0xF2, 0x9C, 0xA8), True)
text(s, 0.9, 2.2, 9.2, 2, "Foreign tourism to Japan, 2015–2025: record growth, COVID collapse and the weak yen", 38, WHITE, True)
text(s, 0.9, 4.6, 11, 0.5, "Client: Kazakhstani tour operator planning tours to Japan (scenario)", 18, RGBColor(0xDD, 0xE0, 0xE8))
text(s, 0.9, 5.5, 11, 1.2, ["Author: Your Name · Group …", "Midterm 2 · Power BI · Oriental studies · 2026–2027"], 14, RGBColor(0xDD, 0xE0, 0xE8))

# 2 question
s = slide("How did foreign tourism to Japan change in 2015–2025 — which markets drove it, how deep was the COVID collapse, and is growth linked to the weak yen?", 2, "1 · CLIENT AND RESEARCH QUESTION")
text(s, 0.6, 2.7, 6, 4, [("Why it matters for the client", True), "A Kazakhstani tour operator wants to launch Japan tours.",
    "It needs to know whether the boom is stable, when Japan is crowded, and how prices (yen, fees) move.",
    ("Scope", True), "46 source markets · 132 months (Jan 2015 – Dec 2025)", "+ 545 news headlines (Dec 2025 – Dec 2026)"], 16)
text(s, 7.0, 2.7, 5.8, 4, [("Dashboard answers", True), "① How big are the growth, the collapse and the recovery?", "② Which markets lead — and which are still below 2019?",
    "③ Does the weak yen move together with visitors?", "④ What do the media say about tourism to Japan?"], 16)

# 3 data + PQ
s = slide("Two official open sources → 5,988 clean rows; sum = JNTO total in all 132 months", 3, "2 · DATA SOURCES AND POWER QUERY")
text(s, 0.6, 1.8, 6.0, 5, [("Sources", True), "① JNTO — visitor arrivals by nationality and month (Excel, 1 sheet per year, Japanese labels)",
    "② FRED EXJPUS — yen per US dollar, monthly", "③ Google News RSS — 545 headlines (Python)",
    ("Power Query steps", True), "Find header row · keep 12 month columns · label from col. 1 or 2", "Remove full-width spaces · remove empty rows · unpivot",
    "Append 11 sheets · merge with translation table", "Types · residual 'Other <Region>' (2015) · QA check = 0 rows"], 14)
code(s, 6.9, 1.9, 6.0, 4.7, """// fnParseJntoSheet (written with AI help)
(Sheet as table, Year as number) as table =>
let
  Rows = Table.ToRows(Sheet),
  HeaderIndex = List.PositionOf(
    List.Transform(Rows, each List.Contains(_, "1月")), true),
  Promoted = Table.PromoteHeaders(
    Table.Skip(Sheet, HeaderIndex)),
  MonthCols = List.Select(Table.ColumnNames(Promoted),
    each Text.EndsWith(_, "月")),
  ...  // label from column 1 or 2, remove #(3000)
  Unpivoted = Table.UnpivotOtherColumns(Kept,
    {"LabelJP"}, "MonthJP", "Arrivals"),
  AddedDate = Table.AddColumn(OnlyNumbers, "Date",
    each #date(Year, Number.From(
      Text.BeforeDelimiter([MonthJP], "月")), 1))
in AddedDate""", 11)

# 4 model
s = slide("Star schema: two fact tables share one date dimension; single-direction 1:* relationships", 4, "3 · DATA MODEL")
def node(x, y, w, hh, title, body, color):
    b = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(hh)); b.fill.solid(); b.fill.fore_color.rgb = WHITE; b.line.color.rgb = color; b.line.width = Pt(2)
    tf = b.text_frame; tf.word_wrap = True; tf.text = title; r0 = tf.paragraphs[0].runs[0]; r0.font.bold = True; r0.font.size = Pt(15); r0.font.color.rgb = INK
    p = tf.add_paragraph(); r = p.add_run(); r.text = body; r.font.size = Pt(11); r.font.color.rgb = INK2
node(0.7, 2.0, 3.4, 1.4, "DimMarket (46)", "Market (key) · Region · MarketType", BLUE)
node(5.0, 2.0, 3.6, 1.4, "DimDate (4,018 days)", "CALENDAR 2015–2025 · marked date table · Year · Month · Period · Season", BLUE)
node(1.9, 4.4, 4.2, 1.8, "FactArrivals (5,988)", "Market · Date · Arrivals · Arrivals_2019_same_month · Vs2019 · JPY_per_USD", ORANGE)
node(7.6, 4.4, 3.0, 1.8, "FactFX (132)", "Date · JPY_per_USD", ORANGE)
for x1, y1, x2, y2 in [(2.4, 3.4, 3.4, 4.4), (6.4, 3.4, 4.8, 4.4), (7.2, 3.4, 9.0, 4.4)]:
    c = s.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2)); c.line.color.rgb = INK2; c.line.width = Pt(2)
text(s, 9.1, 2.0, 3.9, 2.3, ["All: 1 → *, single", "Headlines (545): separate table", "Replace with Model view screenshot"], 12, INK2)
text(s, 10.8, 4.4, 2.3, 2, ["AI proposal accepted;", "changed: yen rate also in FactArrivals (for Key Influencers)"], 11, INK2)

# 5 DAX
s = slide("18 measures; DimDate makes SAMEPERIODLASTYEAR work; recovery is measured against 2019", 5, "3 · DAX")
code(s, 0.6, 1.8, 6.2, 4.9, """Arrivals YoY % =
VAR Prev = CALCULATE ( [Arrivals],
           SAMEPERIODLASTYEAR ( DimDate[Date] ) )
RETURN IF ( NOT ISBLANK ( Prev ),
            DIVIDE ( [Arrivals] - Prev, Prev ) )

Arrivals same period 2019 =
CALCULATE ( [Arrivals],
    REMOVEFILTERS ( DimDate ),
    DimDate[Year] = 2019,
    VALUES ( DimDate[MonthNo] ) )

Recovery vs 2019 % =
DIVIDE ( [Arrivals], [Arrivals same period 2019] )""", 12)
code(s, 6.9, 1.8, 6.0, 2.6, """Market share % =
DIVIDE ( [Arrivals],
  CALCULATE ( [Arrivals], REMOVEFILTERS ( DimMarket ) ) )

Market rank =
IF ( HASONEVALUE ( DimMarket[Market] ),
  RANKX ( ALLSELECTED ( DimMarket[Market] ),
          [Arrivals], , DESC, DENSE ) )""", 11)
text(s, 6.9, 4.6, 6.0, 2.2, [("AI errors I fixed (AI log, entries 10 and 10b)", True), "Measure [Arrivals] put in FactArrivals clashed with the column → only 17 of 18 saved; moved to DimDate.", "Share of positive headlines = 116 % with the slicer on Negative → fixed with KEEPFILTERS.",
    "Check: 2025 = 133.9 % of 2019 · April 2025 = 133.6 %."], 13)

# 6 findings 1
s = slide("Record 42.7 M visitors in 2025 — 134 % of 2019, after only 0.25 M in 2021", 6, "4 · DASHBOARD — FINDINGS")
pic(s, "after.png", 0.5, 1.75, 8.0)
pic(s, "before.png", 8.8, 1.75, 2.6)
text(s, 11.5, 1.75, 1.7, 3.2, [("Before → after", True), "AI design review (log 11): legend on top, visuals full width, slicer filters only the cards."], 10, INK2)
text(s, 8.8, 5.0, 4.3, 1.9, ["Borders were closed to tourists from spring 2020 to October 2022; growth restarted in 2023 (+554 %) and continued in 2024 (+47 %) and 2025 (+16 %).",
    "Record month: April 2025 — 3.91 M. Power BI anomaly detection flags no month: it adapts to the 3-year COVID gap (checked)."], 11)

# 7 findings 2
s = slide("Korea overtook China; long-haul markets nearly doubled; the yen is 37 % weaker than in 2019", 7, "4 · DASHBOARD — MARKETS, YEN, AI VISUALS")
pic(s, "page2.png", 0.5, 1.75, 8.6)
text(s, 9.4, 1.75, 3.7, 5.2, [("Table", True), "Korea 9.46 M (169 % of 2019) is No. 1; China 9.10 M is still 95 %; Thailand 94 %.",
    ("AI 1 · Decomposition Tree", True), "Asia 33.8 M = 79 % of 2025; Korea + China = 44 %.",
    ("AI 2 · Key Influencers (2025)", True), "45 of 540 market-months below 2019; Asian markets ×1.95, autumn ×2.0 (checked in pandas). Association, not cause.",
    ("Yen", True), "37 % weaker than 2019; r = +0.74 in 2023–25 but −0.58 in 2015–19 → not a stable link."], 11)

# 8 python
pos, neg = (h.label == "Positive").mean(), (h.label == "Negative").mean()
q = h.groupby("query").compound.mean().sort_values(ascending=False)
s = slide(f"{len(h)} headlines: tone neutral (+{h.compound.mean():.2f}); weak-yen news is the most negative", 8, "5 · PYTHON SENTIMENT ANALYSIS")
pic(s, "page3.png", 0.5, 1.75, 7.3)
text(s, 8.0, 1.8, 4.9, 5, [("Method", True), "Google News RSS, 6 queries × 12 months; headline, date, source, link only", "Relevance filter: must mention Japan",
    "VADER compound −1…+1; ±0.05 thresholds", ("Result", True), f"Positive {pos:.0%} · Neutral {1 - pos - neg:.0%} · Negative {neg:.0%}"]
    + [f"{k}: {v:+.2f}" for k, v in q.items()]
    + [("Limitation", True), "VADER misses tourism context ('record' is not in its dictionary). Manual check of 30: agreement __ %."], 12)

# 9 github
s = slide("Reproducible: .pbip, M, DAX and Python as text in GitHub", 9, "6 · GITHUB AND AI-USE LOG")
text(s, 0.6, 1.8, 6.0, 5, [("Repository", True), "report/ — Power BI Project (.pbip), cache.abf excluded", "powerquery/ · dax/ · python/ · data/ (CSV + original files)",
    "README: question, sources, screenshots, how to open", "Step-by-step commit history", "Insert screenshot of the commit history"], 15)
text(s, 6.9, 1.8, 6.0, 5, [("AI helped", True), "M function for the JNTO sheets, 2019 comparison column, DAX, news script",
    ("AI was wrong — found and fixed", True), "1 Seasonality averaged rows instead of monthly totals", "2 News query too broad → sport headlines → relevance filter",
    "3 VADER misreads tourism headlines → manual check", "4 DAX measure in the wrong table (17 of 18)", "5 Anomaly-chart title not confirmed by the visual",
    "6 Sentiment share ignored the slicer (116 %) → KEEPFILTERS", ("Every total checked against JNTO and FRED", True)], 13)

# 10 conclusions
s = slide("Japan's boom is broad-based: launch Japan tours, avoid the peaks and price in the yen risk", 10, "7 · CONCLUSIONS AND RECOMMENDATIONS")
text(s, 0.6, 1.9, 6.0, 5, [("What the data show", True), "Full recovery and a record: 42.7 M visitors in 2025 (134 % of 2019).",
    "More diverse markets: Korea No. 1, China still 95 % of 2019, USA ×1.9, Europe +59 %.", "Peak months 2024–25: October, December, April; quietest: February.",
    "The yen is 37 % weaker — it moves with visitors since 2023, but this is not proof of a cause.", "Media: neutral tone; overtourism, fees, Japan–China tensions."], 15)
text(s, 6.9, 1.9, 6.0, 5, [("For the tour operator", True), "1 Launch Japan products now — demand is strong and not dependent on one market.",
    "2 Offer off-peak dates and less-visited regions (overtourism).", "3 Price in currency risk and new visa fees / tourist taxes.",
    "4 Follow the plans for direct Kazakhstan–Tokyo flights.", "5 Refresh this dashboard monthly with new JNTO data."], 15)

out = ROOT / "slides" / "Midterm2_Japan_Tourism.pptx"; prs.save(out); print("saved", out)
