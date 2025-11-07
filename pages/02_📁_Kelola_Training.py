# pages/02_Kelola_Training.py
import streamlit as st

# Must set page config FIRST
st.set_page_config(
    page_title="Kelola Training Data - Admin",
    page_icon="📁",
    layout="wide"
)

from auth import require_login, require_admin, get_current_username
from navigation import create_navigation_sidebar, show_role_info, show_logout_button
import os
import shutil
from pathlib import Path
from datetime import datetime

# Authentication checks (STRICT)
require_login()
require_admin()

# Setup navigation
create_navigation_sidebar()
show_role_info()
show_logout_button()

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    body, [class^='css'] {
        font-family: 'Poppins', sans-serif;
    }
    .section-title {
        font-size: 2em;
        font-weight: 800;
        color: #1B5E20;
        margin: 0.5em 0;
    }
    .upload-box {
        border: 3px dashed #4CAF50;
        border-radius: 20px;
        padding: 2em;
        text-align: center;
        background: linear-gradient(135deg, rgba(232,245,233,0.5), rgba(200,230,201,0.5));
    }
    </style>
""", unsafe_allow_html=True)

# Back button in top left
col1, col2 = st.columns([1, 4])
with col1:
    if st.button("⬅️ Back", key="back_home_training"):
        st.switch_page("app.py")
with col2:
    st.empty()

st.markdown('<h1 class="section-title">📁 Kelola Training Data</h1>', unsafe_allow_html=True)
st.markdown(f"Admin: **{get_current_username()}**")

# Define dataset paths
DATASET_ROOT = r"c:\Users\Acer\cassava\dataset"
TRAIN_PATH = os.path.join(DATASET_ROOT, "images", "train")
VAL_PATH = os.path.join(DATASET_ROOT, "images", "val")

# Categories
CATEGORIES = {
    "daun_sehat": "🌿 Daun Sehat (Healthy)",
    "bacterial_blight": "🔴 Bacterial Blight",
    "brown_spot": "🟤 Brown Spot",
    "green_mite": "🐜 Green Mite",
    "mosaic": "🟢 Mosaic"
}

# Create directories if not exist
os.makedirs(TRAIN_PATH, exist_ok=True)
os.makedirs(VAL_PATH, exist_ok=True)

for category in CATEGORIES.keys():
    os.makedirs(os.path.join(TRAIN_PATH, category), exist_ok=True)
    os.makedirs(os.path.join(VAL_PATH, category), exist_ok=True)

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📤 Upload Data", "📊 Statistik Data", "📋 Kelola File", "⚙️ Pengaturan"])

with tab1:
    st.subheader("📤 Upload Training Data")
    st.markdown("Silakan upload gambar daun singkong untuk setiap kategori penyakit.")
    
    # Category selection
    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        selected_category_label = st.selectbox(
            "Pilih Kategori Penyakit:",
            list(CATEGORIES.values()),
            help="Pilih kategori yang sesuai dengan gambar yang akan diupload"
        )
    
    # Get category key from label
    category_key = [k for k, v in CATEGORIES.items() if v == selected_category_label][0]
    
    with col2:
        dataset_type = st.radio("Tipe Dataset:", ["Train", "Val"], horizontal=True)
    
    st.markdown("---")
    
    # Upload area
    st.markdown(f'<div class="upload-box">', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "Pilih file gambar (JPG, PNG, JPEG)",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True,
        help="Anda dapat memilih multiple file sekaligus"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    if uploaded_files:
        st.info(f"📦 {len(uploaded_files)} file siap untuk diupload ke kategori '{selected_category_label}'")
        
        if st.button("✅ Upload & Simpan File", use_container_width=True, key="upload_btn"):
            # Determine path
            target_path = os.path.join(TRAIN_PATH if dataset_type == "Train" else VAL_PATH, category_key)
            os.makedirs(target_path, exist_ok=True)
            
            success_count = 0
            error_count = 0
            error_messages = []
            
            progress_bar = st.progress(0)
            status_container = st.container()
            
            for idx, file in enumerate(uploaded_files):
                try:
                    # Save file
                    file_path = os.path.join(target_path, file.name)
                    with open(file_path, "wb") as f:
                        f.write(file.getbuffer())
                    success_count += 1
                except Exception as e:
                    error_count += 1
                    error_messages.append(f"{file.name}: {str(e)}")
                
                # Update progress
                progress = (idx + 1) / len(uploaded_files)
                progress_bar.progress(progress)
            
            st.success(f"✅ Upload berhasil! {success_count} file tersimpan")
            
            if error_count > 0:
                st.error(f"❌ {error_count} file gagal diupload:")
                for msg in error_messages:
                    st.write(f"  • {msg}")
            
            st.balloons()

with tab2:
    st.subheader("📊 Statistik Data Training")
    
    # Get stats
    stats_data = []
    for category in CATEGORIES.keys():
        train_count = len(os.listdir(os.path.join(TRAIN_PATH, category))) if os.path.exists(os.path.join(TRAIN_PATH, category)) else 0
        val_count = len(os.listdir(os.path.join(VAL_PATH, category))) if os.path.exists(os.path.join(VAL_PATH, category)) else 0
        
        stats_data.append({
            "Kategori": CATEGORIES[category],
            "📚 Train": train_count,
            "✔️ Val": val_count,
            "Total": train_count + val_count
        })
    
    import pandas as pd
    df_stats = pd.DataFrame(stats_data)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.dataframe(df_stats, use_container_width=True, hide_index=True)
    
    with col2:
        total_train = df_stats["📚 Train"].sum()
        total_val = df_stats["✔️ Val"].sum()
        total_all = df_stats["Total"].sum()
        
        st.metric("📚 Total Train", total_train)
        st.metric("✔️ Total Val", total_val)
        st.metric("📊 Total Semua", total_all)

with tab3:
    st.subheader("📋 Kelola File per Kategori")
    
    selected_cat = st.selectbox("Pilih kategori:", list(CATEGORIES.values()), key="cat_select")
    category_key = [k for k, v in CATEGORIES.items() if v == selected_cat][0]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**📚 Training Data**")
        train_dir = os.path.join(TRAIN_PATH, category_key)
        if os.path.exists(train_dir):
            train_files = os.listdir(train_dir)
            st.write(f"Total file: {len(train_files)}")
            
            if train_files:
                for file in train_files[:10]:  # Show first 10
                    st.write(f"  • {file}")
                if len(train_files) > 10:
                    st.caption(f"... dan {len(train_files)-10} file lainnya")
                
                # Delete option
                if st.button("🗑️ Hapus Semua Training Data", key="del_train"):
                    try:
                        shutil.rmtree(train_dir)
                        os.makedirs(train_dir)
                        st.success("✅ Training data dihapus")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
    
    with col2:
        st.write("**✔️ Validation Data**")
        val_dir = os.path.join(VAL_PATH, category_key)
        if os.path.exists(val_dir):
            val_files = os.listdir(val_dir)
            st.write(f"Total file: {len(val_files)}")
            
            if val_files:
                for file in val_files[:10]:
                    st.write(f"  • {file}")
                if len(val_files) > 10:
                    st.caption(f"... dan {len(val_files)-10} file lainnya")
                
                # Delete option
                if st.button("🗑️ Hapus Semua Validation Data", key="del_val"):
                    try:
                        shutil.rmtree(val_dir)
                        os.makedirs(val_dir)
                        st.success("✅ Validation data dihapus")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

with tab4:
    st.subheader("⚙️ Pengaturan Training")
    
    st.info("💡 **Info Penting:**")
    st.markdown("""
    - Data training disimpan di folder: `dataset/images/train/`
    - Data validation disimpan di folder: `dataset/images/val/`
    - Kategori yang didukung:
      1. 🌿 Daun Sehat (Healthy)
      2. 🔴 Bacterial Blight
      3. 🟤 Brown Spot
      4. 🐜 Green Mite
      5. 🟢 Mosaic
    """)
    
    st.warning("⚠️ **Catatan Penting:**")
    st.markdown("""
    - Gunakan format gambar JPG atau PNG
    - Ukuran file maksimal per file: 10MB
    - Anda dapat upload hingga 100 file sekaligus
    - Pastikan gambar berkualitas tinggi dan jelas
    """)
    
    st.markdown("---")
    st.write("📞 **Bantuan:**")
    st.markdown("""
    Jika mengalami kendala dengan upload data:
    1. Periksa format file (JPG/PNG)
    2. Periksa ukuran file
    3. Pastikan kategori penyakit sudah benar
    4. Hubungi technical support jika perlu
    """)

st.markdown("---")
st.markdown(f"<p style='text-align: center; color: #1B5E20; font-size: 0.9em;'>Terakhir diupdate: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</p>", unsafe_allow_html=True)