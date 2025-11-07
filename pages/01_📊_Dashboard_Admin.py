# pages/01_Dashboard_Admin.py
import streamlit as st

# Must set page config FIRST
st.set_page_config(
    page_title="Dashboard Admin - Cassava Disease Detection",
    page_icon="📊",
    layout="wide"
)

from auth import require_login, require_admin, get_current_username
from navigation import create_navigation_sidebar, show_role_info, show_logout_button
from database import get_statistics, get_recent_activities, get_all_users, update_user_role
import pandas as pd
from datetime import datetime

# Authentication checks (STRICT)
require_login()
require_admin()

# Setup navigation
create_navigation_sidebar()
show_role_info()
show_logout_button()

# Title
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    body, [class^='css'] {
        font-family: 'Poppins', sans-serif;
    }
    .dashboard-title {
        font-size: 2.5em;
        font-weight: 800;
        background: linear-gradient(135deg, #1B5E20 0%, #4CAF50 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0.5em 0;
    }
    .stat-card {
        background: linear-gradient(135deg, #ffffff 0%, #f1f8f4 100%);
        border-radius: 15px;
        padding: 1.5em;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
        border: 1px solid rgba(76, 175, 80, 0.1);
    }
    .stat-number {
        font-size: 2em;
        font-weight: 800;
        color: #4CAF50;
    }
    .stat-label {
        color: #666;
        font-size: 0.9em;
        margin-top: 0.5em;
    }
    </style>
""", unsafe_allow_html=True)

# Back button in top left
col1, col2 = st.columns([1, 4])
with col1:
    if st.button("⬅️ Back", key="back_home_dashboard"):
        st.switch_page("app.py")
with col2:
    st.empty()

st.markdown('<h1 class="dashboard-title">📊 Statistik Sistem</h1>', unsafe_allow_html=True)
st.markdown(f"Selamat datang, **{get_current_username()}**! 👋")

# Get statistics
stats = get_statistics()

# Display stats in columns
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{stats['total_users']}</div>
            <div class="stat-label">👥 Total Users</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{stats['admin_count']}</div>
            <div class="stat-label">👑 Admin</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{stats['user_count']}</div>
            <div class="stat-label">👤 Regular Users</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{stats['total_classifications']}</div>
            <div class="stat-label">📊 Total Classifications</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Tabs for different admin functions
tab1, tab2, tab3 = st.tabs(["📈 Statistik Sistem", "👥 Manajemen Users", "⚙️ Pengaturan"])

with tab1:
    st.subheader("📊 Statistik Sistem Lengkap")
    
    recent_activities = get_recent_activities(limit=20)
    
    if recent_activities:
        df = pd.DataFrame(recent_activities)
        df['confidence'] = df['confidence'].apply(lambda x: f"{x*100:.2f}%")
        df['analysis_date'] = pd.to_datetime(df['analysis_date']).dt.strftime('%d/%m/%Y %H:%M')
        
        df_display = df[['username', 'prediction', 'confidence', 'analysis_date', 'image_filename']]
        df_display.columns = ['👤 User', '🏥 Prediksi', '📊 Confidence', '📅 Waktu', '🖼️ File']
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Export option
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download Aktivitas (CSV)",
            data=csv,
            file_name=f"aktivitas_klasifikasi_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    else:
        st.info("📊 Belum ada aktivitas klasifikasi")

with tab2:
    st.subheader("👥 Manajemen Users")

    # Filter by role
    col1, col2 = st.columns(2)
    with col1:
        role_filter = st.radio("Filter berdasarkan role:", ["Semua", "Admin", "User"], horizontal=True)

    # Get users
    role_map = {"Semua": None, "Admin": "admin", "User": "user"}
    users = get_all_users(role_filter=role_map[role_filter])

    if users:
        df_users = pd.DataFrame(users)
        df_users['created_at'] = pd.to_datetime(df_users['created_at']).dt.strftime('%d/%m/%Y %H:%M')
        df_users['role'] = df_users['role'].apply(lambda x: f"{'👑 Admin' if x == 'admin' else '👤 User'}")

        df_display = df_users[['username', 'email', 'role', 'created_at']]
        df_display.columns = ['Username', 'Email', 'Role', 'Terdaftar']

        st.dataframe(df_display, use_container_width=True, hide_index=True)

        # Export option
        csv = df_users.to_csv(index=False)
        st.download_button(
            label="📥 Download User Data (CSV)",
            data=csv,
            file_name=f"user_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )

        # Role Management Section
        st.markdown("---")
        st.subheader("🔄 Ubah Role User")

        # Create a list of users for selection (only usernames)
        user_options = [user['username'] for user in users]
        selected_username = st.selectbox(
            "Pilih user untuk mengubah role:",
            user_options,
            key="user_role_select"
        )

        if selected_username:
            # Find the selected user
            selected_user = next((u for u in users if u['username'] == selected_username), None)

            if selected_user:
                current_role = selected_user['role']
                new_role = "user" if current_role == "admin" else "admin"

                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.write(f"**Username:** {selected_user['username']}")
                    st.write(f"**Role saat ini:** {'👑 Admin' if current_role == 'admin' else '👤 User'}")

                with col2:
                    if st.button(f"🔄 Jadikan {'User' if current_role == 'admin' else 'Admin'}",
                               key="change_role_btn",
                               use_container_width=True):
                        # Confirmation dialog
                        confirm = st.checkbox(f"Konfirmasi: Ubah role {selected_user['username']} menjadi {'User' if current_role == 'admin' else 'Admin'}?", key="confirm_role_change")

                        if confirm:
                            if update_user_role(selected_user['id'], new_role):
                                st.success(f"✅ Role {selected_user['username']} berhasil diubah menjadi {'User' if new_role == 'user' else 'Admin'}!")
                                st.rerun()
                            else:
                                st.error("❌ Gagal mengubah role user!")

                with col3:
                    st.empty()

    else:
        st.info(f" Tidak ada user dengan role '{role_filter}'")

with tab3:
    st.subheader("⚙️ Pengaturan Admin")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("🔧 Fitur-fitur admin:")
        st.markdown("""
        - 📊 Lihat statistik sistem lengkap
        - 👥 Manajemen users
        - 📁 Kelola training data
        - 🧪 Test model
        - 📈 Monitor aktivitas sistem
        """)
    
    with col2:
        st.write("📋 Informasi Sistem:")
        st.info("""
        **Sistem Deteksi Penyakit Daun Singkong**
        - Model: CNN Deep Learning
        - Kategori Penyakit: 5 jenis
        - Status: Aktif & Siap Digunakan
        """)
    
    st.markdown("---")
    st.write("💡 **Tips untuk Admin:**")
    st.markdown("""
    1. Monitor statistik sistem secara berkala
    2. Kelola training data dengan hati-hati
    3. Lakukan testing model setelah update data
    4. Backup data klasifikasi secara rutin
    5. Periksa aktivitas user untuk keamanan
    """)

st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #1B5E20; font-size: 0.9em;">
    <p>📊 Statistik Sistem Last Updated: {}</p>
    <p>🔐 Admin Panel Terenkripsi & Aman</p>
    </div>
""".format(datetime.now().strftime('%d/%m/%Y %H:%M:%S')), unsafe_allow_html=True)