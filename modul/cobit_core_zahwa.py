# %% 1. Konstanta dan skala penilaian
"""
Inti logika penilaian capability level COBIT 2019 (versi disederhanakan).
Dipakai bersama oleh Jupyter Notebook dan aplikasi Streamlit.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # aman untuk Streamlit
import matplotlib.pyplot as plt

# Skala penilaian ala ISO/IEC 33020 : N / P / L / F
RATING_VALUE = {"N": 0.0, "P": 0.33, "L": 0.67, "F": 1.0}
RATING_LABEL = {
    "N": "N - Not achieved (0-15%)",
    "P": "P - Partially achieved (>15-50%)",
    "L": "L - Largely achieved (>50-85%)",
    "F": "F - Fully achieved (>85-100%)",
}
LEVEL_NAME = {
    0: "0 - Incomplete",
    1: "1 - Performed",
    2: "2 - Managed",
    3: "3 - Established",
    4: "4 - Predictable",
    5: "5 - Optimizing",
}


def to_category(score):
    """Ubah skor numerik (0-1) menjadi kategori N/P/L/F."""
    if score <= 0.15:
        return "N"
    if score <= 0.50:
        return "P"
    if score <= 0.85:
        return "L"
    return "F"


# %% 2. Katalog proses COBIT 2019 yang dinilai
# (id, domain, nama, tujuan singkat, 3 aktivitas level-1, 2 rekomendasi spesifik)
PROCESSES = [
    ("EDM01", "EDM", "Ensured Governance Framework Setting and Maintenance",
     "Memberikan pendekatan tata kelola yang konsisten dan selaras dengan tata kelola perusahaan.",
     ["Mengevaluasi sistem tata kelola TI yang berjalan",
      "Mengarahkan prinsip, peran, dan struktur tata kelola TI",
      "Memantau efektivitas sistem tata kelola TI"],
     ["Bentuk komite pengarah TI (IT Steering Committee) dengan jadwal rapat berkala.",
      "Dokumentasikan piagam tata kelola TI dan tetapkan kepemilikan keputusan TI."]),
    ("EDM03", "EDM", "Ensured Risk Optimization",
     "Memastikan risiko terkait TI tidak melampaui selera dan toleransi risiko organisasi.",
     ["Mengevaluasi manajemen risiko TI",
      "Mengarahkan penetapan selera dan toleransi risiko TI",
      "Memantau tujuan dan metrik manajemen risiko"],
     ["Tetapkan dan setujui risk appetite TI oleh direksi.",
      "Laporkan profil risiko TI ke manajemen setiap kuartal."]),
    ("APO01", "APO", "Managed I&T Management Framework",
     "Menerapkan pendekatan manajemen yang konsisten untuk memenuhi kebutuhan tata kelola.",
     ["Merancang sistem manajemen TI",
      "Mengomunikasikan tujuan dan arah manajemen TI",
      "Mengelola kebijakan dan prosedur TI"],
     ["Susun peta kebijakan TI dan tinjau minimal setahun sekali.",
      "Gunakan RACI untuk memperjelas peran manajemen TI."]),
    ("APO12", "APO", "Managed Risk",
     "Mengintegrasikan manajemen risiko TI dengan manajemen risiko perusahaan.",
     ["Mengumpulkan data risiko TI",
      "Menganalisis dan memelihara profil risiko",
      "Menentukan dan melaksanakan tindakan respons risiko"],
     ["Bangun risk register TI terpusat dengan pemilik risiko yang jelas.",
      "Lakukan penilaian risiko berkala dan setelah perubahan besar."]),
    ("APO13", "APO", "Managed Security",
     "Menjaga dampak dan kejadian insiden keamanan informasi pada tingkat yang dapat diterima.",
     ["Menetapkan dan memelihara ISMS",
      "Mendefinisikan dan mengelola rencana penanganan risiko keamanan",
      "Memantau dan meninjau ISMS"],
     ["Pertimbangkan sertifikasi ISO/IEC 27001 sebagai tolok ukur eksternal.",
      "Tambahkan indikator keamanan (KPI/KRI) ke dashboard manajemen."]),
    ("BAI02", "BAI", "Managed Requirements Definition",
     "Mengidentifikasi solusi dan menganalisis kebutuhan sebelum diperoleh atau dibangun.",
     ["Mendefinisikan dan memelihara kebutuhan bisnis fungsional dan teknis",
      "Melakukan studi kelayakan dan merumuskan solusi alternatif",
      "Mengelola risiko kebutuhan dan memperoleh persetujuan"],
     ["Standarkan templat kebutuhan (BRD/user story) dan kriteria penerimaan.",
      "Lakukan traceability antara kebutuhan, desain, dan pengujian."]),
    ("BAI06", "BAI", "Managed IT Changes",
     "Memungkinkan perubahan dilakukan secara cepat dan andal dengan risiko minimal.",
     ["Mengevaluasi, memprioritaskan, dan mengotorisasi permintaan perubahan",
      "Mengelola perubahan darurat",
      "Melacak dan melaporkan status perubahan"],
     ["Terapkan Change Advisory Board (CAB) dan kalender perubahan.",
      "Ukur change success rate dan jumlah perubahan darurat."]),
    ("BAI09", "BAI", "Managed Assets",
     "Mengelola aset TI sepanjang siklus hidupnya agar nilai optimal dan biaya terkendali.",
     ["Mengidentifikasi dan mencatat aset terkini",
      "Mengelola aset kritis",
      "Mengelola siklus hidup aset dan lisensi"],
     ["Bangun CMDB/inventaris aset otomatis dan rekonsiliasi berkala.",
      "Pantau kepatuhan lisensi perangkat lunak."]),
    ("DSS01", "DSS", "Managed Operations",
     "Mengoordinasikan dan melaksanakan aktivitas operasional TI sesuai tingkat layanan.",
     ["Melaksanakan prosedur operasional",
      "Mengelola layanan alih daya TI",
      "Memantau infrastruktur TI dan lingkungan fasilitas"],
     ["Dokumentasikan runbook operasional dan jadwal batch/backup.",
      "Terapkan pemantauan infrastruktur terpusat dengan alert otomatis."]),
    ("DSS02", "DSS", "Managed Service Requests and Incidents",
     "Mencapai peningkatan produktivitas dan meminimalkan gangguan melalui penyelesaian cepat.",
     ["Mendefinisikan skema klasifikasi insiden dan permintaan layanan",
      "Mencatat, mengklasifikasi, dan memprioritaskan insiden",
      "Menyelesaikan dan menutup insiden"],
     ["Gunakan tool service desk dengan SLA per prioritas.",
      "Analisis tren insiden bulanan sebagai masukan manajemen masalah."]),
    ("DSS03", "DSS", "Managed Problems",
     "Meningkatkan ketersediaan dan kualitas layanan dengan menyelesaikan akar masalah.",
     ["Mengidentifikasi dan mengklasifikasi masalah",
      "Menyelidiki dan mendiagnosis masalah",
      "Mengelola known error dan menutup masalah"],
     ["Wajibkan root cause analysis untuk insiden berulang/mayor.",
      "Bangun database known error yang dapat diakses tim service desk."]),
    ("DSS04", "DSS", "Managed Continuity",
     "Menjaga operasi bisnis tetap berjalan dan pulih dari gangguan besar.",
     ["Mendefinisikan kebijakan dan lingkup keberlangsungan bisnis",
      "Mengembangkan rencana keberlangsungan dan pemulihan bencana",
      "Menguji dan meninjau rencana secara berkala"],
     ["Susun BIA, BCP, dan DRP serta tetapkan RTO/RPO sistem kritis.",
      "Jadwalkan uji pemulihan (DR drill) minimal setahun sekali."]),
    ("DSS05", "DSS", "Managed Security Services",
     "Meminimalkan dampak bisnis dari kerentanan dan insiden keamanan operasional.",
     ["Melindungi dari malware dan mengelola keamanan jaringan",
      "Mengelola identitas pengguna dan akses logis",
      "Memantau infrastruktur untuk peristiwa terkait keamanan"],
     ["Terapkan SIEM dan korelasi log untuk deteksi dini.",
      "Lakukan penetration test dan tinjauan hak akses berkala."]),
    ("MEA01", "MEA", "Managed Performance and Conformance Monitoring",
     "Menyediakan transparansi kinerja dan kesesuaian serta mendorong pencapaian tujuan.",
     ["Menetapkan pendekatan pemantauan",
      "Menetapkan target kinerja dan kesesuaian",
      "Mengumpulkan dan memproses data kinerja"],
     ["Bangun dashboard KPI TI (IT balanced scorecard).",
      "Tinjau target kinerja bersama pemilik proses bisnis."]),
    ("MEA03", "MEA", "Managed Compliance with External Requirements",
     "Memastikan organisasi patuh pada seluruh persyaratan eksternal.",
     ["Mengidentifikasi persyaratan kepatuhan eksternal",
      "Mengoptimalkan respons terhadap persyaratan eksternal",
      "Mengonfirmasi kepatuhan terhadap persyaratan eksternal"],
     ["Buat register regulasi (mis. UU PDP, POJK, PCI DSS) beserta pemilik.",
      "Lakukan audit kepatuhan internal tahunan."]),
]

# Atribut capability generik untuk level 2-5 (dua per level)
GENERIC_ATTRS = [
    ("PA2.1", 2, "Manajemen kinerja proses",
     "Kinerja proses direncanakan, dipantau, dan disesuaikan; tujuan, sumber daya, dan tanggung jawab jelas."),
    ("PA2.2", 2, "Manajemen produk kerja",
     "Persyaratan produk kerja ditetapkan, dikendalikan versinya, dan direview."),
    ("PA3.1", 3, "Definisi proses",
     "Proses distandarkan dan didokumentasikan (SOP) berdasarkan standar organisasi."),
    ("PA3.2", 3, "Penerapan proses",
     "Proses yang didefinisikan diterapkan konsisten dengan peran, kompetensi, dan infrastruktur memadai."),
    ("PA4.1", 4, "Pengukuran proses",
     "Ukuran kuantitatif proses ditetapkan, dikumpulkan, dan dianalisis."),
    ("PA4.2", 4, "Pengendalian proses",
     "Proses dikendalikan secara kuantitatif; penyimpangan dari batas dikelola."),
    ("PA5.1", 5, "Inovasi proses",
     "Tujuan perbaikan/inovasi proses ditetapkan selaras dengan tujuan bisnis."),
    ("PA5.2", 5, "Optimasi proses",
     "Perubahan proses dikelola dan efektivitasnya dievaluasi untuk perbaikan berkelanjutan."),
]
ATTR_IDS = ["PA1.1"] + [a[0] for a in GENERIC_ATTRS]
N_ITEMS = 3 + len(GENERIC_ATTRS)   # 3 aktivitas + 8 atribut = 11 butir per proses

PROC_INDEX = {p[0]: p for p in PROCESSES}


# %% 3. Mesin penilaian: skor atribut dan capability level
def attribute_scores(resp):
    """resp: string 11 karakter (N/P/L/F). Mengembalikan dict skor 0-1 per atribut."""
    resp = resp.strip().upper()
    if len(resp) != N_ITEMS or any(c not in RATING_VALUE for c in resp):
        raise ValueError(f"Respons harus {N_ITEMS} karakter N/P/L/F, diterima: '{resp}'")
    vals = [RATING_VALUE[c] for c in resp]
    scores = {"PA1.1": float(np.mean(vals[:3]))}
    for attr, v in zip(ATTR_IDS[1:], vals[3:]):
        scores[attr] = v
    return scores


def capability_level(scores):
    """
    Aturan ISO/IEC 33020: level n tercapai bila semua atribut level n
    berkategori L atau F, dan semua atribut level di bawahnya berkategori F.
    """
    attrs_by_level = {1: ["PA1.1"]}
    for attr, lvl, _, _ in GENERIC_ATTRS:
        attrs_by_level.setdefault(lvl, []).append(attr)
    achieved = 0
    for lvl in range(1, 6):
        cur_ok = all(to_category(scores[a]) in ("L", "F") for a in attrs_by_level[lvl])
        lower_ok = all(to_category(scores[a]) == "F"
                       for l in range(1, lvl) for a in attrs_by_level[l])
        if cur_ok and lower_ok:
            achieved = lvl
        else:
            break
    return achieved


# %% 4. Data studi kasus (simulasi): PT Nusantara Digital Retail
# Format respons: 3 aktivitas level-1 + PA2.1 PA2.2 PA3.1 PA3.2 PA4.1 PA4.2 PA5.1 PA5.2
SAMPLE_RESPONSES = {
    "EDM01": "FFLFLPNNNNN", "EDM03": "FLLLLPPNNNN", "APO01": "FFFFFLLPNNN",
    "APO12": "FFLFLLPNNNN", "APO13": "FFFFFFFLLPN", "BAI02": "FLLLPPNNNNN",
    "BAI06": "FFFFFLLPPNN", "BAI09": "FLPPPNNNNNN", "DSS01": "FFFFLLPNNNN",
    "DSS02": "FFFFFFLLPPN", "DSS03": "FFLLLPNNNNN", "DSS04": "PPLPNNNNNNN",
    "DSS05": "FFFFFFFFLLP", "MEA01": "FFLFLLPPNNN", "MEA03": "FLLLPNNNNNN",
}
# Target capability level dan bobot kepentingan bisnis (1-5)
SAMPLE_TARGET = {"EDM01": 3, "EDM03": 3, "APO01": 3, "APO12": 3, "APO13": 4,
                 "BAI02": 3, "BAI06": 3, "BAI09": 2, "DSS01": 3, "DSS02": 3,
                 "DSS03": 3, "DSS04": 3, "DSS05": 4, "MEA01": 3, "MEA03": 3}
SAMPLE_WEIGHT = {"EDM01": 3, "EDM03": 4, "APO01": 3, "APO12": 4, "APO13": 5,
                 "BAI02": 3, "BAI06": 4, "BAI09": 2, "DSS01": 4, "DSS02": 4,
                 "DSS03": 3, "DSS04": 5, "DSS05": 5, "MEA01": 3, "MEA03": 4}


def build_input_table(responses=None, targets=None, weights=None):
    """Susun DataFrame masukan (satu baris per proses)."""
    responses = responses or SAMPLE_RESPONSES
    targets = targets or SAMPLE_TARGET
    weights = weights or SAMPLE_WEIGHT
    rows = []
    for pid, dom, name, *_ in PROCESSES:
        rows.append({"Proses": pid, "Domain": dom, "Nama Proses": name,
                     "Respons": responses[pid], "Target": targets[pid],
                     "Bobot": weights[pid]})
    return pd.DataFrame(rows)


# %% 5. Hitung hasil penilaian, gap, dan prioritas
def assess(input_df):
    """Hitung level, gap, dan skor prioritas untuk setiap proses."""
    rows = []
    for _, r in input_df.iterrows():
        sc = attribute_scores(r["Respons"])
        lvl = capability_level(sc)
        gap = max(int(r["Target"]) - lvl, 0)
        row = {"Proses": r["Proses"], "Domain": r["Domain"], "Nama Proses": r["Nama Proses"],
               "Level Saat Ini": lvl, "Target": int(r["Target"]), "Gap": gap,
               "Bobot": int(r["Bobot"]), "Prioritas": gap * int(r["Bobot"])}
        for a in ATTR_IDS:
            row[a] = round(sc[a], 2)
        rows.append(row)
    return pd.DataFrame(rows)


def domain_summary(result):
    """Rata-rata level saat ini, target, dan gap per domain."""
    g = result.groupby("Domain").agg(
        Jumlah_Proses=("Proses", "count"),
        Rata2_Level=("Level Saat Ini", "mean"),
        Rata2_Target=("Target", "mean"),
        Rata2_Gap=("Gap", "mean")).round(2)
    return g.reindex([d for d in ["EDM", "APO", "BAI", "DSS", "MEA"] if d in g.index])


def priority_ranking(result):
    """Urutkan proses berdasarkan skor prioritas (gap x bobot)."""
    r = result[result["Gap"] > 0].sort_values(["Prioritas", "Gap"], ascending=False)
    return r[["Proses", "Nama Proses", "Level Saat Ini", "Target", "Gap", "Bobot", "Prioritas"]]


# %% 6. Rekomendasi otomatis
def recommendations(result):
    """Buat rekomendasi per proses yang masih memiliki gap."""
    out = []
    next_attrs = {}
    for attr, lvl, name, desc in GENERIC_ATTRS:
        next_attrs.setdefault(lvl, []).append((attr, name, desc))
    for _, r in priority_ranking(result).iterrows():
        pid = r["Proses"]
        nxt = int(r["Level Saat Ini"]) + 1
        steps = []
        if nxt == 1:
            steps.append("Pastikan aktivitas dasar proses dijalankan dan menghasilkan keluaran yang memenuhi tujuan proses.")
        else:
            steps += [f"{a} ({n}): {d}" for a, n, d in next_attrs.get(nxt, [])]
        out.append({"Proses": pid, "Nama Proses": r["Nama Proses"],
                    "Prioritas": int(r["Prioritas"]),
                    "Menuju Level": nxt, "Langkah Umum": steps,
                    "Langkah Spesifik": PROC_INDEX[pid][5]})
    return out


# %% 7. Visualisasi
COLORS = {"EDM": "#1f4e79", "APO": "#2e75b6", "BAI": "#548235", "DSS": "#c55a11", "MEA": "#7030a0"}


def plot_level_vs_target(result):
    """Diagram batang: level saat ini vs target per proses."""
    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(result))
    ax.bar(x - 0.2, result["Level Saat Ini"], 0.4, label="Level saat ini",
           color=[COLORS[d] for d in result["Domain"]])
    ax.bar(x + 0.2, result["Target"], 0.4, label="Target", color="#bfbfbf", hatch="//", edgecolor="white")
    ax.set_xticks(x)
    ax.set_xticklabels(result["Proses"], rotation=45, ha="right")
    ax.set_ylim(0, 5)
    ax.set_ylabel("Capability level")
    ax.set_title("Capability level saat ini vs target per proses COBIT 2019")
    ax.legend()
    ax.grid(axis="y", alpha=.3)
    fig.tight_layout()
    return fig


def plot_radar(result):
    """Radar chart: rata-rata level vs target per domain."""
    ds = domain_summary(result)
    labels = list(ds.index)
    ang = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    ang += ang[:1]
    cur = ds["Rata2_Level"].tolist() + ds["Rata2_Level"].tolist()[:1]
    tgt = ds["Rata2_Target"].tolist() + ds["Rata2_Target"].tolist()[:1]
    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw={"polar": True})
    ax.plot(ang, cur, color="#2e75b6", lw=2, label="Saat ini")
    ax.fill(ang, cur, color="#2e75b6", alpha=.25)
    ax.plot(ang, tgt, color="#c55a11", lw=2, ls="--", label="Target")
    ax.set_xticks(ang[:-1])
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 5)
    ax.set_title("Rata-rata capability level per domain", pad=18)
    ax.legend(loc="upper right", bbox_to_anchor=(1.25, 1.1))
    fig.tight_layout()
    return fig


def plot_gap_heatmap(result):
    """Heatmap skor atribut (PA1.1 - PA5.2) per proses."""
    data = result[ATTR_IDS].values
    fig, ax = plt.subplots(figsize=(9, 6))
    im = ax.imshow(data, cmap="YlGnBu", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(ATTR_IDS)))
    ax.set_xticklabels(ATTR_IDS)
    ax.set_yticks(range(len(result)))
    ax.set_yticklabels(result["Proses"])
    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            ax.text(j, i, f"{data[i, j]:.2f}", ha="center", va="center",
                    color="white" if data[i, j] > .6 else "black", fontsize=7)
    fig.colorbar(im, ax=ax, label="Skor pencapaian (0-1)")
    ax.set_title("Heatmap skor pencapaian atribut proses")
    fig.tight_layout()
    return fig


def plot_priority(result):
    """Diagram batang horizontal: skor prioritas perbaikan."""
    r = priority_ranking(result).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(r["Proses"], r["Prioritas"], color="#c55a11")
    for i, v in enumerate(r["Prioritas"]):
        ax.text(v + .1, i, str(v), va="center", fontsize=8)
    ax.set_xlabel("Skor prioritas (gap x bobot)")
    ax.set_title("Prioritas perbaikan proses")
    ax.grid(axis="x", alpha=.3)
    fig.tight_layout()
    return fig
