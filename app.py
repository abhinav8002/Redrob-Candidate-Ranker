"""
Redrob Candidate Ranker — Interactive Dashboard
=================================================
A Streamlit dashboard that lets judges explore ranking results, run the
live ranker on sample data, and understand the methodology.

Deployed as the competition's required sandbox_link.
"""
import streamlit as st
import pandas as pd
import csv
import json
import html as html_mod
import io
import os
import time
import math
from pathlib import Path

# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Redrob Candidate Ranker",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS — dark glassmorphism with premium feel
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* Root variables */
:root {
    --bg-primary: #0E1117;
    --bg-card: rgba(26, 29, 41, 0.7);
    --bg-glass: rgba(255, 255, 255, 0.03);
    --border-glass: rgba(255, 255, 255, 0.08);
    --accent: #6C63FF;
    --accent-glow: rgba(108, 99, 255, 0.25);
    --success: #00D68F;
    --warning: #FFAA00;
    --danger: #FF6B6B;
    --text-primary: #FAFAFA;
    --text-secondary: #8B8D97;
}

/* Global font */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

/* Hide default streamlit elements */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Main container padding */
.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 1rem !important;
    max-width: 1400px;
}

/* Glass card */
.glass-card {
    background: var(--bg-card);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--border-glass);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: all 0.3s ease;
}
.glass-card:hover {
    border-color: rgba(108, 99, 255, 0.3);
    box-shadow: 0 8px 32px rgba(108, 99, 255, 0.1);
}

/* Metric cards */
.metric-card {
    background: linear-gradient(135deg, rgba(26, 29, 41, 0.8), rgba(26, 29, 41, 0.5));
    backdrop-filter: blur(20px);
    border: 1px solid var(--border-glass);
    border-radius: 16px;
    padding: 1.25rem 1.5rem;
    text-align: center;
    transition: all 0.3s ease;
}
.metric-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px var(--accent-glow);
}
.metric-value {
    font-size: 2.2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #6C63FF, #B06CFF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.2;
}
.metric-label {
    font-size: 0.82rem;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-top: 0.35rem;
    font-weight: 500;
}

