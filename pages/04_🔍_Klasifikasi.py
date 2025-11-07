# pages/04_Klasifikasi.py
import streamlit as st

# Must set page config FIRST
st.set_page_config(
    page_title="Deteksi Penyakit - Cassava Detection",
    page_icon="🔍",
    layout="wide"
)

from auth import require_login, get_current_user_id, get_current_username
from navigation import create_navigation_sidebar, show_role_info, show_logout_button
from database import save_analysis
from responsive_ui import apply_responsive_theme, responsive_hero, add_footer
from disease_recommendations import get_disease_info
from cassava_leaf_characteristics import CassavaLeafAnalyzer
import os
import tensorflow as tf
from tensorflow.keras.applications.vgg16 import preprocess_input
from PIL import Image
import numpy as np
import pandas as pd
from datetime import datetime
import json

# Authentication checks
require_login()

# Setup navigation
create_navigation_sidebar()
show_role_info()
show_logout_button()

# Apply responsive theme
apply_responsive_theme()

# Categories - Model outputs 6 classes (index 0-5) - sesuai urutan training
CATEGORIES = [
    "bacterial_blight",      # 0
    "brown_spot",            # 1
    "bukan_daun_singkong",   # 2
    "daun_sehat",            # 3
    "green_mite",            # 4
    "mosaic",                # 5
]
CATEGORY_LABELS = {
    "bacterial_blight": "🔴 Bacterial Blight",
    "brown_spot": "🟤 Brown Spot",
    "green_mite": "🐜 Green Mite",
    "daun_sehat": "🌿 Daun Sehat (Healthy Leaf)",
    "mosaic": "🟢 Mosaic",
    "bukan_daun_singkong": "❌ Bukan Daun Singkong"
}

CATEGORY_DESCRIPTIONS = {
    "bukan_daun_singkong": "Gambar yang diupload bukan merupakan daun singkong. Sistem hanya dapat mendeteksi penyakit pada daun singkong.",
    "daun_sehat": "Daun singkong dalam kondisi sehat tanpa penyakit. Daun tampak hijau segar, tidak ada bercak atau kerusakan yang terlihat. Kondisi ini menunjukkan tanaman dalam keadaan optimal dan tidak memerlukan perawatan khusus.",
    "bacterial_blight": "Penyakit bercak bakteri yang menyebabkan kerusakan daun. Ditandai dengan bercak basah berwarna coklat atau hitam yang dapat menyebar dengan cepat. Penyakit ini disebabkan oleh bakteri Xanthomonas axonopodis dan dapat mengurangi produktivitas tanaman hingga 50%.",
    "brown_spot": "Penyakit bintik coklat pada daun singkong. Ditandai dengan bintik-bintik coklat kecil yang dapat membesar dan menyebabkan daun mengering. Penyakit ini disebabkan oleh jamur Cercospora henningsii dan berkembang pesat dalam kondisi lembab.",
    "green_mite": "Kerusakan akibat serangan tungau hijau. Tungau ini menghisap cairan daun sehingga menyebabkan daun menjadi kuning dan kering. Serangan berat dapat menyebabkan defoliasi total dan mengurangi hasil panen secara signifikan.",
    "mosaic": "Penyakit mosaik yang menyebabkan pola tidak teratur pada daun. Ditandai dengan pola kuning-hijau yang tidak teratur, daun menjadi keriput dan pertumbuhan tanaman terhambat. Penyakit ini disebabkan oleh virus dan tidak dapat diobati dengan pestisida kimia."
}

# Load model
@st.cache_resource
def load_model():
    try:
        # Use relative path for deployment compatibility
        model_path = "model/vgg16_multitask.h5"

        if os.path.exists(model_path):
            model = tf.keras.models.load_model(model_path)
            return model
        else:
            st.error("❌ Model file not found at specified location")
            st.error(f"Expected location: {model_path}")
            return None

    except Exception as e:
        st.error(f"❌ Error loading model: {str(e)}")
        return None

# Back button in top left
col1, col2 = st.columns([1, 4])
with col1:
    if st.button("⬅️ Back", key="back_home_classify"):
        st.switch_page("app.py")
