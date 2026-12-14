import os
import pandas as pd
import streamlit as st

# Page Config
st.set_page_config(page_title="NEDUET Equipment Portal", page_icon="🔬", layout="centered")

# Paste your Published Google Sheet CSV URL below (File -> Share -> Publish to web -> CSV)
SHEET_CSV_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vSurkRTZV6TS1kpuzrOip9SEcFO25xxovjMIjovht3irKKwDZPJouwF1_lvdbumtLY6irW3lqNU6ELA/pub?gid=809632265&single=true&output=csv"

# --- CUSTOM CSS (Visibility & Contrast Fix) ---
st.markdown("""
    <style>
    .equip-card {
        background-color: #ffffff !important;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #084c61;
        margin-bottom: 15px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
        color: #000000 !important;
    }
    .equip-card h3 {
        color: #084c61 !important;
        margin-top: 0;
        margin-bottom: 10px;
        font-weight: bold;
    }
    .equip-card p {
        color: #000000 !important;
        margin: 5px 0;
        line-height: 1.4;
    }
    .equip-card b {
        color: #000000 !important;
    }
    .status-badge {
        background-color: #e9ecef;
        padding: 2px 8px;
        border-radius: 5px;
        font-weight: bold;
        border: 1px solid #ced4da;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🏛️ NEDUET Laboratory Portal")

# Manual cache refresh so live Google Sheet updates appear on demand
col_title_note, col_btn = st.columns([4, 1])
with col_btn:
    if st.button("🔄 Refresh"):
        st.cache_data.clear()
        st.rerun()


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [str(c).strip() for c in df.columns]
    for col in df.columns:
        df[col] = df[col].fillna("N/A").astype(str).replace(["nan", "NaN", "None", ""], "N/A")
    return df


def load_local_fallback():
    base_path = os.path.dirname(os.path.abspath(__file__))
    files_in_folder = os.listdir(base_path)
    target_files = [f for f in files_in_folder if f.startswith("NEDUET Laboratory Facilities")]

    if not target_files:
        return None

    selected_file = target_files[0]
    full_path = os.path.join(base_path, selected_file)

    if selected_file.lower().endswith(".csv"):
        for enc in ["cp1252", "latin1", "utf-8"]:
            try:
                return pd.read_csv(full_path, encoding=enc, engine="python", on_bad_lines="warn")
            except UnicodeDecodeError:
                continue
    return pd.read_excel(full_path)


# --- DATA LOADING (LIVE GOOGLE SHEET WITH LOCAL FALLBACK) ---
@st.cache_data(ttl=60)
def load_data(sheet_url: str):
    if sheet_url and sheet_url.strip().startswith("http"):
        try:
            df = pd.read_csv(
                sheet_url.strip(),
                engine="python",
                on_bad_lines="warn",
            )
            return clean_dataframe(df), "Live Google Sheet"
        except Exception as e:
            st.warning(f"⚠️ Could not reach Google Sheet ({e}). Falling back to local/repo file if available.")

    try:
        local_df = load_local_fallback()
        if local_df is not None:
            return clean_dataframe(local_df), "Local / Repository File"
    except Exception as e:
        st.error(f"⚠️ Error loading fallback file: {e}")

    st.error("❌ No live Google Sheet URL configured and no local 'NEDUET Laboratory Facilities' file found.")
    return None, None


df, data_source = load_data(SHEET_CSV_URL)

if df is not None:
    tab1, tab2 = st.tabs(["🔍 Individual Search", "📂 Browse Labs"])

    # --- TAB 1: INDIVIDUAL SEARCH ---
    with tab1:
        search_query = st.text_input("Search equipment, tests, specs, or personnel:", placeholder="Type here...")

        if search_query:
            mask = df.apply(
    lambda col: col.fillna("").astype(str).str.contains(search_query, case=False, na=False)
).any(axis=1)
            results = df[mask]

            if not results.empty:
                st.success(f"Found {len(results)} matching items.")
                for _, row in results.iterrows():
                    st.markdown(f"""
                    <div class="equip-card">
                        <h3>{row.get('Equipment Name', 'Unnamed Equipment')}</h3>
                        <p><b>📍 Laboratory:</b> {row.get('Laboratory', 'N/A')}</p>
                        <p><b>🏢 Department:</b> {row.get('Department', 'N/A')}</p>
                        <p><b>🚦 Status:</b> <span class="status-badge">{row.get('Status', 'N/A')}</span> | <b>🔢 Quantity:</b> {row.get('Number of Equipment', 'N/A')}</p>
                        <p><b>📅 Schedule:</b> {row.get('Availability Schedule', 'N/A')} | <b>💰 Charges (PKR):</b> {row.get('Testing Charges (PKR)', 'N/A')}</p>
                        <p><b>👨‍🔬 In-charge:</b> {row.get('Person Incharge', 'N/A')} ({row.get('Contact Info', 'N/A')})</p>
                        <hr style="border: 0.5px solid #eee;">
                        <p style="font-size: 0.9rem;"><b>🧪 Conductable Tests:</b> {row.get('Conductable Tests', 'N/A')}</p>
                        <p style="font-size: 0.9rem;"><b>📝 Specification:</b> {row.get('Specification', 'N/A')}</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.warning("No equipment found for that search.")

    # --- TAB 2: BROWSE BY DEPARTMENT ---
    with tab2:
        if "Department" in df.columns:
            depts = sorted(df["Department"].unique().tolist())
            selected_dept = st.selectbox("Choose Department:", depts)

            dept_df = df[df["Department"] == selected_dept]
            labs = sorted(dept_df["Laboratory"].unique().tolist())
            selected_lab = st.selectbox("Choose Laboratory:", labs)

            lab_equip = dept_df[dept_df["Laboratory"] == selected_lab]

            st.subheader(f"Inventory: {selected_lab}")
            st.dataframe(lab_equip, hide_index=True)

st.markdown("---")
st.caption(
    f"Source: {data_source or 'None'} | Live edits in Google Sheets sync automatically every 60s or via 🔄 Refresh."
)
