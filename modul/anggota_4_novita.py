"""
Program Tugas 2 - Asesmen Capability COBIT 2019
Anggota : Novita Ardiana (202353041)
Sumber  : app.py + cobit_core.py (logika ada di modul/cobit_core_novita.py)

Penyesuaian untuk menu gabungan:
- tidak ada st.set_page_config() (sudah di app.py)
- sidebar (sumber data, pilih objective) dipindah ke expander "Input Asesmen"
- semua key widget diberi prefix "novita_"
- st.stop() diganti return agar tidak menghentikan menu utama
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from . import cobit_core_novita as c

K = "novita_"


def render():
    st.title("📊 Asesmen Capability COBIT 2019")
    st.caption("Tugas 2 AUSI 2026 - Capability level, gap analysis, dan rekomendasi")

    # ---------- Input (ex-sidebar) ----------
    with st.expander("Input Asesmen", expanded=False):
        mode = st.radio("Sumber data", ["Data contoh", "Isi manual"], key=K + "mode")
        selected = st.multiselect("Objective yang diaudit", list(c.OBJECTIVES),
                                  default=list(c.OBJECTIVES), key=K + "selected")

    ratings, targets = {}, {}
    if mode == "Data contoh":
        for k in selected:
            ratings[k] = c.parse_ratings(c.SAMPLE_RATINGS[k])
            targets[k] = c.TARGET[k]
    else:
        st.subheader("Isi penilaian (N / P / L / F)")
        for k in selected:
            with st.expander(f"{k} - {c.OBJECTIVES[k][0]}"):
                targets[k] = st.slider("Target level", 1, 5, c.TARGET[k],
                                       key=f"{K}t_{k}")
                r = []
                for lvl in range(1, 6):
                    st.markdown(f"**Level {lvl}**")
                    kol = st.columns(2)
                    for i, q in enumerate(c.LEVEL_QUESTIONS[lvl]):
                        default = c.parse_ratings(c.SAMPLE_RATINGS[k])[(lvl - 1) * 2 + i]
                        r.append(kol[i].selectbox(q, list(c.RATING),
                                                  index=list(c.RATING).index(default),
                                                  key=f"{K}{k}_{lvl}_{i}"))
                ratings[k] = r

    if not ratings:
        st.warning("Pilih minimal satu objective pada Input Asesmen.")
        return

    df = c.build_assessment(ratings, targets)

    # ---------- Ringkasan ----------
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Objective dinilai", len(df))
    m2.metric("Rata-rata capability", f"{df.Capability.mean():.2f}")
    m3.metric("Rata-rata target", f"{df.Target.mean():.2f}")
    m4.metric("Objective bergap", int((df.Gap > 0).sum()))

    tab1, tab2, tab3 = st.tabs(["Hasil & Grafik", "Gap Analysis", "Rekomendasi"])

    with tab1:
        st.dataframe(df, width="stretch", hide_index=True)
        col1, col2 = st.columns(2)
        with col1:
            fig, ax = plt.subplots(figsize=(6, 4))
            x = np.arange(len(df)); w = 0.38
            ax.bar(x - w / 2, df.Capability, w, label="Capability", color="#2563eb")
            ax.bar(x + w / 2, df.Target, w, label="Target", color="#cbd5e1")
            ax.set_xticks(x); ax.set_xticklabels(df.Objective, rotation=45)
            ax.set_ylim(0, 5); ax.legend(); ax.set_title("Capability vs Target")
            st.pyplot(fig)
            plt.close(fig)
        with col2:
            ds = c.domain_summary(df)
            ang = np.linspace(0, 2 * np.pi, len(ds), endpoint=False).tolist()
            ang += ang[:1]
            fig = plt.figure(figsize=(5, 4)); ax = plt.subplot(111, polar=True)
            for col, color in [("Capability", "#2563eb"), ("Target", "#94a3b8")]:
                v = ds[col].tolist(); v += v[:1]
                ax.plot(ang, v, color=color, label=col)
                ax.fill(ang, v, color=color, alpha=.15)
            ax.set_xticks(ang[:-1]); ax.set_xticklabels(ds.Domain); ax.set_ylim(0, 5)
            ax.set_title("Radar per Domain")
            ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))
            st.pyplot(fig)
            plt.close(fig)

    with tab2:
        st.dataframe(c.domain_summary(df), width="stretch", hide_index=True)
        st.dataframe(df[df.Gap > 0].sort_values("Gap", ascending=False)[
            ["Objective", "Nama", "Capability", "Target", "Gap", "Status"]],
            width="stretch", hide_index=True)

    with tab3:
        rec = c.recommendations(df)
        if rec.empty:
            st.success("Semua objective sudah mencapai target.")
        else:
            st.dataframe(rec, width="stretch", hide_index=True)
        st.download_button("⬇️ Unduh hasil (CSV)", df.to_csv(index=False).encode("utf-8"),
                           "hasil_asesmen_cobit.csv", "text/csv", key=K + "dl")
