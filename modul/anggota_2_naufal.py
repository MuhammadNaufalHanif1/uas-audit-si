"""
Program Tugas 2 - Audit SI berbasis COBIT 5 (PT Nusantara Retail Digital)
Anggota : Muhammad Naufal Hanif
Sumber  : app.py + audit_data.py (data ada di modul/audit_data_naufal.py)

Penyesuaian untuk menu gabungan:
- tidak ada st.set_page_config() (sudah di app.py)
- seluruh tampilan ada di fungsi render()
- widget sidebar dipindah ke expander "Identitas Audit" agar tidak
  bercampur dengan menu utama
- semua key widget diberi prefix "naufal_"
"""
import io

import pandas as pd
import streamlit as st

from .audit_data_naufal import (BOBOT, BUTIR, DOMAINS, NAMA_DOMAIN,
                                SKALA_LEVEL, TEMUAN, kategori)

K = "naufal_"
KOLOM = ["No", "Proses", "Pertanyaan", "Bukti yang diperiksa",
         "Jawaban", "Level", "Catatan"]


@st.cache_data
def data_awal() -> pd.DataFrame:
    baris = [(b[0], b[2], b[3], b[4], b[5], b[6], b[7]) for b in BUTIR]
    df = pd.DataFrame(baris, columns=KOLOM)
    df.insert(0, "Domain", [b[1] for b in BUTIR])
    return df


