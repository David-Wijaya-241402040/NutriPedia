import datetime
import io

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.platypus import Image as RLImage
from engine.helper.charts import make_macro_donut, make_radar_chart, make_top3_comparison, make_ingredient_bar
from database.constants import RANK_EMOJI, CAT_LABELS, MEAL_TYPES
from engine.labels import nutrition_goal_label
from engine.config import ACTIVITY_MULTIPLIERS

GREEN_DEEP  = colors.HexColor("#1a5c3a")
GREEN_MID   = colors.HexColor("#2d8653")
GREEN_LIGHT = colors.HexColor("#4caf7d")
GREEN_PALE  = colors.HexColor("#e8f5ee")
GREEN_MIST  = colors.HexColor("#f4faf7")
AMBER       = colors.HexColor("#e8a045")
CAT_CLR = {
    "carbohydrate": colors.HexColor("#e3f2fd"),
    "protein":      colors.HexColor("#fce4ec"),
    "vegetable":    colors.HexColor("#e8f5e9"),
    "fruit":        colors.HexColor("#fff8e1"),
}

def build_pdf(menus: list, profile: dict, meal_type: str, target_cal: float) -> bytes:
    """Generate a styled PDF report for the TOP 3 menus."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=1.8*cm, rightMargin=1.8*cm,
        topMargin=1.8*cm, bottomMargin=1.8*cm,
    )
    styles = getSampleStyleSheet()
    story  = []

    # ── Styles ──
    title_s = ParagraphStyle("title_s", fontSize=22, textColor=GREEN_DEEP,
                              fontName="Helvetica-Bold", alignment=TA_CENTER, spaceAfter=4)
    sub_s   = ParagraphStyle("sub_s",   fontSize=10, textColor=GREEN_MID,
                              fontName="Helvetica", alignment=TA_CENTER, spaceAfter=2)
    date_s  = ParagraphStyle("date_s",  fontSize=8,  textColor=colors.grey,
                              fontName="Helvetica", alignment=TA_CENTER, spaceAfter=12)
    h2_s    = ParagraphStyle("h2_s",    fontSize=13, textColor=GREEN_DEEP,
                              fontName="Helvetica-Bold", spaceBefore=14, spaceAfter=6)
    h3_s    = ParagraphStyle("h3_s",    fontSize=11, textColor=GREEN_MID,
                              fontName="Helvetica-Bold", spaceBefore=8, spaceAfter=4)
    body_s  = ParagraphStyle("body_s",  fontSize=9,  textColor=colors.HexColor("#1c2b22"),
                              fontName="Helvetica", spaceAfter=3)
    small_s = ParagraphStyle("small_s", fontSize=8,  textColor=colors.grey,
                              fontName="Helvetica-Oblique")
    label_s = ParagraphStyle("label_s", fontSize=8.5, textColor=GREEN_DEEP,
                              fontName="Helvetica-Bold")

    now = datetime.datetime.now()
    date_str = now.strftime("%d-%m-%Y")
    time_str = now.strftime("%H:%M") + " WIB"
    meal_label = MEAL_TYPES[meal_type]["label_id"]

    # ── Header ──
    story.append(Paragraph("🥗 NutriPedia", title_s))
    story.append(Paragraph("Sistem Pakar Optimasi Menu Gizi Seimbang", sub_s))
    story.append(Paragraph(f"Dibuat: {date_str} pukul {time_str}  |  Waktu Makan: {meal_label}", date_s))
    story.append(HRFlowable(width="100%", thickness=2, color=GREEN_MID, spaceAfter=10))

    # ── User Profile Box ──
    goal_id, goal_en = nutrition_goal_label(profile.get("goal","balanced"))
    act_label = ACTIVITY_MULTIPLIERS.get(profile.get("activity","light"),{}).get("label_id","—")
    gender_str = "Laki-laki" if profile.get("gender") == "male" else "Perempuan"
    allergen_str = ", ".join(profile.get("allergens",[])) or "Tidak ada"

    profile_data = [
        [Paragraph("<b>Profil Pengguna</b>", label_s), ""],
        ["Gender / Umur",       f"{gender_str}, {profile.get('age','?')} tahun"],
        ["Berat / Tinggi",      f"{profile.get('weight','?')} kg  /  {profile.get('height','?')} cm"],
        ["Aktivitas",           act_label],
        ["Nutrition Goal",      f"{goal_id}"],
        ["Budget per Makan",    f"Rp {profile.get('budget',0):,}"],
        ["Target Kalori/Makan", f"{target_cal:.0f} kcal  ({meal_label})"],
        ["Alergen",             allergen_str],
    ]
    profile_tbl = Table(profile_data, colWidths=[5*cm, 11*cm])
    profile_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0),(1,0), GREEN_PALE),
        ("SPAN",       (0,0),(1,0)),
        ("FONTNAME",   (0,0),(1,0), "Helvetica-Bold"),
        ("FONTSIZE",   (0,0),(-1,-1), 8.5),
        ("TEXTCOLOR",  (0,0),(0,-1), GREEN_DEEP),
        ("FONTNAME",   (0,1),(0,-1), "Helvetica-Bold"),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [colors.white, GREEN_MIST]),
        ("GRID",       (0,0),(-1,-1), 0.4, colors.HexColor("#d0e8da")),
        ("ROUNDEDCORNERS",[4]),
        ("LEFTPADDING",  (0,0),(-1,-1), 8),
        ("RIGHTPADDING", (0,0),(-1,-1), 8),
        ("TOPPADDING",   (0,0),(-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1), 5),
    ]))
    story.append(profile_tbl)
    story.append(Spacer(1, 10))

    # ── Comparison Chart ──
    if len(menus) >= 2:
        story.append(Paragraph("Perbandingan TOP 3 Menu", h2_s))
        chart_buf = make_top3_comparison(menus, target_cal)
        chart_img = RLImage(chart_buf, width=16*cm, height=7*cm)
        story.append(chart_img)
        story.append(Spacer(1, 6))

    # ── Individual Menus ──
    story.append(HRFlowable(width="100%", thickness=1, color=GREEN_LIGHT, spaceAfter=8))
    story.append(Paragraph("Detail Rekomendasi Menu", h2_s))

    rank_colors = [GREEN_DEEP, GREEN_MID, GREEN_LIGHT]

    for menu in menus:
        rank   = menu["rank"]
        items  = menu["items"]
        nutr   = menu["nutrition"]
        price  = menu["total_price"]
        score  = menu["score"]
        rules  = menu.get("rules_triggered", [])

        rclr = rank_colors[rank - 1]

        # Rank header row
        rank_hdr = Table(
            [[Paragraph(f"{RANK_EMOJI.get(rank,'')} Menu #{rank}  —  Score: {score*100:.0f}%  |  Total: Rp {price:,}", h3_s)]],
            colWidths=[16*cm]
        )
        rank_hdr.setStyle(TableStyle([
            ("BACKGROUND", (0,0),(-1,-1), GREEN_PALE),
            ("LEFTPADDING",  (0,0),(-1,-1), 10),
            ("TOPPADDING",   (0,0),(-1,-1), 6),
            ("BOTTOMPADDING",(0,0),(-1,-1), 6),
            ("ROUNDEDCORNERS",[5]),
        ]))
        story.append(KeepTogether([rank_hdr]))

        # Ingredient table
        ing_header = [
            Paragraph("<b>Bahan</b>",    label_s),
            Paragraph("<b>Kategori</b>", label_s),
            Paragraph("<b>Porsi</b>",    label_s),
            Paragraph("<b>kcal</b>",     label_s),
            Paragraph("<b>Protein</b>",  label_s),
            Paragraph("<b>Serat</b>",    label_s),
            Paragraph("<b>Harga</b>",    label_s),
        ]
        ing_rows = [ing_header]
        for it in items:
            n    = it["nutrition"]
            cat  = it["category"]
            flag = "🇮🇩" if it["origin"] == "indonesia" else "🌏"
            ing_rows.append([
                Paragraph(f"{flag} {it['name_id']}", body_s),
                Paragraph(CAT_LABELS.get(cat, cat), body_s),
                Paragraph(f"{it['gram']}g", body_s),
                Paragraph(f"{n['calories']:.0f}", body_s),
                Paragraph(f"{n['protein']:.1f}g", body_s),
                Paragraph(f"{n['fiber']:.1f}g", body_s),
                Paragraph(f"Rp{it['price_idr']:,}", body_s),
            ])

        ing_tbl = Table(ing_rows, colWidths=[4.5*cm,2*cm,1.6*cm,1.5*cm,1.6*cm,1.5*cm,2.3*cm])
        row_bg = [GREEN_PALE if i % 2 == 0 else colors.white for i in range(len(ing_rows)-1)]
        ing_tbl.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(-1,0), GREEN_MID),
            ("TEXTCOLOR",    (0,0),(-1,0), colors.white),
            ("FONTNAME",     (0,0),(-1,0), "Helvetica-Bold"),
            ("FONTSIZE",     (0,0),(-1,-1), 8),
            ("ROWBACKGROUNDS",(0,1),(-1,-1), [GREEN_MIST, colors.white]),
            ("GRID",         (0,0),(-1,-1), 0.4, colors.HexColor("#d0e8da")),
            ("LEFTPADDING",  (0,0),(-1,-1), 5),
            ("RIGHTPADDING", (0,0),(-1,-1), 5),
            ("TOPPADDING",   (0,0),(-1,-1), 4),
            ("BOTTOMPADDING",(0,0),(-1,-1), 4),
            ("ALIGN",        (2,0),(-1,-1), "CENTER"),
        ]))
        story.append(ing_tbl)
        story.append(Spacer(1, 4))

        # Nutrition summary row
        nutr_data = [[
            Paragraph(f"<b>{nutr['calories']:.0f} kcal</b>", label_s),
            Paragraph(f"Protein: <b>{nutr['protein']:.1f}g</b>", body_s),
            Paragraph(f"Karbo: <b>{nutr['carbs']:.1f}g</b>", body_s),
            Paragraph(f"Lemak: <b>{nutr['fat']:.1f}g</b>", body_s),
            Paragraph(f"Serat: <b>{nutr['fiber']:.1f}g</b>", body_s),
        ]]
        nutr_tbl = Table(nutr_data, colWidths=[3.2*cm, 3.2*cm, 3.2*cm, 3.2*cm, 3.2*cm])
        nutr_tbl.setStyle(TableStyle([
            ("BACKGROUND",  (0,0),(-1,-1), GREEN_PALE),
            ("FONTSIZE",    (0,0),(-1,-1), 8.5),
            ("LEFTPADDING", (0,0),(-1,-1), 8),
            ("TOPPADDING",  (0,0),(-1,-1), 5),
            ("BOTTOMPADDING",(0,0),(-1,-1), 5),
            ("GRID",        (0,0),(-1,-1), 0.4, colors.HexColor("#d0e8da")),
            ("ALIGN",       (0,0),(-1,-1), "CENTER"),
        ]))
        story.append(nutr_tbl)

        # AI Insights
        if rules:
            rules_str = "  |  ".join(rules)
            story.append(Paragraph(f"<i>AI Insights: {rules_str}</i>", small_s))

        # Mini charts (donut + radar side by side)
        donut_buf = make_macro_donut(nutr)
        radar_buf = make_radar_chart(nutr, target_cal, profile.get("goal","balanced"))
        bar_buf   = make_ingredient_bar(items)

        chart_row = Table(
            [[RLImage(donut_buf, width=6.5*cm, height=6.5*cm),
              RLImage(radar_buf, width=6.5*cm, height=6.5*cm),
              ""]],
            colWidths=[7*cm, 7*cm, 2*cm]
        )
        story.append(chart_row)
        story.append(RLImage(bar_buf, width=16*cm, height=2.8*cm))
        story.append(Spacer(1, 10))
        story.append(HRFlowable(width="100%", thickness=0.5, color=GREEN_LIGHT, spaceAfter=6))

    # ── Footer ──
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "Dibuat oleh NutriPedia · Sistem Pakar Gizi Seimbang · "
        "Sumber: TKPI 2019 Kemenkes, Panganku.org, USDA FoodData Central",
        ParagraphStyle("footer", fontSize=7, textColor=colors.grey,
                       alignment=TA_CENTER, fontName="Helvetica-Oblique")
    ))

    doc.build(story)
    buf.seek(0)
    return buf.read()
