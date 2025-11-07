# pages/05_Riwayat_Klasifikasi.py
import streamlit as st

# Must set page config FIRST
st.set_page_config(
    page_title="Riwayat Deteksi",
    page_icon="📈",
    layout="wide"
)

from auth import require_login, get_current_user_id, get_current_username, is_admin, get_current_role
from navigation import create_navigation_sidebar, show_role_info, show_logout_button
from database import get_user_history, get_recent_activities
import pandas as pd
from datetime import datetime
import json

# Authentication checks
require_login()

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
    if st.button("⬅️ Back", key="back_home_history"):
        st.switch_page("app.py")
with col2:
    st.empty()

st.markdown('<h1 class="section-title">📈 Riwayat Klasifikasi</h1>', unsafe_allow_html=True)

# Get current user role
current_role = get_current_role()
username = get_current_username()

if current_role == 'admin':
    st.info("👑 Anda melihat data sebagai ADMIN - Semua aktivitas sistem terlihat")
    
    tab1, tab2, tab3 = st.tabs(["📊 Semua Aktivitas", "👥 Per User", "📥 Export Data"])
    
    with tab1:
        st.subheader("📊 Aktivitas Klasifikasi Semua User")
        
        # Get all activities
        activities = get_recent_activities(limit=100)
        
        if activities:
            df = pd.DataFrame(activities)
            
            # Format data
            df['confidence_pct'] = df['confidence'].apply(lambda x: f"{x*100:.2f}%")
            df['analysis_date'] = pd.to_datetime(df['analysis_date']).dt.strftime('%d/%m/%Y %H:%M')
            
            # Display filters
            col1, col2, col3 = st.columns(3)
            
            with col1:
                search_user = st.text_input("Cari user:", "")
            with col2:
                search_disease = st.multiselect("Filter penyakit:", df['prediction'].unique() if not df.empty else [])
            with col3:
                min_confidence = st.slider("Min Confidence:", 0.0, 1.0, 0.0)
            
            # Filter data
            filtered_df = df.copy()

            if search_user:
                filtered_df = filtered_df[filtered_df['username'].str.contains(search_user, case=False)]

            if search_disease:
                filtered_df = filtered_df[filtered_df['prediction'].isin(search_disease)]

            filtered_df = filtered_df[filtered_df['confidence'] >= min_confidence]

            # Exclude "bukan_daun_singkong" predictions
            filtered_df = filtered_df[filtered_df['prediction'] != '❌ Bukan Daun Singkong']
            
            # Display table
            display_df = filtered_df[['username', 'prediction', 'confidence_pct', 'analysis_date', 'email']]
            display_df.columns = ['👤 User', '🏥 Prediksi', '📊 Confidence', '📅 Waktu', '📧 Email']
            
            st.dataframe(display_df, use_container_width=True, hide_index=True)
            
            # Statistics
            st.markdown("---")
            st.subheader("📊 Statistik")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Klasifikasi", len(filtered_df))
            with col2:
                st.metric("Unique Users", filtered_df['username'].nunique() if not filtered_df.empty else 0)
            with col3:
                avg_confidence = filtered_df['confidence'].mean() if not filtered_df.empty else 0
                st.metric("Avg Confidence", f"{avg_confidence*100:.2f}%")
            with col4:
                st.metric("Total User Activities", len(df))
        
        else:
            st.info("📊 Belum ada aktivitas klasifikasi")
    
    with tab2:
        st.subheader("👥 Riwayat Per User")
        
        # Get all users
        all_users = set()
        if activities:
            df_temp = pd.DataFrame(activities)
            all_users = set(df_temp['username'].unique())
        
        if all_users:
            selected_user = st.selectbox("Pilih user:", sorted(list(all_users)))
            
            # Get user activities
            user_activities = [a for a in activities if a['username'] == selected_user]
            
            if user_activities:
                df_user = pd.DataFrame(user_activities)
                df_user['confidence_pct'] = df_user['confidence'].apply(lambda x: f"{x*100:.2f}%")
                df_user['analysis_date'] = pd.to_datetime(df_user['analysis_date']).dt.strftime('%d/%m/%Y %H:%M')
                
                display_df = df_user[['prediction', 'confidence_pct', 'analysis_date', 'image_filename']]
                display_df.columns = ['🏥 Prediksi', '📊 Confidence', '📅 Waktu', '🖼️ File']
                
                st.dataframe(display_df, use_container_width=True, hide_index=True)
                
                # User stats
                st.markdown("---")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Total Analisis", len(df_user))
                with col2:
                    avg_conf = df_user['confidence'].mean()
                    st.metric("Avg Confidence", f"{avg_conf*100:.2f}%")
                with col3:
                    st.metric("Last Analysis", df_user.iloc[0]['analysis_date'] if len(df_user) > 0 else "N/A")
            
            else:
                st.info(f"📋 User '{selected_user}' belum memiliki riwayat klasifikasi")
        
        else:
            st.info("👥 Tidak ada user yang memiliki riwayat")
    
    with tab3:
        st.subheader("📥 Export Data")
        
        if activities:
            df = pd.DataFrame(activities)
            
            # Export all data
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Format CSV:**")
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download All Data (CSV)",
                    data=csv,
                    file_name=f"semua_aktivitas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            
            with col2:
                st.write("**Format Excel:**")
                
                # Create Excel file in memory
                from io import BytesIO
                excel_buffer = BytesIO()
                with pd.ExcelWriter(excel_buffer, engine='openpyxl') as excel_writer:
                    df.to_excel(excel_writer, sheet_name='Aktivitas', index=False)
                
                excel_buffer.seek(0)
                st.download_button(
                    label="📥 Download All Data (Excel)",
                    data=excel_buffer.getvalue(),
                    file_name=f"semua_aktivitas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
        
        else:
            st.info("📊 Tidak ada data untuk diexport")

else:  # User role
    st.success(f"📊 Riwayat Klasifikasi Anda - {username}")
    
    # Get user history
    user_id = get_current_user_id()
    history = get_user_history(user_id, limit=50)
    
    if history:
        # Display history
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.subheader("📋 Hasil Klasifikasi Saya")
        
        with col2:
            if st.button("🔄 Refresh", use_container_width=True):
                st.rerun()
        
        # Format data
        history_data = []
        for item in history:
            try:
                details = json.loads(item['details']) if isinstance(item['details'], str) else item['details']
                notes = details.get('notes', '') if details else ''
            except:
                notes = ''
            
            history_data.append({
                '🖼️ Gambar': item['image_filename'],
                '🏥 Penyakit': item['prediction'],
                '📊 Confidence': f"{item['confidence']*100:.2f}%",
                '📅 Waktu': datetime.fromisoformat(item['analysis_date']).strftime('%d/%m/%Y %H:%M'),
                '📝 Catatan': notes[:50] + '...' if len(notes) > 50 else notes
            })
        
        df_history = pd.DataFrame(history_data)
        st.dataframe(df_history, use_container_width=True, hide_index=True)
        
        # Statistics
        st.markdown("---")
        st.subheader("📊 Statistik Riwayat Saya")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Analisis", len(history))
        
        with col2:
            avg_confidence = sum([item['confidence'] for item in history]) / len(history) if history else 0
            st.metric("Rata-rata Confidence", f"{avg_confidence*100:.2f}%")
        
        with col3:
            if history:
                most_common = max(set([item['prediction'] for item in history]), 
                                 key=[item['prediction'] for item in history].count)
                st.metric("Penyakit Paling Sering", most_common[:20])
        
        with col4:
            st.metric("Analisis Terbaru", datetime.fromisoformat(history[0]['analysis_date']).strftime('%d/%m/%Y'))
        
        # Download results
        st.markdown("---")
        st.subheader("📥 Download Riwayat")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Download as CSV
            df_download = pd.DataFrame([{
                'Gambar': item['image_filename'],
                'Penyakit': item['prediction'],
                'Confidence': f"{item['confidence']*100:.2f}%",
                'Waktu': datetime.fromisoformat(item['analysis_date']).strftime('%d/%m/%Y %H:%M'),
                'Catatan': json.loads(item['details']).get('notes', '') if isinstance(item['details'], str) else ''
            } for item in history])
            
            csv = df_download.to_csv(index=False)
            st.download_button(
                label="📥 Download Riwayat (CSV)",
                data=csv,
                file_name=f"riwayat_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        with col2:
            # Download as report
            report = f"""LAPORAN RIWAYAT KLASIFIKASI
============================
User: {username}
Tanggal Report: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}

RINGKASAN:
- Total Analisis: {len(history)}
- Rata-rata Confidence: {avg_confidence*100:.2f}%

DETAIL RIWAYAT:
"""
            for i, item in enumerate(history, 1):
                report += f"\n{i}. {item['image_filename']}\n"
                report += f"   Penyakit: {item['prediction']}\n"
                report += f"   Confidence: {item['confidence']*100:.2f}%\n"
                report += f"   Waktu: {datetime.fromisoformat(item['analysis_date']).strftime('%d/%m/%Y %H:%M')}\n"
            
            st.download_button(
                label="📥 Download Laporan (TXT)",
                data=report,
                file_name=f"laporan_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
        
        # Detailed view
        st.markdown("---")
        st.subheader("📋 Detail Analisis")
        
        with st.expander("Lihat detail lengkap"):
            for i, item in enumerate(history, 1):
                st.write(f"**Analisis #{i}**")
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.write(f"File: {item['image_filename']}")
                    st.write(f"Confidence: {item['confidence']*100:.2f}%")
                
                with col2:
                    st.write(f"Penyakit: {item['prediction']}")
                    st.write(f"Waktu: {datetime.fromisoformat(item['analysis_date']).strftime('%d/%m/%Y %H:%M')}")
                
                st.divider()
    
    else:
        st.info("📋 Anda belum memiliki riwayat klasifikasi")
        st.markdown("""
        **Untuk mulai:**
        1. Klik menu **🔍 Klasifikasi**
        2. Upload gambar daun singkong
        3. Analisis akan disimpan otomatis di riwayat
        """)

# Footer
st.markdown("---")
st.markdown(f"""
    <p style='text-align: center; color: #1B5E20; font-size: 0.9em;'>
    Terakhir diperbarui: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
    </p>
""", unsafe_allow_html=True)