def hitung_rekap(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Bobot"] = df["Jawaban"].map(BOBOT)
    rekap = df.groupby("Domain").agg(
        Jumlah_butir=("No", "count"),
        Ya=("Jawaban", lambda s: int((s == "Ya").sum())),
        Sbg=("Jawaban", lambda s: int((s == "Sbg").sum())),
        Tdk=("Jawaban", lambda s: int((s == "Tdk").sum())),
        Skor=("Bobot", "sum"),
        Rata_rata_level=("Level", "mean"),
    ).reindex(DOMAINS)
    rekap["Kepatuhan_%"] = (rekap["Skor"] / rekap["Jumlah_butir"] * 100).round(1)
    rekap["Rata_rata_level"] = rekap["Rata_rata_level"].round(2)
    rekap["Kategori"] = rekap["Kepatuhan_%"].apply(kategori)
    return rekap


def render():
    st.title("Audit Sistem Informasi berbasis COBIT 5")
    st.caption("Objek audit: PT Nusantara Retail Digital (perusahaan fiktif) | "
               "Tugas 2 AUSI - Muhammad Naufal Hanif (202453020)")

    # ------------------------------------------------ identitas (ex-sidebar)
    with st.expander("Identitas Audit & skala level", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            st.text_input("Auditee", "PT Nusantara Retail Digital",
                          disabled=True, key=K + "auditee")
            st.text_input("Ruang lingkup",
                          "E-commerce, POS, ERP, jaringan, data center",
                          disabled=True, key=K + "ruang")
            auditor = st.text_input("Nama auditor", "Muhammad Naufal Hanif",
                                    key=K + "auditor")
            st.date_input("Tanggal audit", key=K + "tanggal")
            st.text_input("Narasumber / auditee", "", key=K + "narasumber")
        with c2:
            st.markdown("**Skala level kapabilitas**")
            for lv, nm in SKALA_LEVEL.items():
                st.write(f"{lv} - {nm}")
            if st.button("Reset ke data contoh", key=K + "reset"):
                for k in [k for k in st.session_state if k.startswith(K + "ed_")]:
                    del st.session_state[k]
                st.rerun()

    awal = data_awal()
    tab_form, tab_hasil, tab_temuan = st.tabs(
        ["1. Form Audit", "2. Hasil & Grafik", "3. Temuan & Rekomendasi"])

    # ---------------------------------------------------------- tab 1: form
    hasil_edit = []
    with tab_form:
        st.write("Isi **Jawaban** (Ya / Sbg / Tdk), **Level** (0-5), dan "
                 "**Catatan** pada tiap domain. Nilai awal adalah data simulasi.")
        sub = st.tabs(list(DOMAINS))
        for tab, dom in zip(sub, DOMAINS):
            with tab:
                st.subheader(f"{dom} - {NAMA_DOMAIN[dom]}")
                bagian = awal[awal.Domain == dom].drop(columns="Domain")
                edit = st.data_editor(
                    bagian, key=f"{K}ed_{dom}", hide_index=True,
                    disabled=["No", "Proses", "Pertanyaan", "Bukti yang diperiksa"],
                    column_config={
                        "Jawaban": st.column_config.SelectboxColumn(
                            options=["Ya", "Sbg", "Tdk"], required=True),
                        "Level": st.column_config.NumberColumn(
                            min_value=0, max_value=5, step=1, required=True),
                        "Pertanyaan": st.column_config.TextColumn(width="large"),
                        "Catatan": st.column_config.TextColumn(width="large"),
                    })
                edit.insert(0, "Domain", dom)
                hasil_edit.append(edit)

    df = pd.concat(hasil_edit, ignore_index=True)
    rekap = hitung_rekap(df)
    total_skor = df["Jawaban"].map(BOBOT).sum()
    total_pct = total_skor / len(df) * 100

    # --------------------------------------------------------- tab 2: hasil
    with tab_hasil:
        c1, c2, c3 = st.columns(3)
        c1.metric("Kepatuhan total", f"{total_pct:.1f}%")
        c2.metric("Kategori total", kategori(total_pct))
        c3.metric("Rata-rata level", f"{df['Level'].mean():.2f}")

        st.subheader("Rekapitulasi per domain")
        st.dataframe(rekap, width="stretch")

        g1, g2 = st.columns(2)
        with g1:
            st.markdown("**% Kepatuhan per domain**")
            st.bar_chart(rekap["Kepatuhan_%"])
        with g2:
            st.markdown("**Rata-rata level kapabilitas (0-5)**")
            st.bar_chart(rekap["Rata_rata_level"])
        st.caption("Kategori: >= 85% Baik | 60-84% Cukup | < 60% Perlu perbaikan")

        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as xw:
            df.to_excel(xw, sheet_name="Form Audit", index=False)
            rekap.to_excel(xw, sheet_name="Rekap")
            pd.DataFrame(TEMUAN, columns=["Domain/proses", "Temuan", "Risiko",
                                          "Rekomendasi", "Prioritas"]
                         ).to_excel(xw, sheet_name="Temuan", index=False)
        st.download_button(
            "Unduh hasil audit (Excel)", buf.getvalue(),
            file_name="hasil_audit_cobit.xlsx", key=K + "dl_xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    # ------------------------------------------------------- tab 3: temuan
    with tab_temuan:
        st.subheader("Butir yang belum terpenuhi penuh")
        belum = df[df["Jawaban"] != "Ya"][["No", "Pertanyaan", "Jawaban", "Level", "Catatan"]]
        st.dataframe(belum, hide_index=True, width="stretch")

        st.subheader("Temuan dan rekomendasi utama")
        st.dataframe(pd.DataFrame(TEMUAN, columns=["Domain/proses", "Temuan",
                                                   "Risiko/dampak", "Rekomendasi",
                                                   "Prioritas"]),
                     hide_index=True, width="stretch")

        terbaik = rekap["Kepatuhan_%"].idxmax()
        terlemah = rekap["Kepatuhan_%"].idxmin()
        st.subheader("Kesimpulan")
        st.write(
            f"Tingkat kepatuhan keseluruhan sebesar **{total_pct:.1f}%** "
            f"(kategori **{kategori(total_pct)}**). Domain terbaik adalah "
            f"**{terbaik}** ({rekap.loc[terbaik, 'Kepatuhan_%']}%), sedangkan "
            f"domain yang paling perlu diperbaiki adalah **{terlemah}** "
            f"({rekap.loc[terlemah, 'Kepatuhan_%']}%). Auditor: {auditor}.")
