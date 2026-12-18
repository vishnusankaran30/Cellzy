from pathlib import Path

import pandas as pd
import streamlit as st

import board3d
import checks
from tamil import tr

HERE = Path(__file__).parent
SAMPLE = HERE / "sample_data.csv"
LANGUAGES = {"en": "English", "ta": "தமிழ்"}

st.set_page_config(page_title="Cellzy: clean your data", page_icon=str(HERE / "assets" / "icon.png"), layout="wide")
st.logo(str(HERE / "assets" / "logo.svg"), size="large")

st.html("""<style>
.stMainBlockContainer { padding-top: 4rem; }
.stButton button, .stDownloadButton button { border: 0; transition: transform .08s, box-shadow .08s;
  box-shadow: inset 0 1px 0 #ffffff20, 0 3px 0 #100f1c, 0 6px 12px #0006; }
.stButton button:active, .stDownloadButton button:active { transform: translateY(3px); box-shadow: 0 1px 3px #0006; }
button[data-testid*="primary"], button[data-testid*="primary"] * { color: #1b1a2b !important; }
.stDownloadButton button[data-testid*="primary"] {
  box-shadow: inset 0 1px 0 #ffffff80, 0 3px 0 #c9638f, 0 6px 12px #0006; }
</style>""")

with st.container(horizontal_alignment="right"):
    lang = st.segmented_control("Language", list(LANGUAGES), format_func=LANGUAGES.get, default="en", required=True,
                                key="lang", label_visibility="collapsed")


def t(text: str) -> str:
    return tr(text, lang)


panel, board = st.columns([1, 2.3], gap="large")

with panel:
    st.title(t("Clean your data, cell by cell"))
    st.write(t("Upload a CSV or Excel file. See what is wrong with it, fix it, and download a clean copy."))
    uploaded = st.file_uploader(t("Your file"), type=["csv", "xlsx"], key="file")
    if st.button(t("Try sample data"), icon=":material/table_view:", key="try_sample"):
        st.session_state.sample = True
    st.caption(t("Your file is processed in memory. This app does not save it."))

if uploaded:
    st.session_state.sample = False
    name, data = uploaded.name, uploaded.getvalue()
else:
    name, data = SAMPLE.name, SAMPLE.read_bytes()

try:
    df = checks.load_file(name, data)
except Exception:
    board.error(t("This file could not be read. Check that it is a valid CSV or Excel file."))
    st.stop()
if df.empty:
    board.warning(t("This file has no data rows."))
    st.stop()

with board:
    columns, rows = checks.cell_map(df)
    st.iframe(board3d.build_html(columns, rows, lang), height=620)
    size = t(f"First {len(rows)} of {len(df):,} rows, first {len(columns)} of {len(df.columns)} columns.")
    st.caption(f"{name}: {size} {t('Drag to turn it. Point at a tile to read it.')}")

# Before the first upload, the board shows the sample as a preview only.
if not uploaded and not st.session_state.get("sample"):
    st.stop()

issues = checks.find_issues(df)
score = checks.health_score(issues)

st.subheader(name)
left, right = st.columns([1, 2.3], gap="large")
with left:
    st.metric(t("Health score"), f"{score}/100", help=t("The percentage of rows that have no issue."))
    st.progress(score / 100)
    st.write(f"{len(df):,} rows, {len(df.columns)} columns")
with right:
    st.markdown(f"**{t('Rows affected by each issue')}**")
    counts = pd.DataFrame({t("Issue"): [t(k) for k in issues], "Rows": [int(m.sum()) for m in issues.values()]})
    st.bar_chart(counts, x=t("Issue"), y="Rows", horizontal=True, height=230, color="#ff9ecb")

tab_rows, tab_cols, tab_fix = st.tabs([t("Problem rows"), t("Column statistics"), t("Fix and download")])

with tab_rows:
    present = [k for k, m in issues.items() if m.any()]
    if present:
        choice = st.selectbox(t("Issue"), present, format_func=t, key=f"issue_{lang}")
        found = df[issues[choice]].copy()
        found.insert(0, t("Data row"), found.index + 1, allow_duplicates=True)
        st.dataframe(found.head(500), hide_index=True, width="stretch")
        if len(found) > 500:
            st.caption(t(f"Showing the first 500 of {len(found):,} rows."))
    else:
        st.success(t("No issues found"))

with tab_cols:
    stats = checks.column_stats(df)
    stats["Type"] = stats["Type"].map(t)
    st.dataframe(stats.rename(columns=t), hide_index=True, width="stretch")

with tab_fix:
    a, b = st.columns(2)
    spaces = a.checkbox(t("Trim extra spaces"), True, key="spaces")
    duplicates = a.checkbox(t("Remove duplicate rows"), True, key="duplicates")
    dates = b.checkbox(t("Change dates to YYYY-MM-DD"), True, key="dates",
                       help=t("03/04/2026 is read as 3 April 2026 (day first)."))
    drop_missing = b.checkbox(t("Remove rows with missing values"), False, key="drop_missing")

    fixed = checks.clean(df, spaces, duplicates, dates, drop_missing)
    new_score = checks.health_score(checks.find_issues(fixed))

    m1, m2 = st.columns(2)
    m1.metric(t("Rows after fixes"), f"{len(fixed):,}", len(fixed) - len(df), delta_color="off")
    m2.metric(t("Score after fixes"), f"{new_score}/100", new_score - score)
    st.caption(t("Invalid emails and phones are not changed, because the app cannot know the correct value."))
    st.dataframe(fixed.head(100), hide_index=True, width="stretch")
    st.download_button(t("Download cleaned CSV"), fixed.to_csv(index=False).encode("utf-8-sig"),
                       f"{Path(name).stem}_cleaned.csv", "text/csv",
                       type="primary", icon=":material/download:", key="download")
