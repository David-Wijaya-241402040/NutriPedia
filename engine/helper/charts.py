import io
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import streamlit as st

PALETTE = {
    "carbohydrate": "#4a9eff",
    "protein":      "#ff6b8a",
    "vegetable":    "#4caf7d",
    "fruit":        "#ffb347",
}
GREEN_PALETTE = ["#1a5c3a","#2d8653","#4caf7d","#7dd4a8","#a8e6c3","#d0f0e0"]

def make_macro_donut(nutrition: dict) -> io.BytesIO:
    """Donut chart for macros (protein / carbs / fat / fiber calories)."""
    labels = ["Protein","Karbohidrat","Lemak","Serat"]
    # Convert to calories for proportion
    vals = [
        nutrition["protein"] * 4,
        nutrition["carbs"]   * 4,
        nutrition["fat"]     * 9,
        nutrition["fiber"]   * 2,
    ]
    vals = [max(0, v) for v in vals]
    if sum(vals) == 0:
        vals = [1, 1, 1, 1]
    clrs = ["#ff6b8a","#4a9eff","#ffb347","#4caf7d"]

    fig, ax = plt.subplots(figsize=(3.2, 3.2), facecolor="none")
    wedges, _ = ax.pie(
        vals, colors=clrs, startangle=90,
        wedgeprops=dict(width=0.55, edgecolor="white", linewidth=2),
    )
    total_cal = nutrition["calories"]
    ax.text(0, 0, f"{total_cal:.0f}\nkcal",
            ha="center", va="center",
            fontsize=9, fontweight="bold", color="#1a5c3a")
    patches = [mpatches.Patch(color=clrs[i], label=f"{labels[i]} {vals[i]:.0f} kcal") for i in range(4)]
    ax.legend(handles=patches, loc="lower center", bbox_to_anchor=(0.5, -0.28),
              ncol=2, fontsize=6.5, frameon=False)
    ax.set_title("Distribusi Makro", fontsize=8, color="#1a5c3a", pad=4, fontweight="600")
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=130, bbox_inches="tight", transparent=True)
    plt.close(fig)
    buf.seek(0)
    return buf

def make_ingredient_bar(items: list) -> io.BytesIO:
    """Horizontal stacked bar showing calorie contribution per ingredient."""
    names  = [it["name_id"] for it in items]
    cals   = [it["nutrition"]["calories"] for it in items]
    cats   = [it["category"] for it in items]
    clrs   = [PALETTE.get(c, "#aaa") for c in cats]
    total  = sum(cals) or 1

    fig, ax = plt.subplots(figsize=(5, 1.6), facecolor="none")
    left = 0
    for i, (n, c, cl) in enumerate(zip(names, cals, clrs)):
        pct = c / total * 100
        ax.barh(0, pct, left=left, color=cl, edgecolor="white", linewidth=1.5, height=0.55)
        if pct > 8:
            ax.text(left + pct / 2, 0, f"{n}\n{c:.0f}kcal",
                    ha="center", va="center", fontsize=5.5,
                    color="white", fontweight="600")
        left += pct

    ax.set_xlim(0, 100)
    ax.axis("off")
    ax.set_title("Kontribusi Kalori per Bahan", fontsize=8, color="#1a5c3a", pad=3, fontweight="600")
    plt.tight_layout(pad=0.3)
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=130, bbox_inches="tight", transparent=True)
    plt.close(fig)
    buf.seek(0)
    return buf

def make_radar_chart(nutrition: dict, target_cal: float, goal: str) -> io.BytesIO:
    """Radar / spider chart — how well this menu hits various nutrition dimensions."""
    labels   = ["Kalori", "Protein", "Serat", "Keterjangkauan", "Karbo"]
    budget   = st.session_state.user_profile.get("budget", 30000)
    price    = nutrition.get("price", budget)

    scores = [
        min(nutrition["calories"] / max(target_cal, 1), 1.4),
        min(nutrition["protein"]  / 50, 1.0),
        min(nutrition["fiber"]    / 15, 1.0),
        max(0, 1 - (price - 5000) / max(budget - 5000, 1)),
        min(nutrition["carbs"]    / 80, 1.0),
    ]
    scores = [min(s, 1.0) for s in scores]

    N    = len(labels)
    angles = [n / float(N) * 2 * math.pi for n in range(N)]
    angles += angles[:1]
    scores_plot = scores + scores[:1]

    fig, ax = plt.subplots(figsize=(3, 3), subplot_kw=dict(polar=True), facecolor="none")
    ax.set_facecolor("none")
    ax.plot(angles, scores_plot, color="#2d8653", linewidth=2)
    ax.fill(angles, scores_plot, color="#4caf7d", alpha=0.3)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, size=6.5, color="#1a5c3a")
    ax.set_yticks([0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["25%","50%","75%","100%"], size=5, color="#aaa")
    ax.tick_params(pad=4)
    ax.spines["polar"].set_color("#d0e8da")
    ax.grid(color="#d0e8da", linewidth=0.7)
    ax.set_title("Skor Nutrisi", fontsize=8, color="#1a5c3a", pad=10, fontweight="600")
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=130, bbox_inches="tight", transparent=True)
    plt.close(fig)
    buf.seek(0)
    return buf

def make_top3_comparison(menus: list, target_cal: float) -> io.BytesIO:
    """Grouped bar chart comparing TOP 3 menus across key nutrients."""
    labels   = ["Kalori", "Protein (g)", "Serat (g)", "Karbo (g)", "Harga (Rp/1k)"]
    menu_labels = [f"#{m['rank']}" for m in menus]
    data = []
    for m in menus:
        n = m["nutrition"]
        data.append([
            n["calories"],
            n["protein"],
            n["fiber"],
            n["carbs"],
            m["total_price"] / 1000,
        ])

    x   = np.arange(len(labels))
    w   = 0.22
    fig, ax = plt.subplots(figsize=(7, 3.5), facecolor="none")
    ax.set_facecolor("#f4faf7")
    clrs = ["#2d8653","#4a9eff","#ffb347"]

    for i, (d, ml, cl) in enumerate(zip(data, menu_labels, clrs)):
        bars = ax.bar(x + i * w, d, w, label=ml, color=cl, alpha=0.88,
                      edgecolor="white", linewidth=0.8)
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, h + 0.5, f"{h:.0f}",
                    ha="center", va="bottom", fontsize=5.5, color="#333")

    ax.set_xticks(x + w)
    ax.set_xticklabels(labels, fontsize=8)
    ax.legend(fontsize=8, frameon=False)
    ax.set_title("Perbandingan TOP 3 Menu", fontsize=10, color="#1a5c3a", pad=6, fontweight="600")
    ax.spines[["top","right"]].set_visible(False)
    ax.spines[["left","bottom"]].set_color("#d0e8da")
    ax.tick_params(colors="#555")
    ax.yaxis.grid(True, color="#d0e8da", linewidth=0.6)
    ax.set_axisbelow(True)
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=130, bbox_inches="tight", transparent=True)
    plt.close(fig)
    buf.seek(0)
    return buf
