import streamlit as st
import pandas as pd
import os

# Page Config
st.set_page_config(page_title="NEDUET Equipment Portal", page_icon="🔬", layout="centered")

# --- CUSTOM CSS (Visibility & Contrast Fix) ---
st.markdown("""
    <style>
    .equip-card {
        background-color: #ffffff !important; /* Force white card */
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #084c61;
        margin-bottom: 15px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
        color: #000000 !important; /* FORCE BLACK TEXT */
    }
    .equip-card h3 {
        color: #084c61 !important; /* Dark Teal Header */
        margin-top: 0;
        margin-bottom: 10px;
        font-weight: bold;
    }
    .equip-card p {
        color: #000000 !important; /* Dark text for all paragraphs */
        margin: 5px 0;
        line-height: 1.4;
    }
    .equip-card b {
        color: #000000 !important; /* Ensure bold labels are black */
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

# --- DATA LOADING (AUTO-DETECT FILE) ---
@st.cache_data
def load_data():
    base_path = os.path.dirname(os.path.abspath(__file__))
    files_in_folder = os.listdir(base_path)
    
    # Matches any file starting with 'NEDUET Laboratory Facilities'
    target_files = [f for f in files_in_folder if f.startswith("NEDUET Laboratory Facilities")]
    
    if not target_files:
        st.error(f"❌ File not found in: {base_path}")
        return None

    selected_file = target_files[0]
    full_path = os.path.join(base_path, selected_file)
    
    try:
        if selected_file.lower().endswith('.csv'):
            for enc in ['cp1252', 'latin1', 'utf-8']:
                try:
                    df = pd.read_csv(full_path, encoding=enc)
                    break
                except UnicodeDecodeError:
                    continue
        else:
            df = pd.read_excel(full_path)
            
        df.columns = [str(c).strip() for c in df.columns]
        return df
    except Exception as e:
        st.error(f"⚠️ Error loading {selected_file}: {e}")
        return None

df = load_data()

if df is not None:
    tab1, tab2 = st.tabs(["🔍 Individual Search", "📂 Browse Labs"])

    # --- TAB 1: INDIVIDUAL SEARCH ---
    with tab1:
        search_query = st.text_input("Search equipment, specs, or personnel:", placeholder="Type here...")
        
        if search_query:
            # Search across all relevant columns
            mask = df.apply(lambda row: row.astype(str).str.contains(search_query, case=False).any(), axis=1)
            results = df[mask]
            
            if not results.empty:
                st.success(f"Found {len(results)} matching items.")
                for _, row in results.iterrows():
                    st.markdown(f"""
                    <div class="equip-card">
                        <h3>{row.get('Equipment Name', 'Unnamed Equipment')}</h3>
                        <p><b>📍 Laboratory:</b> {row.get('Laboratory', 'N/A')}</p>
                        <p><b>🏢 Department:</b> {row.get('Department', 'N/A')}</p>
                        <p><b>👨‍🔬 In-charge:</b> {row.get('Person Incharge', 'N/A')}</p>
                        <p><b>🚦 Status:</b> <span class="status-badge">{row.get('Status', 'N/A')}</span></p>
                        <p><b>🔢 Quantity:</b> {row.get('Number of Equipment', '1')}</p>
                        <hr style="border: 0.5px solid #eee;">
                        <p style="font-size: 0.9rem;"><b>📝 Specification:</b><br>{row.get('Specification', 'No specifications provided.')}</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.warning("No equipment found for that search.")

    # --- TAB 2: BROWSE BY DEPARTMENT ---
    with tab2:
        if 'Department' in df.columns:
            depts = sorted(df['Department'].unique().tolist())
            selected_dept = st.selectbox("Choose Department:", depts)
            
            dept_df = df[df['Department'] == selected_dept]
            labs = sorted(dept_df['Laboratory'].unique().tolist())
            selected_lab = st.selectbox("Choose Laboratory:", labs)
            
            lab_equip = dept_df[dept_df['Laboratory'] == selected_lab]
            
            st.subheader(f"Inventory: {selected_lab}")
            st.dataframe(lab_equip, hide_index=True)

st.markdown("---")
st.caption("Admin Note: Ensure the Excel/CSV file stays in the project folder to keep data updated.")