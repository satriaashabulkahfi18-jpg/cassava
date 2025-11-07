# pages/03_Test_Model.py
import streamlit as st

# Must set page config FIRST
st.set_page_config(
    page_title="Test Model - Admin",
    page_icon="🧪",
    layout="wide"
)

from auth import require_login, require_admin, get_current_username
from navigation import create_navigation_sidebar, show_role_info, show_logout_button
from disease_recommendations import get_disease_info
import os
import tensorflow as tf
from tensorflow.keras.applications.vgg16 import preprocess_input
from PIL import Image
import numpy as np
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
    </style>
""", unsafe_allow_html=True)

# Back button in top left
col1, col2 = st.columns([1, 4])
with col1:
    if st.button("⬅️ Back", key="back_home_test"):
        st.switch_page("app.py")
with col2:
    st.empty()

st.markdown('<h1 class="section-title">🧪 Test Model</h1>', unsafe_allow_html=True)
st.markdown(f"Admin: **{get_current_username()}**")

# Categories - Urutan sesuai dengan model training (index 0-4)
CATEGORIES = ["bacterial_blight", "brown_spot", "green_mite", "daun_sehat", "mosaic"]
CATEGORY_LABELS = {
    "bacterial_blight": "🔴 Bacterial Blight",        # Index 0
    "brown_spot": "🟤 Brown Spot",                    # Index 1
    "green_mite": "🐜 Green Mite",                    # Index 2
    "daun_sehat": "🌿 Daun Sehat (Healthy)",         # Index 3
    "mosaic": "🟢 Mosaic"                              # Index 4
}

# Load model
@st.cache_resource
def load_model():
    try:
        model_path = "model/vgg16_multitask.h5"
        if os.path.exists(model_path):
            model = tf.keras.models.load_model(model_path)
            return model
    except Exception as e:
        st.error(f"Error loading model: {str(e)}")
    return None

# Tabs
tab1, tab2, tab3 = st.tabs(["🖼️ Test Single Image", "📊 Batch Testing", "📈 Model Info"])

with tab1:
    st.subheader("🖼️ Test Model dengan Single Image")
    
    uploaded_file = st.file_uploader(
        "Upload gambar untuk ditest:",
        type=["jpg", "jpeg", "png"],
        help="Gambar akan dianalisis oleh model"
    )
    
    if uploaded_file:
        # Display image
        col1, col2 = st.columns(2)
        
        with col1:
            image = Image.open(uploaded_file)
            st.image(image, caption="Gambar Diupload", use_container_width=True)
        
        with col2:
            st.write("📊 **Info File:**")
            st.write(f"Nama: {uploaded_file.name}")
            st.write(f"Size: {uploaded_file.size / 1024:.2f} KB")
            st.write(f"Type: {uploaded_file.type}")
        
        st.markdown("---")
        
        if st.button("🚀 Analisis Gambar", use_container_width=True):
            try:
                # Load model
                model = load_model()
                if model is None:
                    st.error("❌ Model tidak dapat dimuat")
                else:
                    # Preprocess image
                    image = Image.open(uploaded_file).convert('RGB')
                    image = image.resize((224, 224))
                    image_array = np.array(image, dtype='float32')
                    # Apply VGG16 ImageNet preprocessing (mean subtraction)
                    image_array = preprocess_input(image_array)
                    image_array = np.expand_dims(image_array, axis=0)
                    
                    # Make prediction
                    with st.spinner("Menganalisis gambar..."):
                        prediction = model.predict(image_array)
                    
                    # Get results
                    predicted_class = np.argmax(prediction[0])
                    confidence = float(prediction[0][predicted_class])
                    predicted_category = CATEGORIES[predicted_class]
                    predicted_label = CATEGORY_LABELS[predicted_category]
                    
                    # Display results
                    st.success(f"✅ Analisis Selesai!")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.metric("🏥 Prediksi", predicted_label)
                        st.metric("📊 Confidence", f"{confidence*100:.2f}%")
                    
                    with col2:
                        # Show all predictions
                        st.write("📈 **Confidence untuk setiap kategori:**")
                        for i, category in enumerate(CATEGORIES):
                            conf = float(prediction[0][i])
                            st.write(f"  {CATEGORY_LABELS[category]}: {conf*100:.2f}%")
                    
                    # Display disease recommendations
                    disease_info = get_disease_info(predicted_category)
                    if disease_info:
                        st.markdown("---")
                        st.subheader("💊 Rekomendasi Penanganan")
                        
                        # Severity and urgency
                        col1, col2 = st.columns(2)
                        with col1:
                            st.markdown(f"<div style='background-color: {disease_info['severity_color']}; color: white; padding: 15px; border-radius: 10px; text-align: center;'><strong>Tingkat Keparahan</strong><br>{disease_info['severity']}</div>", unsafe_allow_html=True)
                        with col2:
                            st.markdown(f"<div style='background-color: {disease_info['severity_color']}; color: white; padding: 15px; border-radius: 10px; text-align: center;'><strong>Urgensi</strong><br>{disease_info['tingkat_urgensi']}</div>", unsafe_allow_html=True)
                        
                        # Gejala
                        st.write("**🔍 Gejala:**")
                        for gejala in disease_info['gejala']:
                            st.write(f"• {gejala}")
                        
                        # Penanganan
                        st.write("**🔧 Penanganan:**")
                        for langkah in disease_info['penanganan']:
                            st.write(langkah)
                        
                        # Obat
                        if disease_info['obat_rekomendasi'][0]['nama'] != "Tidak ada obat antivirus" and disease_info['obat_rekomendasi'][0]['nama'] != "Tidak perlu pengobatan":
                            st.write("**💉 Obat yang Direkomendasikan:**")
                            for obat in disease_info['obat_rekomendasi']:
                                st.write(f"• {obat['nama']} - Dosis: {obat['dosis']}, Interval: {obat['interval']}")
                    
                    # Details
                    st.markdown("---")
                    with st.expander("📋 Detail Analisis"):
                        st.write(f"Timestamp: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
                        st.write(f"Kategori Terprediksi: {predicted_category}")
                        st.write(f"Tingkat Kepercayaan: {confidence*100:.4f}%")
                        
                        if confidence >= 0.75:
                            st.success("✅ Prediksi memiliki tingkat kepercayaan tinggi")
                        elif confidence >= 0.5:
                            st.warning("⚠️ Prediksi memiliki tingkat kepercayaan sedang")
                        else:
                            st.error("❌ Prediksi memiliki tingkat kepercayaan rendah")
            
            except Exception as e:
                st.error(f"❌ Error saat analisis: {str(e)}")

with tab2:
    st.subheader("📊 Batch Testing")
    
    st.info("Fitur untuk melakukan testing dengan multiple images sekaligus")
    
    uploaded_files = st.file_uploader(
        "Upload multiple gambar untuk batch testing:",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True,
        help="Anda dapat memilih multiple file sekaligus untuk testing batch"
    )
    
    if uploaded_files and st.button("🚀 Mulai Batch Testing", use_container_width=True):
        try:
            model = load_model()
            if model is None:
                st.error("❌ Model tidak dapat dimuat")
            else:
                results = []
                progress_bar = st.progress(0)
                
                for idx, file in enumerate(uploaded_files):
                    try:
                        # Load and preprocess
                        image = Image.open(file).convert('RGB')
                        image = image.resize((224, 224))
                        image_array = np.array(image, dtype='float32')
                        # Apply VGG16 ImageNet preprocessing (mean subtraction)
                        image_array = preprocess_input(image_array)
                        image_array = np.expand_dims(image_array, axis=0)
                        
                        # Predict
                        prediction = model.predict(image_array, verbose=0)
                        predicted_class = np.argmax(prediction[0])
                        confidence = float(prediction[0][predicted_class])
                        
                        results.append({
                            "File": file.name,
                            "Prediksi": CATEGORY_LABELS[CATEGORIES[predicted_class]],
                            "Confidence": f"{confidence*100:.2f}%",
                            "Status": "✅ Sukses"
                        })
                    except Exception as e:
                        results.append({
                            "File": file.name,
                            "Prediksi": "N/A",
                            "Confidence": "N/A",
                            "Status": f"❌ Error: {str(e)}"
                        })
                    
                    progress = (idx + 1) / len(uploaded_files)
                    progress_bar.progress(progress)
                
                # Show results
                import pandas as pd
                df_results = pd.DataFrame(results)
                st.dataframe(df_results, use_container_width=True, hide_index=True)
                
                # Download results
                csv = df_results.to_csv(index=False)
                st.download_button(
                    label="📥 Download Hasil (CSV)",
                    data=csv,
                    file_name=f"batch_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        except Exception as e:
            st.error(f"❌ Error saat batch testing: {str(e)}")

with tab3:
    st.subheader("📈 Informasi Model")
    
    try:
        model = load_model()
        if model:
            st.success("✅ Model berhasil dimuat")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Model Name", "VGG Cassava Disease Detection")
                st.metric("Input Size", "224 x 224 px")
                st.metric("Total Layers", len(model.layers))
            
            with col2:
                st.metric("Output Classes", len(CATEGORIES))
                st.metric("Model Status", "Aktif")
                st.metric("Last Updated", "See model file")
            
            st.markdown("---")
            st.write("**📋 Kategori Penyakit yang Didukung:**")
            for i, category in enumerate(CATEGORIES, 1):
                st.write(f"{i}. {CATEGORY_LABELS[category]}")
            
            st.markdown("---")
            st.write("**📊 Model Architecture Summary:**")
            
            with st.expander("Lihat detail model"):
                model.summary(print_fn=lambda x: st.text(x))
        
        else:
            st.error("❌ Model tidak dapat dimuat")
            st.info("Pastikan file model ada di: c:\\Users\\Acer\\cassava\\model\\vgg16_multitaks.h5")
    
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")

st.markdown("---")
st.markdown(f"<p style='text-align: center; color: #1B5E20; font-size: 0.9em;'>Terakhir diakses: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</p>", unsafe_allow_html=True)