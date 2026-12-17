"""
Program Tugas 2 - Penilaian Capability Level COBIT 2019
Anggota : Zahwa Aulia (202353035)
Sumber  : app.py + cobit_core.py (logika ada di modul/cobit_core_zahwa.py)

Penyesuaian untuk menu gabungan:
- tidak ada st.set_page_config() (sudah di app.py)
- sidebar (reset, unggah CSV, filter domain) dipindah ke expander "Pengaturan"
- semua key widget dan session_state diberi prefix "zahwa_"
- st.stop() diganti return agar tidak menghentikan menu utama
"""
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from . import cobit_core_zahwa as cc

K = "zahwa_"
SEMUA_DOMAIN = ["EDM", "APO", "BAI", "DSS", "MEA"]


def _reset_state():
    st.session_state[K + "responses"] = dict(cc.SAMPLE_RESPONSES)
    st.session_state[K + "targets"] = dict(cc.SAMPLE_TARGET)
    st.session_state[K + "weights"] = dict(cc.SAMPLE_WEIGHT)


def _tampil_fig(wadah, fig):
    wadah.pyplot(fig)
    plt.close(fig)


def render():
    S = st.session_state
    if K + "responses" not in S:
        _reset_state()

    st.title("📊 COBIT 2019 Capability Assessment")
    st.caption("Tugas 2 AUSI Ganjil 2026 - Implementasi COBIT dengan Python. "
               "Data bawaan adalah data simulasi PT Nusantara Digital Retail.")

    # ---------- Pengaturan (ex-sidebar) ----------
    with st.expander("⚙️ Pengaturan", expanded=False):
        if st.button("Reset ke data contoh", key=K + "reset"):
            _reset_state()
            st.rerun()
        up = st.file_uploader(
            "Unggah CSV penilaian (kolom: Proses, Respons, Target, Bobot)",
            type="csv", key=K + "upload")
        if up is not None:
            try:
                u = pd.read_csv(up)
                for _, r in u.iterrows():
                    pid = str(r["Proses"]).strip()
                    if pid in cc.PROC_INDEX:
                        cc.attribute_scores(str(r["Respons"]))  # validasi
                        S[K + "responses"][pid] = str(r["Respons"]).upper()
                        S[K + "targets"][pid] = int(r["Target"])
                        S[K + "weights"][pid] = int(r["Bobot"])
                st.success("CSV berhasil dimuat.")
            except Exception as e:
                st.error(f"Format CSV tidak valid: {e}")
        domains = st.multiselect("Filter domain", SEMUA_DOMAIN,
                                 default=SEMUA_DOMAIN, key=K + "domains")

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["📝 Input Penilaian", "📈 Hasil", "🎯 Gap & Prioritas",
         "💡 Rekomendasi", "ℹ️ Tentang"])

    # ---------- Tab 1: Input ----------
    with tab1:
        st.subheader("Input penilaian per proses")
        pid = st.selectbox("Pilih proses", [p[0] for p in cc.PROCESSES],
                           format_func=lambda x: f"{x} - {cc.PROC_INDEX[x][2]}",
                           key=K + "pilih_proses")
        p = cc.PROC_INDEX[pid]
        st.info(f"**Tujuan proses:** {p[3]}")
        cur = list(S[K + "responses"][pid])
        new = []
        st.markdown("**Level 1 - Aktivitas proses (PA1.1)**")
        for i, act in enumerate(p[4]):
            v = st.radio(act, list(cc.RATING_VALUE),
                         index=list(cc.RATING_VALUE).index(cur[i]),
                         horizontal=True, key=f"{K}{pid}_a{i}",
                         format_func=lambda x: cc.RATING_LABEL[x])
            new.append(v)
        st.markdown("**Level 2-5 - Atribut capability**")
        for j, (attr, lvl, name, desc) in enumerate(cc.GENERIC_ATTRS):
            v = st.radio(f"{attr} {name}: {desc}", list(cc.RATING_VALUE),
                         index=list(cc.RATING_VALUE).index(cur[3 + j]),
                         horizontal=True, key=f"{K}{pid}_g{j}",
                         format_func=lambda x: cc.RATING_LABEL[x])
            new.append(v)
        c1, c2 = st.columns(2)
        S[K + "targets"][pid] = c1.slider("Target level", 0, 5,
                                          S[K + "targets"][pid], key=f"{K}t_{pid}")
        S[K + "weights"][pid] = c2.slider("Bobot kepentingan bisnis", 1, 5,
                                          S[K + "weights"][pid], key=f"{K}w_{pid}")
        S[K + "responses"][pid] = "".join(new)
        lvl_now = cc.capability_level(cc.attribute_scores("".join(new)))
        st.success(f"Level saat ini untuk {pid}: **{cc.LEVEL_NAME[lvl_now]}**")

    # ---------- Hitung ----------
    inp = cc.build_input_table(S[K + "responses"], S[K + "targets"], S[K + "weights"])
    inp = inp[inp["Domain"].isin(domains)]
    if inp.empty:
        st.warning("Pilih minimal satu domain pada Pengaturan.")
        return
    res = cc.assess(inp)

    # ---------- Tab 2: Hasil ----------
    with tab2:
        st.subheader("Ringkasan")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Proses dinilai", len(res))
        m2.metric("Rata-rata level", f"{res['Level Saat Ini'].mean():.2f}")
        m3.metric("Rata-rata target", f"{res['Target'].mean():.2f}")
        m4.metric("Proses dengan gap", int((res["Gap"] > 0).sum()))
        st.dataframe(res[["Proses", "Nama Proses", "Level Saat Ini", "Target", "Gap"]],
                     width="stretch")
        a, b = st.columns([3, 2])
        _tampil_fig(a, cc.plot_level_vs_target(res))
        _tampil_fig(b, cc.plot_radar(res))
        st.markdown("**Ringkasan per domain**")
        st.dataframe(cc.domain_summary(res), width="stretch")
        _tampil_fig(st, cc.plot_gap_heatmap(res))
        buf = io.StringIO()
        res.to_csv(buf, index=False)
        st.download_button("⬇️ Unduh hasil (CSV)", buf.getvalue(), "hasil_cobit.csv",
                           "text/csv", key=K + "dl")

    # ---------- Tab 3: Gap ----------
    with tab3:
        st.subheader("Analisis gap dan prioritas perbaikan")
        rank = cc.priority_ranking(res)
        if rank.empty:
            st.success("Semua proses telah mencapai target.")
        else:
            st.dataframe(rank, width="stretch")
            _tampil_fig(st, cc.plot_priority(res))

    # ---------- Tab 4: Rekomendasi ----------
    with tab4:
        st.subheader("Rekomendasi perbaikan")
        recs = cc.recommendations(res)
        if not recs:
            st.success("Tidak ada rekomendasi: seluruh proses sudah mencapai target.")
        for r in recs:
            with st.expander(f"{r['Proses']} - {r['Nama Proses']} "
                             f"(prioritas {r['Prioritas']}, menuju level {r['Menuju Level']})"):
                st.markdown("**Langkah umum menuju level berikutnya**")
                for s in r["Langkah Umum"]:
                    st.markdown(f"- {s}")
                st.markdown("**Langkah spesifik proses**")
                for s in r["Langkah Spesifik"]:
                    st.markdown(f"- {s}")

    # ---------- Tab 5: Tentang ----------
    with tab5:
        st.subheader("Tentang aplikasi")
        st.markdown(
            "Aplikasi ini menghitung **capability level (0-5)** proses COBIT 2019 "
            "berdasarkan penilaian N/P/L/F terhadap aktivitas proses dan atribut "
            "capability, mengikuti aturan ISO/IEC 33020: level *n* tercapai bila "
            "atribut level *n* berkategori **L/F** dan atribut level di bawahnya "
            "**F**.\n\n| Level | Nama |\n|---|---|\n"
            + "\n".join(f"| {k} | {v} |" for k, v in cc.LEVEL_NAME.items()))
