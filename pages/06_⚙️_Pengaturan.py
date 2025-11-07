# pages/06_⚙️_Pengaturan.py
import streamlit as st
from auth import require_login, get_current_user_id, get_current_username, get_current_role
from database import get_user_profile, update_user_password, update_user_profile
from responsive_ui import apply_responsive_theme, responsive_hero, add_footer

# Configure page
st.set_page_config(
    page_title="Pengaturan Akun - Deteksi Penyakit Daun Singkong",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply responsive theme
apply_responsive_theme()

# Require login
require_login()

# Get current user info
user_id = get_current_user_id()
username = get_current_username()
role = get_current_role()

# Get user profile
profile = get_user_profile(user_id)
full_name = profile.get('full_name', '') if profile else ''

# Hero section
responsive_hero("⚙️ Pengaturan Akun", f" Kelola informasi akun Anda, {username}")

# Create tabs for different settings
tab1, tab2 = st.tabs(["👤 Informasi Profil", "🔒 Ubah Password"])

with tab1:
    st.markdown("### 👤 Informasi Profil")
    st.markdown("Perbarui informasi profil Anda di bawah ini:")

    with st.form("profile_form"):
        # Current information display
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Informasi Saat Ini:**")
            st.info(f"""
            **Username:** {username}
            **Nama Lengkap:** {full_name or 'Belum diisi'}
            **Email:** {profile.get('email', '') if profile else ''}
            **Role:** {'Admin' if role == 'admin' else 'User'}
            """)

        with col2:
            st.markdown("**Perbarui Informasi:**")

            # Username field
            new_username = st.text_input(
                "Username Baru",
                value=username,
                help="Username harus unik dan akan digunakan untuk login"
            )

            # Full name field
            new_full_name = st.text_input(
                "Nama Lengkap",
                value=full_name,
                help="Nama lengkap Anda (opsional)"
            )

        # Submit button
        submitted = st.form_submit_button("💾 Simpan Perubahan", use_container_width=True)

        if submitted:
            # Validate inputs
            if not new_username.strip():
                st.error("❌ Username tidak boleh kosong!")
            elif new_username != username and len(new_username.strip()) < 3:
                st.error("❌ Username minimal 3 karakter!")
            else:
                # Update profile
                success, message = update_user_profile(
                    user_id=user_id,
                    full_name=new_full_name.strip() if new_full_name.strip() else None,
                    username=new_username.strip() if new_username.strip() != username else None
                )

                if success:
                    st.success(message)
                    # Update session state if username changed
                    if new_username.strip() != username:
                        st.session_state.username = new_username.strip()
                    st.rerun()
                else:
                    st.error(message)

with tab2:
    st.markdown("### 🔒 Ubah Password")
    st.markdown("Untuk keamanan akun, pastikan password baru Anda kuat dan unik.")

    with st.form("password_form"):
        # Password fields
        current_password = st.text_input(
            "Password Saat Ini",
            type="password",
            help="Masukkan password yang sedang digunakan"
        )

        st.markdown("---")

        new_password = st.text_input(
            "Password Baru",
            type="password",
            help="Minimal 6 karakter, kombinasi huruf dan angka"
        )

        confirm_password = st.text_input(
            "Konfirmasi Password Baru",
            type="password",
            help="Ulangi password baru untuk konfirmasi"
        )

        # Password strength indicator
        if new_password:
            if len(new_password) < 6:
                st.warning("⚠️ Password minimal 6 karakter")
            elif not any(char.isdigit() for char in new_password):
                st.warning("⚠️ Password harus mengandung angka")
            elif not any(char.isalpha() for char in new_password):
                st.warning("⚠️ Password harus mengandung huruf")
            else:
                st.success("✅ Password kuat")

        # Submit button
        submitted = st.form_submit_button("🔄 Ubah Password", use_container_width=True)

        if submitted:
            # Validate inputs
            if not current_password:
                st.error("❌ Masukkan password saat ini!")
            elif not new_password:
                st.error("❌ Masukkan password baru!")
            elif len(new_password) < 6:
                st.error("❌ Password baru minimal 6 karakter!")
            elif not any(char.isdigit() for char in new_password):
                st.error("❌ Password baru harus mengandung angka!")
            elif not any(char.isalpha() for char in new_password):
                st.error("❌ Password baru harus mengandung huruf!")
            elif new_password != confirm_password:
                st.error("❌ Konfirmasi password tidak cocok!")
            else:
                # Here we would verify current password, but since we don't have that function
                # we'll assume the user knows their current password and proceed
                # In a real app, you'd verify the current password first

                # Update password
                success, message = update_user_password(user_id, current_password, new_password)

                if success:
                    st.success(message)
                    st.info("🔐 Password berhasil diubah. Gunakan password baru untuk login selanjutnya.")
                else:
                    st.error(message)

# Footer
add_footer()