with col2:
    st.empty()

# Hero section
responsive_hero("Deteksi Penyakit Daun Singkong", "Unggah gambar daun singkong Anda untuk mendapatkan diagnosis cepat dan akurat", emoji="🔍")

# Quick guide section
st.markdown("""
<div style='background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%); border: 2px solid #4caf50; border-radius: 15px; padding: 20px; margin: 15px 0;'>
    <h3 style='color: #1b5e20; margin: 0 0 15px 0; display: flex; align-items: center;'>
        🚀 <span style='margin-left: 10px;'>Panduan Cepat</span>
    </h3>
    <div style='display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;'>
        <div style='background: rgba(255,255,255,0.8); padding: 15px; border-radius: 10px; border-left: 4px solid #4caf50;'>
            <strong style='color: #2e7d32;'>1️⃣ Upload Gambar</strong><br>
            <span style='color: #424242; font-size: 0.9em;'>Pilih gambar daun singkong dari galeri</span>
        </div>
        <div style='background: rgba(255,255,255,0.8); padding: 15px; border-radius: 10px; border-left: 4px solid #4caf50;'>
            <strong style='color: #2e7d32;'>2️⃣ Klik Analisis</strong><br>
            <span style='color: #424242; font-size: 0.9em;'>Tekan tombol "Analisis Sekarang"</span>
        </div>
        <div style='background: rgba(255,255,255,0.8); padding: 15px; border-radius: 10px; border-left: 4px solid #4caf50;'>
            <strong style='color: #2e7d32;'>3️⃣ Lihat Hasil</strong><br>
            <span style='color: #424242; font-size: 0.9em;'>Dapatkan diagnosis dan rekomendasi</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Main layout - Responsive columns
col1, col2 = st.columns([1, 1])  # Equal columns - will auto-stack on mobile

with col1:
    st.subheader("📤 Upload Gambar Daun Singkong")
    st.markdown("Silakan upload gambar daun singkong yang ingin dianalisis:")
    
    uploaded_file = st.file_uploader(
        "Pilih file gambar daun singkong (JPG, PNG, JPEG)",
        type=["jpg", "jpeg", "png"],
        help="Ukuran maksimal: 10MB per file. Pastikan gambar menunjukkan daun singkong yang jelas."
    )

with col2:
    # Compact guide with expandable detailed guide
    st.subheader("📋 Panduan Cepat")

    st.markdown("""
    **🎯 Sistem dapat mendeteksi:**
    - ✅ Daun Sehat | 🔴 Bacterial Blight
    - 🟤 Brown Spot | 🐜 Green Mite
    - 🟢 Mosaic | ❌ Bukan Daun Singkong
    """)

    st.markdown("""
    **💡 Tips Singkat:**
    - 📸 Foto close-up daun singkong
    - ☀️ Pencahayaan cukup terang
    - 🎯 Fokus pada daun utuh
    - ⚡ Hasil dalam 2-5 detik
    """)

    # Expandable comprehensive guide
    with st.expander("📖 **Panduan Lengkap - Klik untuk Detail**", expanded=False):
        # System capabilities
        st.markdown("### 🎯 Kemampuan Sistem")
        st.markdown("""
        Sistem canggih ini dapat mendeteksi:
        - ✅ **Daun Sehat** - Kondisi normal daun singkong
        - 🔴 **Bacterial Blight** - Penyakit bercak bakteri
        - 🟤 **Brown Spot** - Bintik coklat pada daun
        - 🐜 **Green Mite** - Serangan tungau hijau
        - 🟢 **Mosaic** - Penyakit mosaik virus
        - ❌ **Bukan Daun Singkong** - Objek lain yang terdeteksi
        """)

        # Best practices
        st.markdown("### 💡 Tips untuk Hasil Terbaik")
        tips_col1, tips_col2 = st.columns(2)
        with tips_col1:
            st.markdown("""
            **📸 Kualitas Gambar:**
            - Resolusi minimum 224x224 piksel
            - Format: JPG, PNG, JPEG
            - Ukuran maksimal: 10MB

            **☀️ Pencahayaan:**
            - Cahaya cukup terang
            - Pencahayaan merata
            - Hindari bayangan berlebih
            """)
        with tips_col2:
            st.markdown("""
            **🎯 Komposisi:**
            - Fokus pada daun singkong
            - Minimal setengah daun terlihat
            - Boleh ada objek lain di sekitar

            **🔍 Detail:**
            - Daun utuh lebih baik
            - Hindari gambar blur
            - Jarak fokus optimal
            """)

        # FAQ section
        st.markdown("### ❓ Pertanyaan Umum")
        with st.expander("Apakah sistem bisa mendeteksi penyakit pada gambar kompleks?"):
            st.markdown("""
            ✅ **Ya!** Sistem menggunakan teknologi canggih yang dapat:
            - Mengabaikan background (tanah, pohon, dll)
            - Fokus hanya pada daun singkong
            - Mendeteksi penyakit meski ada objek lain
            """)

        with st.expander("Berapa lama waktu analisis?"):
            st.markdown("""
            ⚡ **Sangat cepat!** Hanya 2-5 detik untuk:
            - Memproses gambar
            - Menganalisis dengan teknologi canggih
            - Memberikan diagnosis lengkap
            """)

        with st.expander("Apakah hasil 100% akurat?"):
            st.markdown("""
            🎯 **Tingkat akurasi tinggi** (80-95%) tergantung:
            - Kualitas gambar yang diupload
            - Kejelasan gejala penyakit
            - Kondisi pencahayaan gambar
            """)

        # Contact info
        st.markdown("### 📞 Bantuan")
        st.markdown("""
        Jika mengalami kesulitan:
        - Pastikan gambar berkualitas baik
        - Coba ambil foto dari sudut berbeda
        - Gunakan pencahayaan yang lebih baik
        - Hubungi admin jika masalah berlanjut
        """)

st.markdown("---")

if uploaded_file:
    # Display uploaded image
    image = Image.open(uploaded_file)
    st.image(image, caption="Gambar yang diupload", use_container_width=True)

    # Segmentation removed - model handles everything internally
    use_segmentation = False

    st.markdown("---")

    # Analyze button
    if st.button("🚀 Analisis Sekarang", use_container_width=True, key="analyze_btn"):
        try:
            model = load_model()
            if model is None:
                st.error("❌ Model tidak dapat dimuat. Hubungi administrator.")
                st.stop()
            else:
                # Pure model preprocessing - let the model handle everything
                original_image = Image.open(uploaded_file).convert('RGB')

                # Basic image validation
                width, height = original_image.size
                if width < 100 or height < 100:
                    st.error("❌ Gambar terlalu kecil! Minimum resolusi 100x100 piksel.")
                    st.stop()
                if width > 4000 or height > 4000:
                    st.error("❌ Gambar terlalu besar! Maksimum resolusi 4000x4000 piksel.")
                    st.stop()

                # Standard preprocessing for your trained model
                image_rgb = original_image

                # Resize to match your model's expected input size
                image_rgb = image_rgb.resize((224, 224), Image.Resampling.LANCZOS)

                # Convert to array
                image_array = np.array(image_rgb, dtype='float32')

                # Apply VGG16 ImageNet preprocessing (mean subtraction) - matches your training
                image_array = preprocess_input(image_array)
                image_array = np.expand_dims(image_array, axis=0)

                # Normalize pixel values to 0-1 range - matches your training preprocessing
                image_array = image_array / 255.0

                # Use your trained model for pure classification
                with st.spinner("🔄 Menganalisis gambar dengan model deep learning..."):
                    prediction = model.predict(image_array, verbose=0)

                # ✅ ENHANCED MODEL PREDICTION HANDLING
                # Support for both single-task and multi-task models

                if isinstance(prediction, (list, tuple)) and len(prediction) == 2:
                    # MULTI-TASK MODEL: Dual outputs [disease_pred, binary_pred]
                    disease_pred, binary_pred = prediction

                    # Task 1: Disease Classification (6 classes)
                    disease_pred_array = np.array(disease_pred[0])
                    predicted_class = int(np.argmax(disease_pred_array))
                    confidence = float(np.max(disease_pred_array))
                    predicted_category = CATEGORIES[predicted_class]
                    predicted_label = CATEGORY_LABELS[predicted_category]
                    prediction_array = disease_pred_array  # For compatibility

                    # Task 2: Binary Classification (Cassava vs Non-Cassava)
                    binary_pred_array = np.array(binary_pred[0])
                    binary_class = int(np.argmax(binary_pred_array))
                    binary_confidence = float(np.max(binary_pred_array))
                    binary_classes = ['cassava', 'non_cassava']
                    binary_prediction = binary_classes[binary_class]
                    binary_predictions = {
                        'cassava': float(binary_pred_array[0]),
                        'non_cassava': float(binary_pred_array[1])
                    }

                    # Store predictions for display
                    st.session_state['binary_prediction'] = binary_prediction
                    st.session_state['binary_confidence'] = binary_confidence
                    st.session_state['binary_predictions'] = binary_predictions
                    st.session_state['disease_predictions'] = {
                        CATEGORIES[i]: float(disease_pred[0][i]) for i in range(len(CATEGORIES))
                    }

                else:
                    # SINGLE OUTPUT MODEL (Standard classification)
                    if isinstance(prediction, (list, tuple)):
                        prediction_array = prediction[0]
                    else:
                        prediction_array = prediction

                    # Pure Model-Based Classification
                    if len(prediction_array) == 6:
                        # 6-class model (includes non-cassava)
                        predicted_class = int(np.argmax(prediction_array))
                        confidence = float(np.max(prediction_array))
                        predicted_category = CATEGORIES[predicted_class]
                        predicted_label = CATEGORY_LABELS[predicted_category]

                    elif len(prediction_array) == 5:
                        # 5-class legacy model (cassava diseases only)
                        predicted_class = int(np.argmax(prediction_array))
                        confidence = float(np.max(prediction_array))
                        predicted_category = CATEGORIES[predicted_class]
                        predicted_label = CATEGORY_LABELS[predicted_category]

                    else:
                        st.error(f"❌ Model output: {len(prediction_array)} classes (expected: 5 or 6 classes)")
                        st.error("Model tidak kompatibel. Hubungi administrator.")
                        st.stop()

                # Enhanced Decision Logic: Prioritize multi-task binary classification
                if 'binary_prediction' in st.session_state:
                    # Use multi-task model's binary classification result
                    final_is_cassava = st.session_state['binary_prediction'] == 'cassava'
                else:
                    # Fallback to single-task model logic
                    final_is_cassava = predicted_category != "bukan_daun_singkong"

                # Determine if it's cassava or not based on enhanced logic
                if not final_is_cassava:
                    # Simple, clean rejection message
                    st.error("❌ **Bukan Daun Singkong**")
                    st.warning("Sistem mendeteksi bahwa gambar yang diupload bukan merupakan daun singkong.")
                    st.info("💡 **Tips:** Pastikan gambar menunjukkan daun singkong yang jelas dan fokus.")

                    # Simple tips section
                    st.markdown("### 💡 Tips untuk Hasil Terbaik")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("• 📸 Gunakan foto close-up daun singkong")
                        st.markdown("• ☀️ Pastikan pencahayaan cukup terang")
                    with col2:
                        st.markdown("• 🎯 Fokus pada daun yang utuh")
                        st.markdown("• 🌿 Hindari background yang ramai")

                    # Simple technical details
                    with st.expander("🔍 **Detail Teknis**"):
                        st.metric("Confidence Deteksi", f"{confidence*100:.1f}%")
                        st.metric("Status", "Objek Lain Terdeteksi")
                        st.info("💡 Upload gambar daun singkong yang lebih jelas")

                    # Simple call-to-action
                    st.success("📷 **Upload gambar daun singkong yang jelas untuk diagnosis yang akurat!**")

                    st.stop()

                else:
                    # This IS a cassava leaf - proceed with disease analysis
                    # predicted_category and predicted_label are already set above

                    # Result card - Responsive layout
                    st.markdown('<div class="result-card">', unsafe_allow_html=True)

                    col1, col2 = st.columns([1, 1])  # Equal columns for responsiveness

                    with col1:
                        st.markdown(f"## 🏥 Hasil Diagnosa:")
                        st.markdown(f"### {predicted_label}")

                        # Confidence color coding
                        if confidence >= 0.75:
                            conf_class = "confidence-high"
                            status = "✅ TINGGI"
                        elif confidence >= 0.5:
                            conf_class = "confidence-medium"
                            status = "⚠️ SEDANG"
                        else:
                            conf_class = "confidence-low"
                            status = "❌ RENDAH"

                        st.markdown(f"**Tingkat Kepercayaan:** <span class='{conf_class}'>{confidence*100:.2f}%</span> ({status})", unsafe_allow_html=True)

                    with col2:
                        # Remove confidence score display as requested
                        st.metric("Status", "✅ Analisis Selesai")

                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    
                    # Auto-save analysis to database (only for cassava leaves with confidence >= 80%)
                    if predicted_category != "bukan_daun_singkong" and confidence >= 0.8:
                        try:
                            user_id = get_current_user_id()

                            # Prepare details with improved cassava detection info
                            details = {
                                "all_predictions": {
                                    CATEGORY_LABELS[CATEGORIES[i]]: float(prediction_array[i])
                                    for i in range(min(len(CATEGORIES), len(prediction_array)))
                                },
                                "analyzed_at": datetime.now().isoformat(),
                                "is_cassava_leaf": True,
                                "segmentation_used": use_segmentation,
                                "model_direct_detection": {
                                    "model_classes": len(prediction_array),
                                    "detection_logic": "model_direct_prediction",
                                    "model_handles_everything": True,
                                    "preprocessing": {
                                        "image_size": f"{width}x{height}",
                                        "processed_size": "224x224"
                                    }
                                }
                            }
                            
                            # ✅ Add binary classification results if available
                            if 'binary_prediction' in st.session_state:
                                details["binary_classification"] = {
                                    "prediction": st.session_state.get('binary_prediction'),
                                    "confidence": st.session_state.get('binary_confidence'),
                                    "predictions": st.session_state.get('binary_predictions', {})
                                }
                                details["disease_classification"] = st.session_state.get('disease_predictions', {})

                            # Auto save to database
                            save_analysis(
                                user_id=user_id,
                                image_filename=uploaded_file.name,
                                prediction=predicted_label,
                                confidence=confidence,
                                details=json.dumps(details)
                            )

                            st.success("✅ Hasil analisis otomatis tersimpan di riwayat!")
                        except Exception as e:
                            st.warning(f"⚠️ Gagal auto-save: {str(e)}")
                    
                    # Description & Recommendations (always show for cassava leaves)
                    if predicted_category != "bukan_daun_singkong":
                        st.markdown("---")
                        st.subheader("📖 Deskripsi Penyakit")
                        st.info(f"**{predicted_label}**\n\n{CATEGORY_DESCRIPTIONS[predicted_category]}")

                        # Get disease recommendations
                        disease_info = get_disease_info(predicted_category)

                        if disease_info:
                            st.markdown("---")
                            st.subheader("💊 Rekomendasi Penanganan Penyakit")

                            # Severity badge
                            col1, col2, col3 = st.columns([1, 1, 1])
                            with col1:
                                st.markdown(f"### Tingkat Keparahan")
                                st.markdown(f"<div style='background-color: {disease_info['severity_color']}; color: white; padding: 10px; border-radius: 10px; text-align: center; font-weight: bold;'>{disease_info['severity']}</div>", unsafe_allow_html=True)

                            with col2:
                                st.markdown(f"### Tingkat Urgensi")
                                st.markdown(f"<div style='background-color: {disease_info['severity_color']}; color: white; padding: 10px; border-radius: 10px; text-align: center; font-weight: bold;'>{disease_info['tingkat_urgensi']}</div>", unsafe_allow_html=True)

                            with col3:
                                st.markdown(f"### Estimasi Pemulihan")
                                st.markdown(f"<div style='background-color: #2E7D32; color: white; padding: 10px; border-radius: 10px; text-align: center; font-weight: bold;'>{disease_info['waktu_pemulihan']}</div>", unsafe_allow_html=True)

                            # Gejala
                            st.markdown("---")
                            st.subheader("🔍 Gejala yang Terlihat")
                            for gejala in disease_info['gejala']:
                                st.markdown(f"• {gejala}")

                            # Penanganan
                            st.markdown("---")
                            st.subheader("🔧 Langkah Penanganan")
                            for langkah in disease_info['penanganan']:
                                st.markdown(f"**{langkah}**")

                            # Obat yang Direkomendasikan
                            st.markdown("---")
                            st.subheader("💉 Obat/Pestisida yang Direkomendasikan")

                            if disease_info['obat_rekomendasi'][0]['nama'] == "Tidak ada obat antivirus":
                                st.warning("⚠️ Penyakit ini adalah penyakit virus yang tidak dapat diobati. Solusi utama adalah dengan menghilangkan tanaman terinfeksi dan mencegah penyebaran ke tanaman lain.")
                            elif disease_info['obat_rekomendasi'][0]['nama'] == "Tidak perlu pengobatan":
                                st.success("✅ Daun dalam kondisi sehat - tidak perlu pengobatan. Lanjutkan pemantauan dan perawatan preventif.")
                            else:
                                col1, col2, col3 = st.columns(3)
                                for idx, obat in enumerate(disease_info['obat_rekomendasi']):
                                    cols = [col1, col2, col3]
                                    with cols[idx % 3]:
                                        st.markdown(f"""
                                        <div style='background-color: #f1f8f4; border-left: 4px solid #2E7D32; padding: 15px; border-radius: 8px; margin: 10px 0;'>
                                            <h4 style='color: #1B5E20; margin-top: 0;'>{obat['nama']}</h4>
                                            <p style='margin: 5px 0; color: #1B5E20;'><strong>Dosis:</strong> {obat['dosis']}</p>
                                            <p style='margin: 5px 0; color: #1B5E20;'><strong>Interval:</strong> {obat['interval']}</p>
                                        </div>
                                        """, unsafe_allow_html=True)

                            # Pencegahan
                            st.markdown("---")
                            st.subheader("🛡️ Cara Pencegahan")
                            for cara in disease_info['pencegahan']:
                                st.markdown(f"• {cara}")

                    
                    # Download result
                    col1, col2 = st.columns(2)
                    with col1:
                        # Generate report
                        report = f"""
LAPORAN ANALISIS PENYAKIT DAUN SINGKONG
========================================

Waktu Analisis: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
User: {get_current_username()}
File Gambar: {uploaded_file.name}

HASIL DIAGNOSA:
---------------
Penyakit Terdeteksi: {predicted_label}
Tingkat Kepercayaan: {confidence*100:.2f}%
Deskripsi: {CATEGORY_DESCRIPTIONS[predicted_category]}

ANALISIS LENGKAP:
-----------------
"""
                        for i, category in enumerate(CATEGORIES):
                            if i < len(prediction_array):
                                conf = float(prediction_array[i])
                                report += f"{CATEGORY_LABELS[category]}: {conf*100:.2f}%\n"
                            else:
                                report += f"{CATEGORY_LABELS[category]}: N/A\n"
                        
                            report += f"\nCATATAN: Tidak ada catatan tambahan\n"
                        
                        st.download_button(
                            label="📥 Download Laporan (TXT)",
                            data=report,
                            file_name=f"analisis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                            mime="text/plain"
                        )
                    
                    with col2:
                        # Download image with result
                        st.download_button(
                            label="📥 Download Gambar",
                            data=uploaded_file.getvalue(),
                            file_name=uploaded_file.name,
                            mime=uploaded_file.type
                        )
        
        except Exception as e:
            st.error(f"❌ Error saat analisis: {str(e)}")
            st.warning("Silakan coba upload gambar lagi atau hubungi administrator")

else:
    # Enhanced welcome message with more guidance
    st.markdown("""
    <div style='text-align: center; background: linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%); border: 2px solid #9c27b0; border-radius: 20px; padding: 30px; margin: 20px 0; box-shadow: 0 8px 32px rgba(156, 39, 176, 0.2);'>
        <div style='font-size: 4em; margin-bottom: 15px;'>🌿</div>
        <h2 style='color: #7b1fa2; margin: 0 0 15px 0; font-size: 2em;'>Selamat Datang di Sistem Deteksi Penyakit Daun Singkong</h2>
        <p style='color: #6a1b9a; margin: 0 0 20px 0; font-size: 1.2em; line-height: 1.6;'>
            Sistem canggih untuk diagnosis penyakit daun singkong secara cepat dan akurat
        </p>
        <div style='background: rgba(255,255,255,0.9); padding: 20px; border-radius: 15px; display: inline-block;'>
            <h3 style='color: #4a148c; margin: 0 0 15px 0;'>📤 Cara Memulai:</h3>
            <div style='text-align: left; max-width: 400px; margin: 0 auto;'>
                <p style='margin: 10px 0; color: #4a148c;'><strong>1.</strong> Klik tombol "Browse files" di atas</p>
                <p style='margin: 10px 0; color: #4a148c;'><strong>2.</strong> Pilih gambar daun singkong dari galeri</p>
                <p style='margin: 10px 0; color: #4a148c;'><strong>3.</strong> Klik "Analisis Sekarang" dan tunggu hasil</p>
                <p style='margin: 10px 0; color: #4a148c;'><strong>4.</strong> Dapatkan diagnosis lengkap dengan rekomendasi</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Additional features showcase
    st.markdown("### ✨ Fitur Unggulan Sistem")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%); padding: 20px; border-radius: 15px; border: 2px solid #4caf50; text-align: center; height: 200px;'>
            <div style='font-size: 2.5em; margin-bottom: 10px;'>🤖</div>
            <h4 style='color: #2e7d32; margin: 0 0 10px 0;'>Teknologi Canggih</h4>
            <p style='color: #1b5e20; margin: 0; font-size: 0.9em;'>Sistem deteksi modern untuk akurasi tinggi</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%); padding: 20px; border-radius: 15px; border: 2px solid #ff9800; text-align: center; height: 200px;'>
            <div style='font-size: 2.5em; margin-bottom: 10px;'>⚡</div>
            <h4 style='color: #e65100; margin: 0 0 10px 0;'>Super Cepat</h4>
            <p style='color: #bf360c; margin: 0; font-size: 0.9em;'>Hasil diagnosis dalam hitungan detik</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #fce4ec 0%, #f8bbd9 100%); padding: 20px; border-radius: 15px; border: 2px solid #e91e63; text-align: center; height: 200px;'>
            <div style='font-size: 2.5em; margin-bottom: 10px;'>📋</div>
            <h4 style='color: #c2185b; margin: 0 0 10px 0;'>Rekomendasi Lengkap</h4>
            <p style='color: #880e4f; margin: 0; font-size: 0.9em;'>Panduan penanganan dan pencegahan penyakit</p>
        </div>
        """, unsafe_allow_html=True)

    # Statistics showcase
    st.markdown("### 📊 Dampak Sistem")
    stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)

    with stat_col1:
        st.metric("🎯 Akurasi", "85-95%")
    with stat_col2:
        st.metric("⚡ Kecepatan", "< 5 detik")
    with stat_col3:
        st.metric("🔍 Penyakit", "5 Jenis")
    with stat_col4:
        st.metric("📱 Platform", "Web Modern")

    # Call to action
    st.markdown("""
    <div style='text-align: center; margin: 30px 0;'>
        <div style='background: linear-gradient(135deg, #4caf50 0%, #2e7d32 100%); color: white; padding: 25px; border-radius: 20px; display: inline-block; box-shadow: 0 8px 32px rgba(76, 175, 80, 0.3);'>
            <h2 style='margin: 0 0 15px 0; color: white; font-size: 1.8em;'>🚀 Siap Menggunakan Sistem?</h2>
            <p style='margin: 0 0 20px 0; opacity: 0.9; font-size: 1.1em;'>Upload gambar daun singkong Anda sekarang juga!</p>
            <div style='font-size: 3em;'>📷</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Footer
add_footer()