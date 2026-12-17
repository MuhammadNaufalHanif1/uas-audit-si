"""
Program Tugas 2 - Audit SIAKAD berbasis COBIT 5 (PAM & Capability Level)
Anggota : Shobah Choirul Lathif
Sumber  : Implementasi_Audit_COBIT5_SIAKAD_Streamlit.ipynb

Penyesuaian untuk menu gabungan:
- tidak ada st.set_page_config() (sudah di app.py)
- data dibangkitkan langsung di kode (tidak butuh file CSV)
- menu sidebar diganti st.tabs agar tidak bentrok dengan menu utama
- semua key widget / session_state diberi prefix "shobah_"
"""
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

K = "shobah_"

PROSES = {
    "APO13": "Manage Security",
    "BAI06": "Manage Changes",
    "DSS01": "Manage Operations",
    "DSS02": "Manage Service Requests and Incidents",
    "MEA01": "Monitor, Evaluate and Assess Performance and Conformance",
}

INDIKATOR = [
    ["APO13", "APO13.1", "Terdapat kebijakan keamanan informasi."],
    ["APO13", "APO13.2", "Hak akses pengguna diatur sesuai kebutuhan."],
    ["APO13", "APO13.3", "Backup data dilakukan secara berkala."],
    ["BAI06", "BAI06.1", "Perubahan sistem mendapatkan persetujuan."],
    ["BAI06", "BAI06.2", "Pengujian dilakukan sebelum perubahan diterapkan."],
    ["BAI06", "BAI06.3", "Setiap perubahan sistem didokumentasikan."],
    ["DSS01", "DSS01.1", "Aktivitas operasional sistem dipantau."],
    ["DSS01", "DSS01.2", "Pemeliharaan sistem dilakukan secara berkala."],
    ["DSS01", "DSS01.3", "Terdapat prosedur operasional sistem."],
    ["DSS02", "DSS02.1", "Tersedia fasilitas pelaporan gangguan."],
    ["DSS02", "DSS02.2", "Keluhan pengguna ditangani dengan baik."],
    ["DSS02", "DSS02.3", "Setiap insiden didokumentasikan."],
    ["MEA01", "MEA01.1", "Evaluasi kinerja sistem dilakukan berkala."],
    ["MEA01", "MEA01.2", "Hasil evaluasi didokumentasikan."],
    ["MEA01", "MEA01.3", "Terdapat tindak lanjut hasil evaluasi."],
]

ATRIBUT_PA = [
    ["PA1.1", "Process Performance", 1],
    ["PA2.1", "Performance Management", 2],
    ["PA2.2", "Work Product Management", 2],
    ["PA3.1", "Process Definition", 3],
    ["PA3.2", "Process Deployment", 3],
    ["PA4.1", "Process Measurement", 4],
    ["PA4.2", "Process Control", 4],
    ["PA5.1", "Process Innovation", 5],
    ["PA5.2", "Process Optimization", 5],
]

NILAI_SIMULASI = {
    "APO13": [90, 80, 75, 70, 65, 60, 55, 40, 35],
    "BAI06": [75, 60, 55, 40, 35, 30, 25, 20, 15],
    "DSS01": [92, 90, 88, 86, 80, 75, 70, 65, 60],
    "DSS02": [95, 92, 90, 90, 90, 88, 87, 86, 85],
    "MEA01": [96, 95, 94, 93, 92, 91, 90, 89, 88],
}


# ------------------------------------------------------------------
# Data awal
# ------------------------------------------------------------------
def buat_data_kuesioner():
    rng = np.random.RandomState(42)  # hasil sama dengan np.random.seed(42) di notebook
    data = []
    for responden in range(1, 6):
        for proses, kode, teks in INDIKATOR:
            data.append({
                "Responden": f"Responden {responden}",
                "Proses": proses,
                "Kode Indikator": kode,
                "Indikator": teks,
                "Skor": rng.randint(3, 6),
            })
    return pd.DataFrame(data)


def buat_data_pa():
    data = []
    for proses, nilai in NILAI_SIMULASI.items():
        for i, atribut in enumerate(ATRIBUT_PA):
            data.append({
                "Proses": proses,
                "Kode PA": atribut[0],
                "Nama Atribut": atribut[1],
                "Level PA": atribut[2],
                "Persentase": nilai[i],
            })
    return pd.DataFrame(data)


