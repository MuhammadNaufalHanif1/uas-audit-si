"""
TEMPLATE modul anggota.
Salin file ini jadi modul/anggota_<no>_<nama>.py lalu isi render().

ATURAN PENTING saat menggabungkan kode Tugas 2:
- JANGAN panggil st.set_page_config() (sudah ada di app.py).
- Semua kode tampilan taruh di dalam fungsi render().
- Beri prefix unik pada key widget (mis. key="rina_slider") agar tidak bentrok
  dengan anggota lain.
- Kalau kode asli pakai sidebar sendiri, ganti st.sidebar.radio(...) menjadi
  st.tabs([...]) atau st.radio(..., horizontal=True).
- Kalau program asli dari Google Colab, hapus baris !pip install dan
  perintah cloudflared/tunnel.
"""
import streamlit as st


def render():
    st.title("Judul Program Anggota")
    st.write("Tempel kode Streamlit Tugas 2 di sini.")
