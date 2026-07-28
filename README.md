# 🔬 Apex Diagnostics — Healthcare Intelligence & VertiPaq Analytics Platform

![Apex Diagnostics Dashboard](https://img.shields.io/badge/Apex-Diagnostics%20Dashboard-06b6d4?style=for-the-badge&logo=analytics)
![Version](https://img.shields.io/badge/Version-2.0.0-8b5cf6?style=for-the-badge)
![Tech Stack](https://img.shields.io/badge/Stack-HTML5%20%7C%20CSS3%20%7C%20JS%20%7C%20Chart.js%20%7C%20Python-10b981?style=for-the-badge)

An enterprise-grade **Healthcare Analytics & Business Intelligence Dashboard Platform** designed to model VertiPaq DAX tabular structures, tracking revenue, operational turnaround times (TAT), sample rejections, customer demographics, inventory consumption, and quality feedback across regional lab branches.

---

## 🌟 Key Features

### 1. 📊 Executive Overview Dashboard
- **5 Core KPI Cards**: Live dynamic tracking of **Total Revenue** (`₹56,36,773`), **Total Profit** (`₹25,97,670`), **Tests Completed** (`5,000`), **Active Customers** (`997`), and **Average Rating** (`4.2 ★`).
- **Revenue Trend by Month**: Multi-line chart comparing channel volume (`App`, `Walk-in`, `B2B`, `Partner`) with sleek custom pill legends.
- **Revenue by State & City**: Column chart analyzing performance across 12 tier-1 & tier-2 lab cities (`Hyderabad`, `Mysuru`, `Coimbatore`, `Bengaluru`, `Chennai`, `Noida`, `Gurugram`, `New Delhi`, `Pune`, `Mumbai`, `Nashik`, `Nagpur`).
- **Revenue & Profit by Test Name**: Clustered column chart detailing revenue vs. profit per medical test.

### 2. ⚙️ Operational Performance Page
- Turnaround time (TAT) benchmark monitoring against standard 12-hour targets.
- Phlebotomist scatter matrix correlating delay rates vs. sample redraw/rejection percentages.
- Rejection rates breakdown by test category.

### 3. 💰 Financial & Profitability Analysis
- Detailed breakdown of revenue, direct test costs, net profit margins, promotional discounts, and patient refunds.
- Monthly profit margin trends and profitability ratios by diagnostic test type.

### 4. 👥 Customer Demographics & Matrix Pivot
- Age group breakdown (18-25, 26-40, 41-60, 60+) and gender distribution analysis.
- Live Customer Matrix Pivot table ranking top patients by volume, revenue, and channel preference.

### 5. ⭐ Quality & Feedback Analytics
- Customer satisfaction tracking, positive/negative sentiment breakdown, and refund log by lab branch.
- Complaint log identification for lab service quality improvements.

### 6. 📦 Inventory & Channel Logistics
- Reagent consumption monitoring, stock level burn rates, and days-remaining warnings.
- Stacked channel volume distribution across diagnostic tests.

### 7. 🔍 Data Explorer & Live Search
- Multi-table interactive paginated data grid covering `Fact_Transactions`, `Dim_Customers`, `Dim_Labs`, `Dim_Phlebotomists`, `Fact_Feedback`, and `Fact_Inventory`.
- Instant search filter and paginated grid controls.

### 8. 🤖 AI Executive Insights & CSV Exporter
- VertiPaq AI Executive story generator highlighting operational warnings, stock risks, and revenue anomalies.
- One-click CSV export of active filtered transaction data.

---

## 🛠️ Technology Stack

- **Frontend Core**: Vanilla HTML5, CSS3 (Modern Dark Glassmorphism, CSS Custom Properties, HSL color tokens)
- **Charts & Data Visualization**: Chart.js 4.x
- **Icons & Typography**: Google Fonts (`Outfit`, `JetBrains Mono`), FontAwesome 6.4
- **Backend & Data Processing**: Python 3.x, Streamlit (`app.py`), JSON Data Engine (`data/data.json`)
- **Version Control**: Git & GitHub

---

## 📁 Repository Structure

```text
Apex-Diagnostics-Analytics-Dashboard/
│
├── data/
│   └── data.json                  # 5,000 transaction records & dimension tables
│
├── index.html                     # Main interactive web application UI
├── styles.css                     # Dark glassmorphism & responsive CSS styling
├── app.js                         # Core JavaScript state engine, DAX slicers & Chart.js logic
├── app.py                         # Streamlit Python analytical web application
├── generate_data.py               # Data generation script for VertiPaq tabular model
├── verify_project.py              # Automated data integrity & file system validator
├── .gitignore                     # Clean Git tracking configuration
└── README.md                      # Complete project documentation
```

---

## 🚀 Quick Start Guide

### Option 1: Web Dashboard (HTML/JS)
Simply open `index.html` in any web browser, or serve it via Python:

```bash
python -m http.server 8080
```
Then navigate to: **`http://localhost:8080`**

### Option 2: Streamlit Python App (`app.py`)
Run the Streamlit application using Python:

```bash
pip install streamlit pandas plotly
streamlit run app.py
```

---

## 🎯 How to Push to GitHub

To publish this project to your GitHub repository, run the following commands in your terminal:

```bash
git add .
git commit -m "feat: complete Apex Diagnostics dashboard UI with VertiPaq analytics engine"
git push origin main
```

---

*Built with ❤️ for Data Analysts & BI Professionals.*