# ------------------------------------------------------------------
# Fungsi COBIT 5
# ------------------------------------------------------------------
def rating_pam(nilai):
    if nilai <= 15:
        return "N"
    elif nilai <= 50:
        return "P"
    elif nilai <= 85:
        return "L"
    return "F"


def hitung_capability(data_proses):
    rating = {r["Kode PA"]: rating_pam(r["Persentase"])
              for _, r in data_proses.iterrows()}
    kelompok = {1: ["PA1.1"], 2: ["PA2.1", "PA2.2"], 3: ["PA3.1", "PA3.2"],
                4: ["PA4.1", "PA4.2"], 5: ["PA5.1", "PA5.2"]}
    level = 0
    atribut_sebelumnya = []
    for tingkat in range(1, 6):
        sekarang = kelompok[tingkat]
        syarat_sebelumnya = all(rating[k] == "F" for k in atribut_sebelumnya)
        syarat_sekarang = all(rating[k] in ["L", "F"] for k in sekarang)
        if syarat_sebelumnya and syarat_sekarang:
            level = tingkat
            atribut_sebelumnya += sekarang
        else:
            break
    return level, rating


def hitung_kuesioner(data):
    hasil = (data.groupby("Proses")
             .agg(Rata_Rata=("Skor", "mean"), Jumlah_Jawaban=("Skor", "count"))
             .reset_index())
    hasil["Persentase"] = (hasil["Rata_Rata"] / 5 * 100).round(2)
    hasil["Rata_Rata"] = hasil["Rata_Rata"].round(2)
    return hasil


def hitung_hasil_pa(data):
    hasil = []
    for kode, nama in PROSES.items():
        level, _ = hitung_capability(data[data["Proses"] == kode])
        hasil.append({"Proses": kode, "Nama Proses": nama, "Capability Level": level})
    return pd.DataFrame(hasil)


def rekomendasi(level):
    return {
        0: "Membangun dan menerapkan proses dasar.",
        1: "Meningkatkan pengelolaan dan dokumentasi proses.",
        2: "Meningkatkan pengawasan dan pengendalian proses.",
        3: "Meningkatkan pengukuran dan evaluasi proses.",
        4: "Mengembangkan inovasi dan optimalisasi proses.",
        5: "Mempertahankan dan meningkatkan inovasi proses.",
    }[level]


def grafik_level(hasil):
    fig = px.bar(hasil, x="Proses", y="Capability Level", color="Proses",
                 range_y=[0, 5], text="Capability Level")
    return fig


