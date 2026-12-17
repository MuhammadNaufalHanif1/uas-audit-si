"""
cobit_core.py
Logika inti penilaian capability COBIT 2019 (dipakai oleh Jupyter Notebook & Streamlit).

Skala penilaian (ISO/IEC 33020, dipakai COBIT 2019):
    N = Not achieved        (0 - 15%)   -> nilai 0.00
    P = Partially achieved  (>15 - 50%) -> nilai 0.33
    L = Largely achieved    (>50 - 85%) -> nilai 0.67
    F = Fully achieved      (>85 - 100%)-> nilai 1.00

Capability level suatu objective = level tertinggi L sehingga seluruh level 1..L
berstatus minimal "Largely" (rata-rata >= 0.67) dan level di bawahnya "Fully"
(rata-rata >= 0.85), sesuai aturan ISO 33020.
"""
import pandas as pd

RATING = {"N": 0.0, "P": 0.33, "L": 0.67, "F": 1.0}

# Objective COBIT 2019 yang diaudit (subset representatif, 1-2 objective per domain)
OBJECTIVES = {
    "EDM01": ("Ensured Governance Framework Setting and Maintenance", "EDM"),
    "EDM03": ("Ensured Risk Optimization", "EDM"),
    "APO01": ("Managed I&T Management Framework", "APO"),
    "APO12": ("Managed Risk", "APO"),
    "APO13": ("Managed Security", "APO"),
    "BAI01": ("Managed Programs", "BAI"),
    "BAI06": ("Managed IT Changes", "BAI"),
    "DSS02": ("Managed Service Requests and Incidents", "DSS"),
    "DSS05": ("Managed Security Services", "DSS"),
    "MEA01": ("Managed Performance and Conformance Monitoring", "MEA"),
}

DOMAINS = {
    "EDM": "Evaluate, Direct and Monitor",
    "APO": "Align, Plan and Organize",
    "BAI": "Build, Acquire and Implement",
    "DSS": "Deliver, Service and Support",
    "MEA": "Monitor, Evaluate and Assess",
}

# Target capability level (hasil business-need / design factor organisasi)
TARGET = {"EDM01": 3, "EDM03": 3, "APO01": 3, "APO12": 3, "APO13": 4,
          "BAI01": 3, "BAI06": 3, "DSS02": 3, "DSS05": 4, "MEA01": 3}

# Pertanyaan / indikator per level capability (generik, 2 indikator per level)
LEVEL_QUESTIONS = {
    1: ["Aktivitas utama proses dilakukan dan menghasilkan output",
        "Tujuan proses tercapai secara umum"],
    2: ["Proses direncanakan dan dimonitor (kinerja dikelola)",
        "Work product ditetapkan, dikontrol, dan di-review"],
    3: ["Proses standar terdefinisi dan didokumentasikan",
        "Proses dijalankan oleh personel kompeten sesuai standar"],
    4: ["Metrik kuantitatif proses dikumpulkan dan dianalisis",
        "Kinerja proses dikendalikan secara statistik terhadap sasaran"],
    5: ["Proses terus diperbaiki berdasarkan inovasi dan analisis penyebab",
        "Perbaikan proses terukur dampaknya terhadap tujuan bisnis"],
}

# Data contoh (hasil kuesioner/wawancara fiktif "PT Contoh Nusantara").
# Urutan: [L1a, L1b, L2a, L2b, L3a, L3b, L4a, L4b, L5a, L5b]
SAMPLE_RATINGS = {
    "EDM01": "F F F L L L P P N N",
    "EDM03": "F F L L P P N N N N",
    "APO01": "F F F F L L P N N N",
    "APO12": "F F L L L P P N N N",
    "APO13": "F F F F F L L P P N",
    "BAI01": "F L L L P P N N N N",
    "BAI06": "F F F F F F L L P N",
    "DSS02": "F F F L L L P P N N",
    "DSS05": "F F F F L L L P N N",
    "MEA01": "F F L L P P N N N N",
}


def parse_ratings(s):
    return [x for x in s.split()]


def level_scores(ratings):
    """Ubah 10 rating (huruf) menjadi rata-rata skor per level 1..5."""
    vals = [RATING[r] for r in ratings]
    return {lvl: sum(vals[(lvl - 1) * 2:(lvl - 1) * 2 + 2]) / 2 for lvl in range(1, 6)}


def capability_level(ratings):
    """Hitung capability level (0-5) sesuai aturan ISO 33020."""
    sc = level_scores(ratings)
    if sc[1] < 0.67:
        return 0
    level = 1
    for lvl in range(2, 6):
        # level di bawah lvl harus Fully, level lvl minimal Largely
        if sc[lvl - 1] >= 0.85 and sc[lvl] >= 0.67:
            level = lvl
        else:
            break
    return level


def rating_label(score):
    if score > 0.85:
        return "F"
    if score > 0.50:
        return "L"
    if score > 0.15:
        return "P"
    return "N"


def build_assessment(ratings_dict=None, targets=None):
    """Bangun DataFrame hasil asesmen + gap analysis."""
    ratings_dict = ratings_dict or {k: parse_ratings(v) for k, v in SAMPLE_RATINGS.items()}
    targets = targets or TARGET
    rows = []
    for code, r in ratings_dict.items():
        name, dom = OBJECTIVES[code]
        cap = capability_level(r)
        tgt = targets[code]
        gap = tgt - cap
        rows.append({
            "Objective": code, "Nama": name, "Domain": dom,
            "Capability": cap, "Target": tgt, "Gap": gap,
            "Status": "Tercapai" if gap <= 0 else ("Gap kecil" if gap == 1 else "Gap besar"),
        })
    return pd.DataFrame(rows)


def recommendations(df):
    """Rekomendasi otomatis berdasarkan gap (prioritas dari gap terbesar)."""
    out = []
    for _, r in df[df.Gap > 0].sort_values("Gap", ascending=False).iterrows():
        nxt = r.Capability + 1
        qs = LEVEL_QUESTIONS.get(nxt, [])
        out.append({
            "Objective": r.Objective,
            "Prioritas": "Tinggi" if r.Gap >= 2 else "Sedang",
            "Rekomendasi": f"Naikkan dari level {r.Capability} ke {nxt}: " + "; ".join(qs),
        })
    return pd.DataFrame(out)


def domain_summary(df):
    g = df.groupby("Domain")[["Capability", "Target"]].mean().round(2)
    g["Gap"] = (g["Target"] - g["Capability"]).round(2)
    g["Nama Domain"] = [DOMAINS[d] for d in g.index]
    return g.reset_index()
