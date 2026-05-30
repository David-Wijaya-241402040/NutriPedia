# 🥗 NutriPedia

> Sistem Pakar Optimasi Menu Gizi Seimbang Berbasis Web

NutriPedia adalah aplikasi sistem pakar berbasis web yang membantu pengguna memperoleh rekomendasi menu makanan harian yang dipersonalisasi berdasarkan kebutuhan gizi, budget, preferensi makanan, dan riwayat alergi. Sistem memanfaatkan pendekatan **Knowledge-Based Reasoning (KBR)** dan **Constraint Satisfaction Problem (CSP)** untuk menghasilkan kombinasi menu yang optimal.

## ✨ Features

- **Automatic Nutrition Calculator**

  Menghitung kebutuhan energi harian (BMR & TDEE) berdasarkan profil dan tingkat aktivitas pengguna.

- **Knowledge-Based Recommendation Engine**

  Memberikan rekomendasi menu menggunakan pendekatan Knowledge-Based Reasoning (KBR).

- **Constraint Satisfaction Problem (CSP)**

  Menyaring kombinasi menu agar sesuai dengan target kalori dan budget harian.

- **Dynamic Penalty System**

  Mengurangi kemungkinan munculnya menu yang sama pada rekomendasi berikutnya.

- **Allergen Filtering**

  Menyaring bahan makanan berdasarkan riwayat alergi pengguna.

- **Interactive Visualization**
  - Top 3 Menu Comparison
  - Donut Chart Distribusi Makronutrien
  - Radar Chart Kesesuaian Target Gizi
  - Bar Chart Kontribusi Kalori

- **PDF Export**

  Mengekspor hasil rekomendasi ke dalam dokumen PDF.

## 🛠️ Tech Stack

- Python 3.14+
- Streamlit
- Plotly
- Matplotlib
- ReportLab

## 📂 Project Structure

```text
NutriPedia/
├── app.py
├── style.css
├── requirements.txt
├── html/
│   ├── hero-banner.html
│   └── welcome.html
├── database/
│   ├── allergens.py
│   ├── carbohydrates.json
│   ├── constants.py
│   ├── fruits.json
│   ├── proteins.json
│   └── vegetables.json
└── engine/
    ├── config.py
    ├── labels.py
    ├── nutrition_calc.py
    ├── orchestrator.py
    ├── knowledge_base.py
    ├── utils.py
    ├── algorithm/
    │   ├── csp_filter.py
    │   ├── diversity.py
    │   ├── hso_optimizer.py
    │   ├── kbr_penalty.py
    │   └── maut_scoring.py
    └── helper/
        ├── charts.py
        ├── pdf_export.py
        ├── save_history.py
        └── session.py
```

## 🚀 Getting Started

### 1. Clone Repository

```bash
git clone <repository-url>
cd NutriPedia
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Application

```bash
streamlit run app.py
```

## 🧠 Methods

- Knowledge-Based Reasoning (KBR)
- Constraint Satisfaction Problem (CSP)
- Dynamic Penalty Mechanism

## 📚 Knowledge Sources

- TKPI 2019 (Tabel Komposisi Pangan Indonesia)
- Panganku.org
- USDA FoodData Central

## 📄 License

This project was developed for academic purposes as part of a Final Semester Project