/* Success metric */
.metric-success .metric-value {
    background: linear-gradient(135deg, #00D68F, #00FFB2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

/* Warning metric */
.metric-warning .metric-value {
    background: linear-gradient(135deg, #FFAA00, #FFD700);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

/* Hero section */
.hero {
    text-align: center;
    padding: 2rem 0 1.5rem;
}
.hero h1 {
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #FFFFFF, #B0B3C5);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.5rem;
}
.hero-subtitle {
    font-size: 1.1rem;
    color: var(--text-secondary);
    max-width: 700px;
    margin: 0 auto;
    line-height: 1.6;
}

/* Badge */
.badge {
    display: inline-block;
    padding: 0.25rem 0.75rem;
    border-radius: 50px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.05em;
}
.badge-accent {
    background: var(--accent-glow);
    color: #B0A3FF;
    border: 1px solid rgba(108, 99, 255, 0.3);
}
.badge-success {
    background: rgba(0, 214, 143, 0.15);
    color: #00D68F;
    border: 1px solid rgba(0, 214, 143, 0.3);
}
.badge-warning {
    background: rgba(255, 170, 0, 0.15);
    color: #FFAA00;
    border: 1px solid rgba(255, 170, 0, 0.3);
}

/* Score bar */
.score-bar-bg {
    background: rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    height: 10px;
    width: 100%;
    overflow: hidden;
}
.score-bar-fill {
    height: 100%;
    border-radius: 8px;
    transition: width 0.6s ease;
}

/* Table styling */
.stDataFrame {
    border-radius: 12px;
    overflow: hidden;
}

/* Tab styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    padding: 10px 20px;
    font-weight: 600;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: rgba(14, 17, 23, 0.95);
    backdrop-filter: blur(20px);
    border-right: 1px solid var(--border-glass);
}

/* Expander */
.streamlit-expanderHeader {
    font-weight: 600 !important;
    font-size: 0.95rem !important;
}

/* Divider */
.section-divider {
    border: none;
    border-top: 1px solid var(--border-glass);
    margin: 2rem 0;
}

/* Candidate card */
.candidate-card {
    background: linear-gradient(135deg, rgba(26, 29, 41, 0.9), rgba(26, 29, 41, 0.5));
    border: 1px solid var(--border-glass);
    border-radius: 14px;
    padding: 1.25rem;
    margin-bottom: 0.75rem;
    transition: all 0.3s ease;
    overflow: hidden;
    word-wrap: break-word;
}
.candidate-card:hover {
    border-color: rgba(108, 99, 255, 0.4);
    box-shadow: 0 4px 20px rgba(108, 99, 255, 0.1);
}
.candidate-rank {
    font-size: 1.5rem;
    font-weight: 800;
    background: linear-gradient(135deg, #6C63FF, #B06CFF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    flex-shrink: 0;
}
.candidate-title {
    font-size: 1.05rem;
    font-weight: 600;
    color: var(--text-primary);
}
.candidate-meta {
    font-size: 0.85rem;
    color: var(--text-secondary);
    margin-top: 0.25rem;
}
.candidate-reasoning {
    font-size: 0.88rem;
    color: #C0C3CE;
    margin-top: 0.5rem;
    line-height: 1.5;
    font-style: italic;
    word-wrap: break-word;
    overflow-wrap: break-word;
}
.card-flex {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 1rem;
}
.card-left { flex: 1; min-width: 0; }
.card-right { text-align: right; min-width: 100px; flex-shrink: 0; }
.card-header { display: flex; align-items: center; gap: 0.75rem; }
.concern-box {
    margin-top: 0.5rem;
    padding: 0.4rem 0.75rem;
    background: rgba(255, 107, 107, 0.08);
    border: 1px solid rgba(255, 107, 107, 0.15);
    border-radius: 8px;
    font-size: 0.82rem;
    color: #FF9B9B;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Helper: paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent
SUBMISSION_CSV = ROOT / "outputs" / "submission.csv"
# Check for sample candidates in multiple locations
_SAMPLE_PATHS = [
    ROOT / "sample_candidates.json",
    Path(r"E:\india runs\india runs\[PUB] India_runs_data_and_ai_challenge\India_runs_data_and_ai_challenge\sample_candidates.json"),
]
SAMPLE_CANDIDATES = None
for _p in _SAMPLE_PATHS:
    if _p.exists():
        SAMPLE_CANDIDATES = _p
        break

# ---------------------------------------------------------------------------
# Data loading (cached)
# ---------------------------------------------------------------------------
@st.cache_data
def load_submission():
    """Load the pre-computed top-100 submission CSV."""
    if not SUBMISSION_CSV.exists():
        return pd.DataFrame()
    rows = []
    with open(SUBMISSION_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({
                "Rank": int(row["rank"]),
                "Candidate ID": row["candidate_id"],
                "Score": float(row["score"]),
                "Reasoning": row["reasoning"],
            })
    return pd.DataFrame(rows)


def parse_reasoning(reasoning):
    """Extract structured info from reasoning text."""
    info = {"title": "", "experience": "", "skills": "", "concerns": ""}
    if "Concern:" in reasoning:
        parts = reasoning.split("Concern:")
        main = parts[0].strip().rstrip(".")
        info["concerns"] = parts[1].strip().rstrip(".")
    else:
        main = reasoning.strip().rstrip(".")

    # Extract title (first part before the parenthesis)
    if "(" in main:
        info["title"] = main.split("(")[0].strip()
    else:
        info["title"] = main.split(" with ")[0].strip() if " with " in main else main[:40]

    if "yrs)" in main:
        start = main.index("(")
        end = main.index("yrs)") + 4
        info["experience"] = main[start+1:end-1]

    if "hands-on" in main:
        skills_part = main.split("hands-on")[1].split(";")[0].strip()
        info["skills"] = skills_part
    return info


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 1rem 0;">
        <div style="font-size: 2.5rem; margin-bottom: 0.3rem;">🎯</div>
        <div style="font-size: 1.3rem; font-weight: 800;
             background: linear-gradient(135deg, #6C63FF, #B06CFF);
             -webkit-background-clip: text;
             -webkit-text-fill-color: transparent;">
            Redrob Ranker
        </div>
        <div style="font-size: 0.78rem; color: #8B8D97; margin-top: 0.25rem;">
            Team Ordinary
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr style='border-color: rgba(255,255,255,0.08); margin: 0.5rem 0 1rem;'>",
                unsafe_allow_html=True)

    page = st.radio(
        "Navigate",
        ["🏆 Results Explorer", "🔬 Live Ranker", "📊 Methodology"],
        label_visibility="collapsed",
    )

    st.markdown("<hr style='border-color: rgba(255,255,255,0.08); margin: 1rem 0;'>",
                unsafe_allow_html=True)

    st.markdown("""
    <div class="glass-card" style="padding: 1rem; font-size: 0.82rem;">
        <div style="font-weight: 600; margin-bottom: 0.5rem; color: #B0A3FF;">
            ⚡ Quick Stats
        </div>
        <div style="color: #8B8D97; line-height: 1.8;">
            <strong style="color: #FAFAFA;">100K</strong> candidates scored<br>
            <strong style="color: #FAFAFA;">96.8s</strong> wall-clock time<br>
            <strong style="color: #00D68F;">0</strong> honeypots in top 100<br>
            <strong style="color: #00D68F;">0</strong> stuffers in top 100<br>
            <strong style="color: #FAFAFA;">CPU-only</strong>, no network
        </div>
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════
#  PAGE 1: RESULTS EXPLORER
# ═══════════════════════════════════════════════════════════════════════════
if page == "🏆 Results Explorer":
    # Hero
    st.markdown("""
    <div class="hero">
        <h1>🏆 Ranking Results</h1>
        <div class="hero-subtitle">
            Top 100 candidates ranked for the
            <span style="color: #B0A3FF; font-weight: 600;">Senior AI Engineer — Founding Team</span>
            position. Every ranking is explainable and grounded in profile data.
        </div>
    </div>
    """, unsafe_allow_html=True)

    df = load_submission()

    if df.empty:
        st.warning("⚠️ No `outputs/submission.csv` found. Run the ranker first: `python rank.py --candidates ./candidates.jsonl --out ./outputs/submission.csv`")
        st.stop()

    # --- Audit metrics row ---
    st.markdown("### 📋 Audit Summary")
    cols = st.columns(6)

    metrics = [
        ("100", "Candidates Ranked", "metric-card"),
        ("0", "Honeypots in Top 100", "metric-card metric-success"),
        ("0", "Keyword Stuffers", "metric-card metric-success"),
        ("100%", "India-Based", "metric-card metric-success"),
        ("93%", "Open to Work", "metric-card"),
        ("96.8s", "Wall-Clock Time", "metric-card"),
    ]

    for col, (val, label, cls) in zip(cols, metrics):
        with col:
            st.markdown(f"""
            <div class="{cls}">
                <div class="metric-value">{val}</div>
                <div class="metric-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # --- Proxy Metrics ---
    st.markdown("### 📈 Proxy Graded Metrics")
    st.caption("Silver-standard consistency signal — not ground truth. The trustworthy outputs are the audit counts above.")

    proxy_cols = st.columns(5)
    proxy_metrics = [
        ("1.00", "NDCG@10", "wt. 0.50"),
        ("0.95", "NDCG@50", "wt. 0.30"),
        ("0.92", "MAP", "wt. 0.15"),
        ("1.00", "P@10", "wt. 0.05"),
        ("0.98", "Composite", "proxy"),
    ]
    for col, (val, name, note) in zip(proxy_cols, proxy_metrics):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{val}</div>
                <div class="metric-label">{name}<br><span style="font-size:0.7rem;opacity:0.6;">{note}</span></div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # --- Filter controls ---
    st.markdown("### 🔍 Explore Candidates")

    filter_cols = st.columns([2, 2, 1])
    with filter_cols[0]:
        search_text = st.text_input("🔎 Search by title, skills, or candidate ID",
                                     placeholder="e.g., ML Engineer, FAISS, CAND_0046525")
    with filter_cols[1]:
        score_range = st.slider("Score range", 0.0, 1.0, (0.0, 1.0), 0.01)
    with filter_cols[2]:
        show_count = st.selectbox("Show", [10, 25, 50, 100], index=1)

    # Apply filters
    filtered = df.copy()
    if search_text:
        mask = (
            filtered["Reasoning"].str.contains(search_text, case=False, na=False) |
            filtered["Candidate ID"].str.contains(search_text, case=False, na=False)
        )
        filtered = filtered[mask]
    filtered = filtered[
        (filtered["Score"] >= score_range[0]) &
        (filtered["Score"] <= score_range[1])
    ]
    filtered = filtered.head(show_count)

    st.markdown(f"<div style='color: #8B8D97; font-size: 0.85rem; margin-bottom: 1rem;'>"
                f"Showing {len(filtered)} of {len(df)} candidates</div>",
                unsafe_allow_html=True)

    # --- Candidate cards ---
    for _, row in filtered.iterrows():
        info = parse_reasoning(row["Reasoning"])
        score_pct = row["Score"] * 100

        # Color gradient based on score
        if row["Score"] >= 0.9:
            bar_color = "linear-gradient(90deg, #6C63FF, #B06CFF)"
            score_color = "#B0A3FF"
        elif row["Score"] >= 0.85:
            bar_color = "linear-gradient(90deg, #00D68F, #00FFB2)"
            score_color = "#00D68F"
        else:
            bar_color = "linear-gradient(90deg, #FFAA00, #FFD700)"
            score_color = "#FFAA00"

        # Escape dynamic text to prevent HTML breakage
        esc_reasoning = html_mod.escape(row["Reasoning"])
        esc_title = html_mod.escape(info["title"])
        esc_cid = html_mod.escape(row["Candidate ID"])

        concern_html = ""
        if info["concerns"]:
            esc_concern = html_mod.escape(info["concerns"])
            concern_html = f'<div class="concern-box">⚠️ {esc_concern}</div>'

        # Build HTML as a single joined string with NO blank lines
        card_html = (
            f'<div class="candidate-card">'
            f'<div class="card-flex">'
            f'<div class="card-left">'
            f'<div class="card-header">'
            f'<span class="candidate-rank">#{row["Rank"]}</span>'
            f'<div>'
            f'<div class="candidate-title">{esc_cid}</div>'
            f'<div class="candidate-meta">{esc_title}</div>'
            f'</div></div>'
            f'<div class="candidate-reasoning">"{esc_reasoning}"</div>'
            f'{concern_html}'
            f'</div>'
            f'<div class="card-right">'
            f'<div style="font-size:1.5rem;font-weight:800;color:{score_color};">{row["Score"]:.4f}</div>'
            f'<div style="margin-top:0.3rem;"><div class="score-bar-bg">'
            f'<div class="score-bar-fill" style="width:{score_pct}%;background:{bar_color};"></div>'
            f'</div></div>'
            f'</div>'
            f'</div></div>'
        )
        st.markdown(card_html, unsafe_allow_html=True)

    # --- Data table (collapsible) ---
    with st.expander("📊 View Raw Data Table"):
        st.dataframe(
            df.style.format({"Score": "{:.6f}"}),
            use_container_width=True,
            height=400,
        )


# ═══════════════════════════════════════════════════════════════════════════
#  PAGE 2: LIVE RANKER DEMO
# ═══════════════════════════════════════════════════════════════════════════
elif page == "🔬 Live Ranker":
    st.markdown("""
    <div class="hero">
        <h1>🔬 Live Ranker Demo</h1>
        <div class="hero-subtitle">
            Run the actual ranking pipeline on candidate data.
            Upload a <code>.jsonl</code> or <code>.json</code> file, or use the built-in sample.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # Input method
    input_method = st.radio(
        "Choose input method",
        ["📁 Use built-in sample (5 candidates)", "📤 Upload your own file"],
        horizontal=True,
    )

    candidates_data = None

    if input_method == "📁 Use built-in sample (5 candidates)":
        st.markdown("""
        <div class="glass-card">
            <div style="font-weight: 600; color: #B0A3FF; margin-bottom: 0.5rem;">
                📄 Sample Data
            </div>
            <div style="color: #8B8D97; font-size: 0.88rem;">
                Using the competition-provided <code>sample_candidates.json</code> with 5 candidate profiles
                to demonstrate the ranking pipeline.
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Try to load from problem folder first, fall back to embedded sample
        if SAMPLE_CANDIDATES is not None:
            with open(SAMPLE_CANDIDATES, "r", encoding="utf-8") as f:
                candidates_data = json.load(f)
            st.success(f"✅ Loaded {len(candidates_data)} candidates from sample file")
        else:
            st.info("ℹ️ Sample candidates file not found at the expected path. Please upload a file instead.")

    else:
        uploaded = st.file_uploader(
            "Upload candidates (.jsonl or .json)",
            type=["jsonl", "json"],
            help="Upload a .jsonl file (one JSON object per line) or a .json array of candidate objects.",
        )
        if uploaded:
            content = uploaded.read().decode("utf-8")
            if uploaded.name.endswith(".jsonl"):
                candidates_data = []
                for line in content.strip().split("\n"):
                    if line.strip():
                        candidates_data.append(json.loads(line))
            else:
                parsed = json.loads(content)
                candidates_data = parsed if isinstance(parsed, list) else [parsed]
            st.success(f"✅ Loaded {len(candidates_data)} candidates from upload")

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    if candidates_data:
        # Show preview
        with st.expander(f"👁️ Preview loaded candidates ({len(candidates_data)} total)", expanded=False):
            for i, c in enumerate(candidates_data[:10]):
                p = c.get("profile", {})
                st.markdown(f"""
                <div class="glass-card" style="padding: 0.75rem 1rem;">
                    <strong>{c.get('candidate_id', f'Candidate {i+1}')}</strong> —
                    {p.get('current_title', 'N/A')} @ {p.get('current_company', 'N/A')}
                    ({p.get('years_of_experience', 0):.1f} yrs, {p.get('location', 'N/A')}, {p.get('country', 'N/A')})
                </div>
                """, unsafe_allow_html=True)

        # Run ranking
        if st.button("🚀 Run Ranking Pipeline", type="primary", use_container_width=True):
            with st.spinner("Running the ranking pipeline..."):
                try:
                    # Import the ranker components
                    from ranker.semantic import SemanticMatcher
                    from ranker.jd import candidate_document
                    from ranker.scoring import score_candidate
                    from ranker.reasoning import build_reasoning
                    from ranker import config as cfg
                    from datetime import date

                    today = date(2026, 6, 8)
                    progress_bar = st.progress(0, text="Preparing documents...")

                    # Step 1: Build documents
                    documents = [candidate_document(c) for c in candidates_data]
                    progress_bar.progress(20, text="Running TF-IDF semantic pass...")

                    # Step 2: Semantic scoring
                    matcher = SemanticMatcher()
                    semantic_scores = matcher.fit_transform_scores(documents)
                    progress_bar.progress(50, text="Scoring candidates...")

                    # Step 3: Score each candidate
                    scored = []
                    n = len(candidates_data)
                    for idx, (c, sem) in enumerate(zip(candidates_data, semantic_scores)):
                        final, breakdown = score_candidate(c, float(sem), today)
                        scored.append((final, c["candidate_id"], breakdown, c))
                        progress_bar.progress(
                            50 + int(40 * (idx + 1) / n),
                            text=f"Scoring {idx+1}/{n}..."
                        )

                    # Step 4: Normalize and sort
                    max_final = max((s for s, _, _, _ in scored), default=1.0) or 1.0
                    scored = [(s / max_final, cid, bd, c) for s, cid, bd, c in scored]
                    scored.sort(key=lambda x: (-round(x[0], cfg.SCORE_DECIMALS), x[1]))

                    top = scored[:cfg.TOP_N]
                    results = []
                    for i, (score, cid, bd, c) in enumerate(top, start=1):
                        results.append({
                            "rank": i,
                            "candidate_id": cid,
                            "score": round(score, cfg.SCORE_DECIMALS),
                            "reasoning": build_reasoning(bd, i),
                            "breakdown": bd,
                            "candidate": c,
                        })

                    progress_bar.progress(100, text="✅ Ranking complete!")
                    time.sleep(0.5)
                    progress_bar.empty()

                    # Store results in session
                    st.session_state["live_results"] = results

                except Exception as e:
                    st.error(f"❌ Error during ranking: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())

    # Display results
    if "live_results" in st.session_state:
        results = st.session_state["live_results"]

        st.markdown("### 🏅 Ranking Results")
        st.markdown(f"""
        <div style="color: #8B8D97; font-size: 0.88rem; margin-bottom: 1rem;">
            {len(results)} candidates ranked. Honeypots detected:
            <strong style="color: #00D68F;">{sum(1 for r in results if r['breakdown']['honeypot'])}</strong>
        </div>
        """, unsafe_allow_html=True)

        for r in results:
            bd = r["breakdown"]
            c = r["candidate"]
            p = c.get("profile", {})
            score_pct = r["score"] * 100

            is_hp = bd.get("honeypot", False)
            border_color = "rgba(255, 107, 107, 0.5)" if is_hp else "var(--border-glass)"
            hp_badge = '<span class="badge badge-warning" style="margin-left:0.5rem;">⚠️ HONEYPOT</span>' if is_hp else ""

            # Escape dynamic text
            esc_cid = html_mod.escape(r["candidate_id"])
            esc_reasoning = html_mod.escape(r["reasoning"])
            esc_title = html_mod.escape(p.get("current_title", "N/A"))
            esc_company = html_mod.escape(p.get("current_company", "N/A"))
            esc_loc = html_mod.escape(p.get("location", "N/A"))
            esc_country = html_mod.escape(p.get("country", "N/A"))
            yoe = p.get("years_of_experience", 0) or 0

            # Build HTML as a single joined string with NO blank lines
            card_html = (
                f'<div class="candidate-card" style="border-color:{border_color};">'
                f'<div class="card-flex">'
                f'<div class="card-left">'
                f'<div class="card-header">'
                f'<span class="candidate-rank">#{r["rank"]}</span>'
                f'<div>'
                f'<div class="candidate-title">{esc_cid} {hp_badge}</div>'
                f'<div class="candidate-meta">{esc_title} @ {esc_company} — {yoe:.1f} yrs — {esc_loc}, {esc_country}</div>'
                f'</div></div>'
                f'<div class="candidate-reasoning">"{esc_reasoning}"</div>'
                f'</div>'
                f'<div class="card-right">'
                f'<div style="font-size:1.5rem;font-weight:800;color:#B0A3FF;">{r["score"]:.4f}</div>'
                f'</div>'
                f'</div></div>'
            )
            st.markdown(card_html, unsafe_allow_html=True)

            # Score breakdown expander
            with st.expander(f"📊 Score Breakdown — {r['candidate_id']}"):
                bc = st.columns(5)
                components = [
                    ("Role", bd.get("role", 0), "#6C63FF"),
                    ("Skill", bd.get("skill", 0), "#B06CFF"),
                    ("Semantic", bd.get("semantic", 0), "#00D68F"),
                    ("Company", bd.get("company", 0), "#FFAA00"),
                    ("Education", bd.get("education", 0), "#FF6B6B"),
                ]
                for col, (name, val, color) in zip(bc, components):
                    with col:
                        st.markdown(
                            f'<div style="text-align:center;">'
                            f'<div style="font-size:1.3rem;font-weight:700;color:{color};">{val:.3f}</div>'
                            f'<div style="font-size:0.75rem;color:#8B8D97;">{name}</div>'
                            f'</div>',
                            unsafe_allow_html=True)

                mc = st.columns(4)
                mults = [
                    ("Exp. Mult", bd.get("experience_mult", 1)),
                    ("Loc. Mult", bd.get("location_mult", 1)),
                    ("Consulting Pen.", bd.get("consulting_penalty", 1)),
                    ("Behavioral Mod.", bd.get("behavioral_modifier", 1)),
                ]
                for col, (name, val) in zip(mc, mults):
                    with col:
                        color = "#00D68F" if val >= 0.9 else "#FFAA00" if val >= 0.7 else "#FF6B6B"
                        st.markdown(
                            f'<div style="text-align:center;">'
                            f'<div style="font-size:1.1rem;font-weight:600;color:{color};">×{val:.3f}</div>'
                            f'<div style="font-size:0.72rem;color:#8B8D97;">{name}</div>'
                            f'</div>',
                            unsafe_allow_html=True)

                if bd.get("honeypot_reasons"):
                    hp_text = html_mod.escape(', '.join(bd['honeypot_reasons']))
                    st.markdown(
                        f'<div style="margin-top:0.5rem;padding:0.5rem 0.75rem;'
                        f'background:rgba(255,107,107,0.08);border:1px solid rgba(255,107,107,0.2);'
                        f'border-radius:8px;font-size:0.85rem;color:#FF9B9B;">'
                        f'🚨 Honeypot detected: {hp_text}</div>',
                        unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════
#  PAGE 3: METHODOLOGY
# ═══════════════════════════════════════════════════════════════════════════
elif page == "📊 Methodology":
    st.markdown("""
    <div class="hero">
        <h1>📊 How It Works</h1>
        <div class="hero-subtitle">
            A transparent, hybrid ranking system that thinks like a recruiter.
            Every decision is explainable and defensible.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # --- Scoring Formula ---
    st.markdown("### 🧮 The Scoring Formula")

    st.markdown("""
    <div class="glass-card">
        <div style="font-family: 'Courier New', monospace; font-size: 0.95rem; line-height: 2; color: #C0C3CE;">
            <div><span style="color: #B0A3FF; font-weight: 600;">core</span>
                 = <span style="color: #6C63FF;">0.34</span>·role
                 + <span style="color: #6C63FF;">0.30</span>·skill
                 + <span style="color: #6C63FF;">0.20</span>·semantic
                 + <span style="color: #6C63FF;">0.10</span>·company
                 + <span style="color: #6C63FF;">0.06</span>·education</div>
            <div><span style="color: #B0A3FF; font-weight: 600;">fit</span>
                 = core × experience_mult × location_mult × consulting_penalty</div>
            <div><span style="color: #B0A3FF; font-weight: 600;">pre</span>
                 = fit × behavioral_modifier
                 <span style="color: #8B8D97; font-style: italic;">  ← availability + market demand</span></div>
            <div><span style="color: #B0A3FF; font-weight: 600;">final</span>
                 = pre × honeypot_multiplier
                 <span style="color: #8B8D97; font-style: italic;">  ← hard guard on impossible profiles</span></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # --- Component Weights ---
    st.markdown("### ⚖️ Component Weights")

    weight_data = [
        ("Role Fit", 0.34, "#6C63FF", "Title + career trajectory — the decisive anti-stuffer signal"),
        ("Skill Trust", 0.30, "#B06CFF", "Retrieval/ranking skills, trust-weighted by proficiency × duration × endorsements"),
        ("Semantic Match", 0.20, "#00D68F", "TF-IDF cosine between distilled JD intent and candidate's own text"),
        ("Company Fit", 0.10, "#FFAA00", "Product/AI vs. services company, current + best-in-career"),
        ("Education", 0.06, "#FF6B6B", "Institution tier — minor signal"),
    ]

    for name, weight, color, desc in weight_data:
        pct = weight * 100
        st.markdown(f"""
        <div style="margin-bottom: 1rem;">
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.3rem;">
                <span style="font-weight: 600; color: {color};">{name}</span>
                <span style="color: #8B8D97; font-size: 0.85rem;">{weight:.0%}</span>
            </div>
            <div class="score-bar-bg" style="height: 12px;">
                <div class="score-bar-fill" style="width: {pct}%; background: {color};"></div>
            </div>
            <div style="font-size: 0.82rem; color: #8B8D97; margin-top: 0.25rem;">
                {desc}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # --- Anti-Gaming Measures ---
    st.markdown("### 🛡️ Anti-Gaming Measures")

    traps = [
        ("Keyword Stuffers", "Graphic Designer @ TCS with RAG, Pinecone, FAISS in skills",
         "Title + career trajectory — no ML history = floor score", "🚫"),
        ("Plain-Language Tier-5s", "Genuine fit who says 'built hybrid BM25 + dense retrieval' without buzzwords",
         "TF-IDF semantic match on free text catches them", "✅"),
        ("CV/Speech Specialists", "Loaded with YOLO, OpenCV, Diffusion — JD doesn't want CV/speech-only",
         "CV/speech skills carry zero weight; dominance is penalized", "🚫"),
        ("Honeypots (~80)", "'Expert' skill used 0 months; 8 yrs at a 3-yr company",
         "Structural contradiction guard → ×0.02 hard penalty", "🚨"),
        ("Behavioral Twins", "Two identical profiles, one inactive with 5% response rate",
         "Behavioral modifier down-weights the unreachable one", "⚖️"),
    ]

    for name, looks_like, beats_it, emoji in traps:
        st.markdown(f"""
        <div class="glass-card">
            <div style="display: flex; gap: 0.75rem;">
                <div style="font-size: 1.5rem; min-width: 2rem; text-align: center;">{emoji}</div>
                <div>
                    <div style="font-weight: 700; font-size: 1rem; color: #FAFAFA; margin-bottom: 0.3rem;">
                        {name}
                    </div>
                    <div style="font-size: 0.85rem; color: #8B8D97; margin-bottom: 0.25rem;">
                        <em>Looks like:</em> {looks_like}
                    </div>
                    <div style="font-size: 0.85rem; color: #00D68F;">
                        <strong>Defense:</strong> {beats_it}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # --- Multiplicative Gates ---
    st.markdown("### 🚦 Multiplicative Gates")

    gates = [
        ("Experience Band", "6–8 yrs", "Sweet spot", "5–9 yrs",
         "Smooth bump, floor 0.45 — 'range, not a requirement'"),
        ("Location", "Pune/Noida", "×1.0", "Non-India",
         "×0.35–0.45 — no visa sponsorship, not zeroed"),
        ("Behavioral", "Active, responsive", "×1.15", "6-month inactive",
         "×0.60 — 'perfect-on-paper but unreachable is not available'"),
        ("Honeypot", "Clean profile", "×1.0", "Contradictions detected",
         "×0.02 — forced to the bottom"),
    ]

    gc = st.columns(2)
    for i, (name, ideal_val, ideal_mult, bad_val, desc) in enumerate(gates):
        with gc[i % 2]:
            st.markdown(f"""
            <div class="glass-card" style="padding: 1rem 1.25rem;">
                <div style="font-weight: 700; font-size: 0.95rem; color: #B0A3FF;
                     margin-bottom: 0.5rem;">{name}</div>
                <div style="font-size: 0.82rem; color: #8B8D97; line-height: 1.6;">
                    Ideal: <strong style="color: #00D68F;">{ideal_val} → {ideal_mult}</strong><br>
                    Worst: <strong style="color: #FF6B6B;">{bad_val}</strong><br>
                    {desc}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # --- Why This Design ---
    st.markdown("### 💡 Why This Design?")

    st.markdown("""
    <div class="glass-card">
        <div style="line-height: 1.8; color: #C0C3CE; font-size: 0.9rem;">
            <p><strong style="color: #FAFAFA;">1. Not a keyword matcher.</strong>
            Pure embedding/keyword models walk into all the dataset's traps — stuffers,
            CV specialists, and honeypots have embeddings very close to genuine fits.
            Structured reasoning is what separates them.</p>

            <p><strong style="color: #FAFAFA;">2. TF-IDF by design, not by limitation.</strong>
            The ranking step must run in ≤5 min, CPU-only, no network. TF-IDF needs
            no model download and is fully reproducible. The architecture is a drop-in
            seam for sentence-transformer embeddings if compute is available.</p>

            <p><strong style="color: #FAFAFA;">3. Every weight is defensible.</strong>
            Weights are hand-tuned against the JD and the offline proxy, not learned from
            hidden labels. Full explainability, zero label leakage. A learning-to-rank
            head could be bolted on if labeled engagement data became available.</p>

            <p><strong style="color: #FAFAFA;">4. No special-casing.</strong>
            Honeypots and stuffers are handled by general signals (contradiction detection,
            trust-weighting, trajectory), not hard-coded ID lists. The approach generalizes
            to an unseen pool.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # --- Pool Statistics ---
    st.markdown("### 📊 Dataset Audit Highlights")

    audit_cols = st.columns(4)
    audit_metrics = [
        ("100K", "Total Candidates", "#6C63FF"),
        ("~1.2K", "Genuine AI/ML Fits", "#B06CFF"),
        ("~68K", "Noise Titles", "#FFAA00"),
        ("~65", "Honeypots Detected", "#FF6B6B"),
    ]
    for col, (val, label, color) in zip(audit_cols, audit_metrics):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value" style="background: {color};
                     -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                    {val}
                </div>
                <div class="metric-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("""
    <div class="glass-card" style="margin-top: 1rem;">
        <div style="font-weight: 600; color: #B0A3FF; margin-bottom: 0.5rem;">
            Key Insight
        </div>
        <div style="font-size: 0.88rem; color: #8B8D97; line-height: 1.7;">
            Genuine AI/ML/IR fits are <strong style="color: #FAFAFA;">~1% of the pool</strong>.
            Title + career trajectory is the highest-signal, lowest-noise discriminator.
            Python and PyTorch are rare (~1.4%) while RAG/Pinecone are common (~5%) —
            the fundamentals are rare, so real engineers stand out from people who just
            pasted the hot-skill list.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════
#  Footer
# ═══════════════════════════════════════════════════════════════════════════
st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align: center; padding: 1rem 0 2rem; color: #8B8D97; font-size: 0.8rem;">
    <strong style="color: #B0A3FF;">Redrob Candidate Ranker</strong> — Team Ordinary<br>
    Built by Vishal Pandey, Hridyesh Kumar & Abhinav Kumar<br>
    IIIT Allahabad • CPU-only • No network • Fully explainable
</div>
""", unsafe_allow_html=True)
