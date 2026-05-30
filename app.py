import streamlit as st
import sys, os, io, json, datetime, math
sys.path.insert(0, os.path.dirname(__file__))
from database.allergens import ALLERGEN_DISPLAY, ALLERGEN_OPTIONS
from engine.config import ACTIVITY_MULTIPLIERS
from engine.knowledge_base import CARBOHYDRATES
from engine.orchestrator import NutriPediaEngine
from engine.nutrition_calc import calculate_bmr, calculate_tdee, get_meal_calories
from engine.algorithm.kbr_penalty import KBRDynamicPenalty
from engine.labels import nutrition_goal_label, score_label
from engine.algorithm.hso_optimizer import compute_scaled_nutrition
from engine.helper.charts import make_macro_donut, make_radar_chart, make_ingredient_bar, make_top3_comparison
from database.constants import RANK_EMOJI, CAT_LABELS, HISTORY_FILE, MEAL_TYPES
from engine.helper.pdf_export import build_pdf
from engine.helper.save_history import save_pick_to_file, load_history_file
from engine.helper.session import init_session_state

def load_css(file_name):
    with open(file_name, "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def load_welcome_html(file_name):
    with open(file_name, "r", encoding="utf-8") as f:
        st.markdown(f.read(), unsafe_allow_html=True)

def load_hero_banner_html(file_name):
    with open(file_name, "r", encoding="utf-8") as f:
        st.markdown(f.read(), unsafe_allow_html=True)


st.set_page_config(
    page_title="NutriPedia",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_css("style.css")
init_session_state()

with st.sidebar:
    st.markdown("""
    <div style='text-align:center;padding:0.5rem 0 1.2rem;'>
        <div style='font-size:2.8rem;'>🥗</div>
        <div style='font-family:"DM Serif Display",serif;font-size:1.6rem;color:white;'>NutriPedia</div>
        <div style='font-size:0.78rem;color:#a8d8b9;margin-top:2px;'>Smart Nutrition · Gizi Cerdas</div>
    </div>""", unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("### 👤 Biodata / Your Info")
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        gender = st.selectbox("Gender", ["Laki-laki 👨","Perempuan 👩"])
    with col_g2:
        age = st.number_input("Umur", min_value=10, max_value=90, value=23)

    col_w, col_h = st.columns(2)
    with col_w:
        weight = st.number_input("Berat (kg)", min_value=30.0, max_value=200.0, value=65.0, step=0.5)
    with col_h:
        height = st.number_input("Tinggi (cm)", min_value=100.0, max_value=250.0, value=170.0, step=0.5)

    activity = st.selectbox(
        "Tingkat Aktivitas",
        options=list(ACTIVITY_MULTIPLIERS.keys()),
        format_func=lambda x: ACTIVITY_MULTIPLIERS[x]["label_id"],
        index=1,
    )

    st.markdown("---")
    st.markdown("### 🍽️ Waktu Makan / Meal Type")
    meal_type = st.selectbox(
        "Pilih waktu makan",
        options=list(MEAL_TYPES.keys()),
        format_func=lambda x: MEAL_TYPES[x]["label_id"],
        index=1,
    )

    st.markdown("---")
    st.markdown("### 🎯 Nutrition Goal")
    goal_map = {
        "high_protein":"🥩 Tinggi Protein",
        "high_fiber":  "🌾 Tinggi Serat",
        "high_carb":   "🍚 Tinggi Karbohidrat",
        "balanced":    "⚖️ Seimbang",
    }
    nutrition_goal = st.selectbox("Target Nutrisi", options=list(goal_map.keys()),
                                  format_func=lambda x: goal_map[x])

    st.markdown("---")
    st.markdown("### 💰 Budget per Makan")
    budget = st.slider("Budget (Rp)", min_value=10000, max_value=100000, value=25000, step=1000, format="Rp%d")

    st.markdown("---")
    st.markdown("### 🍚 Pilihan Karbohidrat")
    carb_options = {"": "🎲 Surprise me!"}
    carb_options.update({k: f"{v['name_id']}" for k, v in CARBOHYDRATES.items()})
    preferred_carb_sel = st.selectbox("Karbohidrat yang diinginkan",
                                      options=list(carb_options.keys()),
                                      format_func=lambda x: carb_options[x])
    preferred_carb = preferred_carb_sel if preferred_carb_sel else None

    st.markdown("---")
    st.markdown("### 🚫 Alergen")
    user_allergens = st.multiselect(
        "Pilih alergen kamu:",
        options=ALLERGEN_OPTIONS,
        format_func=lambda x: ALLERGEN_DISPLAY.get(x, x),
    )

    st.markdown("---")
    st.markdown("### 🥦 Pelengkap")
    include_veg   = st.checkbox("Sertakan Sayuran", value=True)
    include_fruit = st.checkbox("Sertakan Buah",    value=False)

    st.markdown("---")
    generate_btn = st.button("🔍 Cari Menu Terbaik!", use_container_width=True)

load_hero_banner_html("html/hero-banner.html")


# ─────────────────────────────────────────────────────────────
#  TDEE CALCULATION & PROFILE SUMMARY
# ─────────────────────────────────────────────────────────────
gender_key = "male" if "Laki" in gender else "female"
bmr      = calculate_bmr(weight, height, age, gender_key)
tdee     = calculate_tdee(bmr, activity)
meal_pct = MEAL_TYPES[meal_type]["pct"]
meal_cal = tdee * meal_pct
bmi      = weight / ((height / 100) ** 2)
bmi_cat  = "Underweight" if bmi < 18.5 else ("Normal" if bmi < 25 else ("Overweight" if bmi < 30 else "Obese"))
goal_id, goal_en = nutrition_goal_label(nutrition_goal)


# ─────────────────────────────────────────────────────────────
#  GENERATE MENUS
# ─────────────────────────────────────────────────────────────
if generate_btn:
    with st.spinner("🔬 Menganalisis kombinasi menu terbaik..."):
        engine = NutriPediaEngine(kbr=st.session_state.kbr)
        menus  = engine.generate_menus(
            target_calories=meal_cal,
            nutrition_goal=nutrition_goal,
            budget_idr=budget,
            user_allergens=user_allergens,
            preferred_carb=preferred_carb,
            include_vegetable=include_veg,
            include_fruit=include_fruit,
            n_candidates=500,
        )
        st.session_state.menus        = menus
        st.session_state.meal_cal     = meal_cal
        st.session_state.meal_type    = meal_type
        st.session_state.user_profile = {
            "gender": gender_key, "age": age,
            "weight": weight, "height": height,
            "activity": activity, "goal": nutrition_goal,
            "budget": budget, "meal_cal": meal_cal,
            "allergens": user_allergens,
        }


# ─────────────────────────────────────────────────────────────
#  DISPLAY RESULTS & ANALYSIS
# ─────────────────────────────────────────────────────────────
if st.session_state.menus or generate_btn:
    c1,c2,c3,c4,c5,c6 = st.columns(6)
    with c1:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{bmr:.0f}</div><div class="metric-label">BMR</div><div class="metric-sub">kcal/hari</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{tdee:.0f}</div><div class="metric-label">TDEE</div><div class="metric-sub">kcal/hari</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{meal_cal:.0f}</div><div class="metric-label">Target/Meal</div><div class="metric-sub">{MEAL_TYPES[meal_type]["label_en"]} {int(meal_pct*100)}%</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{bmi:.1f}</div><div class="metric-label">BMI</div><div class="metric-sub">{bmi_cat}</div></div>', unsafe_allow_html=True)
    with c5:
        st.markdown(f'<div class="metric-card"><div class="metric-value" style="font-size:1.1rem;">{goal_id}</div><div class="metric-label">Goal</div><div class="metric-sub">{goal_en}</div></div>', unsafe_allow_html=True)
    with c6:
        st.markdown(f'<div class="metric-card"><div class="metric-value" style="font-size:1.3rem;">Rp{budget//1000}k</div><div class="metric-label">Budget</div><div class="metric-sub">per makan</div></div>', unsafe_allow_html=True)

    st.markdown("<hr class='fresh-divider'>", unsafe_allow_html=True)

if st.session_state.menus:
    menus        = st.session_state.menus
    saved_cal    = st.session_state.meal_cal
    saved_type   = st.session_state.get("meal_type", "lunch")
    saved_profile= st.session_state.user_profile

    # ── TABS ──
    tab_menus, tab_compare, tab_history = st.tabs([
        "🍽️ Rekomendasi Menu",
        "📊 Perbandingan & Analisis",
        "📋 Riwayat & Export",
    ])

    # ═══════════════════════════════════
    #  TAB 1 — MENU CARDS
    # ═══════════════════════════════════
    with tab_menus:
        st.markdown(f"### TOP 3 Menu · {MEAL_TYPES[saved_type]['label_id']} · Target **{saved_cal:.0f} kcal**")

        for menu in menus:
            rank    = menu["rank"]
            score   = menu["score"]
            nutr    = menu["nutrition"]
            items   = menu["items"]
            price   = menu["total_price"]
            rules   = menu.get("rules_triggered", [])

            st.markdown(f"""
            <div class="menu-card">
              <div style="margin-bottom:0.7rem;">
                <span class="rank-badge">{rank}</span>
                <span class="menu-title">{RANK_EMOJI.get(rank,'')} Menu Pilihan #{rank}</span>
                <span class="score-pill">{score_label(score)} · {score*100:.0f}%</span>
                <span class="score-pill amber-pill">Rp {price:,}</span>
              </div>
            """, unsafe_allow_html=True)

            st.markdown('<div style="font-size:0.82rem;color:#6b8a76;font-weight:600;letter-spacing:0.4px;text-transform:uppercase;margin-bottom:4px;">Bahan / Ingredients</div>', unsafe_allow_html=True)
            for it in items:
                cat    = it["category"]
                flag   = "🇮🇩" if it["origin"]=="indonesia" else "🌏"
                n      = it["nutrition"]
                st.markdown(f"""
                <div class="ingredient-row">
                  <span class="cat-badge cat-{cat}">{CAT_LABELS.get(cat,cat)}</span>
                  <span style="flex:1;font-weight:500;">{flag} {it['name_id']}</span>
                  <span style="color:#6b8a76;font-size:0.82rem;">{it['name_en']}</span>
                  <span style="color:#3d5446;font-weight:600;min-width:55px;text-align:right;">{it['gram']}g</span>
                  <span style="color:#8a8a8a;font-size:0.78rem;min-width:65px;text-align:right;">{n['calories']:.0f} kcal</span>
                  <span style="color:#2d8653;font-size:0.78rem;min-width:60px;text-align:right;">Rp {it['price_idr']:,}</span>
                </div>""", unsafe_allow_html=True)

            st.markdown(f"""
            <div class="nut-grid" style="margin-top:0.8rem;">
              <div class="nut-cell"><div class="nut-val">{nutr['calories']:.0f}</div><div class="nut-lbl">kcal</div></div>
              <div class="nut-cell"><div class="nut-val">{nutr['protein']:.1f}g</div><div class="nut-lbl">Protein</div></div>
              <div class="nut-cell"><div class="nut-val">{nutr['carbs']:.1f}g</div><div class="nut-lbl">Karbo</div></div>
              <div class="nut-cell"><div class="nut-val">{nutr['fat']:.1f}g</div><div class="nut-lbl">Lemak</div></div>
              <div class="nut-cell"><div class="nut-val">{nutr['fiber']:.1f}g</div><div class="nut-lbl">Serat</div></div>
            </div>""", unsafe_allow_html=True)

            if rules:
                rules_html = "".join(f'<span class="rule-badge">{r}</span>' for r in rules)
                st.markdown(f'<div style="margin-top:0.6rem;"><span style="font-size:0.74rem;color:#6b8a76;font-weight:600;text-transform:uppercase;letter-spacing:0.4px;margin-right:6px;">AI Insights:</span>{rules_html}</div>', unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

            # Charts per menu
            with st.expander(f"📊 Lihat Chart Detail Menu #{rank}"):
                ch1, ch2, ch3 = st.columns(3)
                with ch1:
                    donut = make_macro_donut(nutr)
                    st.image(donut, use_container_width=True)
                with ch2:
                    radar = make_radar_chart(nutr, saved_cal, saved_profile.get("goal","balanced"))
                    st.image(radar, use_container_width=True)
                with ch3:
                    bar_c = make_ingredient_bar(items)
                    st.image(bar_c, use_container_width=True)

            # Pick button
            btn_col, _ = st.columns([1, 3])
            with btn_col:
                pick_key = f"pick_{rank}_{st.session_state.pick_count}"
                if st.button(f"✅ Pick This Menu! (#{rank})", key=pick_key, use_container_width=True):
                    combo_keys = menu["combo_keys"]
                    st.session_state.kbr.mark_picked(combo_keys)
                    st.session_state.kbr.tick_round()
                    st.session_state.pick_count += 1

                    menu_names = [f"{it['name_id']} ({it['gram']}g)" for it in items]
                    entry = {
                        "round":     st.session_state.pick_count,
                        "menu":      menu_names,
                        "nutrition": nutr,
                        "price":     price,
                        "meal_type": saved_type,
                    }
                    st.session_state.picked_history.append(entry)
                    save_pick_to_file(entry)

                    st.success(f"🎉 Menu #{rank} dipilih & disimpan ke riwayat! Menu ini tidak muncul lagi selama 5 round.")
                    st.balloons()
            st.markdown("---")

    # ═══════════════════════════════════
    #  TAB 2 — COMPARISON CHARTS
    # ═══════════════════════════════════
    with tab_compare:
        st.markdown("### 📊 Perbandingan TOP 3 Menu")
        compare_buf = make_top3_comparison(menus, saved_cal)
        st.image(compare_buf, use_container_width=True)

        st.markdown("---")
        st.markdown("### 🕸️ Radar Nutrisi — Semua Menu")
        radar_cols = st.columns(len(menus))
        for i, menu in enumerate(menus):
            with radar_cols[i]:
                st.markdown(f"**{RANK_EMOJI.get(menu['rank'],'')} Menu #{menu['rank']}**")
                rbuf = make_radar_chart(menu["nutrition"], saved_cal, saved_profile.get("goal","balanced"))
                st.image(rbuf, use_container_width=True)

        st.markdown("---")
        st.markdown("### 🍩 Distribusi Makro — Semua Menu")
        donut_cols = st.columns(len(menus))
        for i, menu in enumerate(menus):
            with donut_cols[i]:
                st.markdown(f"**{RANK_EMOJI.get(menu['rank'],'')} Menu #{menu['rank']}**")
                dbuf = make_macro_donut(menu["nutrition"])
                st.image(dbuf, use_container_width=True)

        st.markdown("---")
        st.markdown("### 📈 Kontribusi Kalori per Bahan")
        for menu in menus:
            st.markdown(f"**{RANK_EMOJI.get(menu['rank'],'')} Menu #{menu['rank']}**")
            bbuf = make_ingredient_bar(menu["items"])
            st.image(bbuf, use_container_width=True)

    # ═══════════════════════════════════
    #  TAB 3 — HISTORY & EXPORT
    # ═══════════════════════════════════
    with tab_history:
        st.markdown("### 📋 Riwayat Pilihan Kamu")

        # ── Export PDF ──
        st.markdown("#### 📄 Export Rekomendasi ke PDF")
        if st.button("⬇️ Generate & Download PDF Rekomendasi", use_container_width=False):
            with st.spinner("Membuat PDF..."):
                pdf_bytes = build_pdf(menus, saved_profile, saved_type, saved_cal)
            now_str = datetime.datetime.now().strftime("%Y%m%d_%H%M")
            st.download_button(
                label="📥 Download PDF Sekarang",
                data=pdf_bytes,
                file_name=f"NutriPedia_Rekomendasi_{now_str}.pdf",
                mime="application/pdf",
                use_container_width=False,
            )

        st.markdown("---")

        # ── Download history .txt ──
        st.markdown("#### 📝 File Riwayat (TXT)")
        hist_content = load_history_file()
        if hist_content:
            st.download_button(
                label="⬇️ Download Riwayat Pilihan (.txt)",
                data=hist_content,
                file_name=f"NutriPedia_Riwayat.txt",
                mime="text/plain",
            )
            with st.expander("👁️ Lihat isi file riwayat"):
                st.code(hist_content, language=None)
        else:
            st.info("Belum ada riwayat. Pilih menu dengan tombol 'Pick This Menu!' untuk menyimpan ke riwayat.")

        # ── Session history ──
        if st.session_state.picked_history:
            st.markdown("---")
            st.markdown("#### 🗂️ Riwayat Sesi Ini")
            for h in reversed(st.session_state.picked_history):
                meal_lbl = MEAL_TYPES.get(h.get("meal_type","lunch"),{}).get("label_id","")
                st.markdown(f"**Round {h['round']}** &nbsp;·&nbsp; {meal_lbl}")
                st.markdown("  \n".join(f"- {n}" for n in h["menu"]))
                c1,c2,c3,c4,c5 = st.columns(5)
                c1.metric("kcal",    f"{h['nutrition']['calories']:.0f}")
                c2.metric("Protein", f"{h['nutrition']['protein']:.1f}g")
                c3.metric("Karbo",   f"{h['nutrition']['carbs']:.1f}g")
                c4.metric("Serat",   f"{h['nutrition']['fiber']:.1f}g")
                c5.metric("Harga",   f"Rp {h['price']:,}")
                st.markdown("---")

elif not st.session_state.menus:
    load_welcome_html("html/welcome.html")
