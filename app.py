"""
UAS KELOMPOK - Audit Sistem Informasi
Menu utama (hub) yang menggabungkan program Tugas 2 setiap anggota kelompok.

Cara menjalankan:
    pip install -r requirements.txt
    streamlit run app.py

Cara menambah anggota:
    1. Salin modul/template_anggota.py -> modul/anggota_<no>_<nama>.py
    2. Tempel kode Streamlit Tugas 2 anggota ke dalam fungsi render()
    3. Daftarkan di list ANGGOTA di bawah ini
"""
import importlib
import streamlit as st

NAMA_KELOMPOK = "Kelompok 7"
MATA_KULIAH = "Audit Sistem Informasi - Kelas A"

ANGGOTA = [
    ("Shobah Choirul Lathif",         "202453024", "anggota_1_shobah"),
    ("Muhammad Naufal Hanif",         "202453020", "anggota_2_naufal"),
    ("Zahwa Aulia",                   "202353035", "anggota_3_zahwa"),
    ("Novita Ardiana",                "202353041", "anggota_4_novita"),
]
# =============================

st.set_page_config(page_title=f"UAS Audit SI - {NAMA_KELOMPOK}",
                   page_icon="🛡️", layout="wide")


def pilih_menu(nama):
    """Dipanggil lewat on_click, jadi berjalan SEBELUM widget radio dibuat."""
    st.session_state["menu"] = nama


def halaman_beranda():
    st.title("🛡️ Aplikasi Gabungan Audit Sistem Informasi")
    st.subheader(f"{NAMA_KELOMPOK} — {MATA_KULIAH}")
    st.write("Pilih program anggota pada menu di sebelah kiri, "
             "atau klik tombol pada kartu di bawah ini.")
    if not ANGGOTA:
        st.info("Belum ada anggota yang terdaftar di app.py.")
        return
    kolom = st.columns(min(len(ANGGOTA), 4))
    for i, (nama, nim, _) in enumerate(ANGGOTA):
        with kolom[i % len(kolom)]:
            with st.container(border=True):
                st.markdown(f"**{nama}**")
                st.caption(f"NIM {nim}")
                st.button("Buka program", key=f"buka_{i}",
                          on_click=pilih_menu, args=(nama,))


def jalankan_modul(nama_modul):
    try:
        modul = importlib.import_module(f"modul.{nama_modul}")
        modul.render()
    except Exception as e:  # satu program error tidak menjatuhkan seluruh aplikasi
        st.error(f"Program ini gagal dimuat: {e}")
        st.exception(e)


# ---------- Sidebar menu ----------
daftar_menu = ["🏠 Beranda"] + [a[0] for a in ANGGOTA]
if "menu" not in st.session_state:
    st.session_state["menu"] = daftar_menu[0]
if st.session_state["menu"] not in daftar_menu:
    st.session_state["menu"] = daftar_menu[0]

with st.sidebar:
    st.header(NAMA_KELOMPOK)
    st.caption(MATA_KULIAH)
    pilihan = st.radio("Menu Utama", daftar_menu, key="menu")

if pilihan == daftar_menu[0]:
    halaman_beranda()
else:
    for nama, nim, modul in ANGGOTA:
        if nama == pilihan:
            st.caption(f"Program: {nama} ({nim})")
            jalankan_modul(modul)