# ------------------------------------------------------------------
# Tampilan
# ------------------------------------------------------------------
def render():
    df_kuesioner = buat_data_kuesioner()
    df_pa = buat_data_pa()

    st.title("Aplikasi Audit Sistem Informasi Akademik")
    st.subheader("Implementasi Framework COBIT 5")
    st.write("Aplikasi ini digunakan untuk mengolah hasil simulasi audit "
             "Sistem Informasi Akademik (SIAKAD).")
    st.info("Data yang ditampilkan merupakan data simulasi untuk keperluan pembelajaran.")

    kues_aktif = st.session_state.get(K + "kuesioner_baru", df_kuesioner)
    pa_aktif = st.session_state.get(K + "pa_baru", df_pa)

    tabs = st.tabs(["Dashboard", "Data Kuesioner", "Penilaian Atribut PA",
                    "Capability Level", "Rekomendasi", "Tentang Aplikasi"])

    # ---------------- Dashboard ----------------
    with tabs[0]:
        hasil_cap = hitung_hasil_pa(pa_aktif)
        hasil_cap["Rekomendasi"] = hasil_cap["Capability Level"].apply(rekomendasi)
        st.header("Dashboard Audit COBIT 5")
        c1, c2, c3 = st.columns(3)
        c1.metric("Jumlah Proses", len(hasil_cap))
        c2.metric("Jumlah Responden", kues_aktif["Responden"].nunique())
        c3.metric("Rata-rata Capability Level",
                  round(hasil_cap["Capability Level"].mean(), 2))
        st.divider()
        st.subheader("Grafik Capability Level")
        st.plotly_chart(grafik_level(hasil_cap), width="stretch",
                        key=K + "chart_dash")
        st.subheader("Ringkasan Hasil Audit")
        st.dataframe(hasil_cap, width="stretch", hide_index=True)
        st.caption("Capability Level dihitung dari penilaian atribut PA, "
                   "bukan dari rata-rata kuesioner.")

    # ---------------- Data Kuesioner ----------------
    with tabs[1]:
        st.header("Data Kuesioner")
        st.write("Data kuesioner dapat diperiksa dan diedit melalui tabel berikut.")
        edited = st.data_editor(kues_aktif, width="stretch",
                                num_rows="dynamic", key=K + "editor_kuesioner")
        if st.button("Hitung Ulang Kuesioner", key=K + "btn_kues"):
            st.session_state[K + "kuesioner_baru"] = edited
            st.success("Data kuesioner diperbarui.")
            st.rerun()
        hasil = hitung_kuesioner(kues_aktif)
        st.subheader("Hasil Perhitungan Kuesioner")
        st.dataframe(hasil, width="stretch", hide_index=True)
        st.download_button("Unduh Data Kuesioner CSV",
                           data=kues_aktif.to_csv(index=False),
                           file_name="data_kuesioner_audit.csv", mime="text/csv",
                           key=K + "dl_kues")
        st.download_button("Unduh Hasil Kuesioner CSV",
                           data=hasil.to_csv(index=False),
                           file_name="hasil_kuesioner.csv", mime="text/csv",
                           key=K + "dl_hasil_kues")

    # ---------------- Penilaian Atribut PA ----------------
    with tabs[2]:
        st.header("Penilaian Process Assessment Model")
        st.write("Masukkan persentase pencapaian setiap atribut proses "
                 "dengan nilai 0 sampai 100.")
        edited_pa = st.data_editor(
            pa_aktif, width="stretch", num_rows="fixed",
            key=K + "editor_pa",
            column_config={"Persentase": st.column_config.NumberColumn(
                "Persentase", min_value=0, max_value=100, step=1)})
        if st.button("Hitung Ulang Penilaian PA", key=K + "btn_pa"):
            st.session_state[K + "pa_baru"] = edited_pa
            st.success("Penilaian atribut PA diperbarui.")
            st.rerun()
        tabel_rating = pa_aktif.copy()
        tabel_rating["Rating PAM"] = tabel_rating["Persentase"].apply(rating_pam)
        st.subheader("Hasil Rating PAM")
        st.dataframe(tabel_rating, width="stretch", hide_index=True)
        st.download_button("Unduh Penilaian PA CSV",
                           data=pa_aktif.to_csv(index=False),
                           file_name="data_atribut_proses.csv", mime="text/csv",
                           key=K + "dl_pa")

    # ---------------- Capability Level ----------------
    with tabs[3]:
        st.header("Hasil Capability Level")
        hasil = hitung_hasil_pa(pa_aktif)
        st.dataframe(hasil, width="stretch", hide_index=True)
        st.plotly_chart(grafik_level(hasil), width="stretch",
                        key=K + "chart_cap")
        st.download_button("Unduh Hasil Capability Level CSV",
                           data=hasil.to_csv(index=False),
                           file_name="hasil_capability.csv", mime="text/csv",
                           key=K + "dl_cap")

    # ---------------- Rekomendasi ----------------
    with tabs[4]:
        st.header("Rekomendasi Perbaikan")
        hasil = hitung_hasil_pa(pa_aktif)
        hasil["Rekomendasi"] = hasil["Capability Level"].apply(rekomendasi)
        for _, row in hasil.iterrows():
            with st.expander(f"{row['Proses']} - Capability Level {row['Capability Level']}"):
                st.write(row["Nama Proses"])
                st.write("**Rekomendasi:**", row["Rekomendasi"])
        st.download_button("Unduh Rekomendasi CSV",
                           data=hasil.to_csv(index=False),
                           file_name="rekomendasi_audit.csv", mime="text/csv",
                           key=K + "dl_rek")

    # ---------------- Tentang ----------------
    with tabs[5]:
        st.header("Tentang Aplikasi")
        st.write("""
        Aplikasi Audit Sistem Informasi Akademik (SIAKAD)
        merupakan aplikasi simulasi audit menggunakan framework COBIT 5.

        **Proses COBIT 5 yang digunakan:**

        - APO13 - Manage Security
        - BAI06 - Manage Changes
        - DSS01 - Manage Operations
        - DSS02 - Manage Service Requests and Incidents
        - MEA01 - Monitor, Evaluate and Assess Performance and Conformance

        **Metode penilaian:**

        - Kuesioner skala Likert 1 sampai 5.
        - Process Assessment Model (PAM).
        - Capability Level 0 sampai 5.

        **Teknologi:** Python, Pandas, Plotly, Streamlit.

        **Catatan:** Data yang tersedia merupakan data simulasi dan belum
        menggambarkan hasil audit universitas yang sebenarnya.
        """)
