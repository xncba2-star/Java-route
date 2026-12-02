"""
Java Route Planner: perencana rute antar kota di Pulau Jawa (graf + estimasi waktu)
Jalankan:  streamlit run app.py
Catatan: jarak dan kecepatan adalah PERKIRAAN untuk tujuan belajar, bukan data navigasi resmi.
"""
from datetime import date, datetime, timedelta

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Java Route Planner", page_icon="🗺️", layout="wide")

# ---------------------------------------------------------------------------
# 1. DATA GRAF  (node = kota, edge = jalan antar kota)
# ---------------------------------------------------------------------------
# nama: (longitude, latitude).  Urutan di sini = NOMOR NODE (1, 2, 3, ...)
KOTA = {
    "Serang": (106.15, -6.12),
    "Jakarta": (106.85, -6.21),
    "Bogor": (106.80, -6.60),
    "Bandung": (107.61, -6.91),
    "Cirebon": (108.55, -6.71),
    "Tasikmalaya": (108.22, -7.33),
    "Purwokerto": (109.23, -7.42),
    "Semarang": (110.42, -6.97),
    "Yogyakarta": (110.37, -7.80),
    "Solo": (110.82, -7.57),
    "Madiun": (111.52, -7.63),
    "Surabaya": (112.75, -7.26),
    "Malang": (112.63, -7.98),
    "Jember": (113.70, -8.17),
    "Banyuwangi": (114.37, -8.22),
}
NAMA = list(KOTA)
NOMOR = {n: i for i, n in enumerate(NAMA, 1)}

# (kota A, kota B, jarak km perkiraan, ada jalur kereta?)
JALAN = [
    ("Serang", "Jakarta", 85, True),
    ("Jakarta", "Bogor", 60, True),
    ("Jakarta", "Bandung", 150, True),
    ("Jakarta", "Cirebon", 250, True),
    ("Bogor", "Bandung", 120, False),
    ("Bandung", "Cirebon", 130, False),
    ("Bandung", "Tasikmalaya", 110, True),
    ("Cirebon", "Tasikmalaya", 140, False),
    ("Cirebon", "Purwokerto", 160, True),
    ("Cirebon", "Semarang", 300, True),
    ("Tasikmalaya", "Purwokerto", 160, True),
    ("Purwokerto", "Yogyakarta", 190, True),
    ("Semarang", "Yogyakarta", 120, False),
    ("Semarang", "Solo", 100, True),
    ("Semarang", "Surabaya", 350, True),
    ("Yogyakarta", "Solo", 65, True),
    ("Solo", "Madiun", 100, True),
    ("Madiun", "Surabaya", 170, True),
    ("Madiun", "Malang", 190, True),
    ("Surabaya", "Malang", 95, True),
    ("Surabaya", "Jember", 200, True),
    ("Malang", "Jember", 190, False),
    ("Jember", "Banyuwangi", 120, True),
]

GRAF = {n: {} for n in NAMA}
for a, b, km, rel in JALAN:
    GRAF[a][b] = (km, rel)
    GRAF[b][a] = (km, rel)

# kecepatan rata-rata (km/jam) sudah termasuk kemacetan ringan; rel = hanya lewat jalur kereta
KENDARAAN = {
    "🚗 Mobil": {"v": 65, "rel": False},
    "🏍️ Motor": {"v": 45, "rel": False},
    "🚌 Bus": {"v": 50, "rel": False},
    "🚆 Kereta": {"v": 70, "rel": True},
}


# ---------------------------------------------------------------------------
# 2. LOGIKA RUTE
# ---------------------------------------------------------------------------
def semua_rute(asal, tujuan, kendaraan, batas=20000):
    """Cari semua rute sederhana (tanpa kota diulang) lewat DFS."""
    hasil = []
    hanya_rel = KENDARAAN[kendaraan]["rel"]

    def dfs(kini, path, km):
        if len(hasil) >= batas:
            return
        if kini == tujuan:
            hasil.append((list(path), km))
            return
        for nxt, (jarak, rel) in GRAF[kini].items():
            if nxt in path or (hanya_rel and not rel):
                continue
            path.append(nxt)
            dfs(nxt, path, km + jarak)
            path.pop()

    dfs(asal, [asal], 0)
    return hasil


def waktu_jam(km, kendaraan, istirahat):
    jam = km / KENDARAAN[kendaraan]["v"]
    if istirahat and not KENDARAAN[kendaraan]["rel"]:
        jam += int(jam // 3) * 0.25  # istirahat 15 menit tiap 3 jam
    return jam


def fmt_durasi(jam):
    menit = int(round(jam * 60))
    return f"{menit // 60} jam {menit % 60} menit"


def gambar(path=None):
    fig, ax = plt.subplots(figsize=(10, 3.6))
    for a, b, _, _ in JALAN:
        ax.plot([KOTA[a][0], KOTA[b][0]], [KOTA[a][1], KOTA[b][1]], color="#c9d1d9", lw=1, zorder=1)
    if path:
        for a, b in zip(path, path[1:]):
            ax.plot([KOTA[a][0], KOTA[b][0]], [KOTA[a][1], KOTA[b][1]], color="#e8590c", lw=3.5, zorder=2)
    for n in NAMA:
        x, y = KOTA[n]
        aktif = bool(path) and n in path
        ax.scatter(x, y, s=340, color="#e8590c" if aktif else "#1f3a5f", zorder=3)
        ax.text(x, y, str(NOMOR[n]), color="white", ha="center", va="center", fontsize=8, fontweight="bold", zorder=4)
        ax.text(x, y - 0.17, n, ha="center", va="top", fontsize=7, zorder=4)
    ax.set_aspect("equal")
    ax.set_axis_off()
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 3. TAMPILAN
# ---------------------------------------------------------------------------
st.title("🗺️ Java Route Planner")
st.caption("Pilih kota asal, tujuan, dan kendaraan. Aplikasi menghitung rute dan estimasi waktu perjalanan di Pulau Jawa.")

tab_rute, tab_graf, tab_info, tab_tim = st.tabs(["🧭 Rute Jawa", "🔢 Graf & Node", "ℹ️ Tentang", "👥 Tim"])

# --- Tab 1: rute -------------------------------------------------------------
with tab_rute:
    c1, c2, c3 = st.columns(3)
    asal = c1.selectbox("Kota asal", NAMA, index=NAMA.index("Jakarta"))
    tujuan = c2.selectbox("Kota tujuan", NAMA, index=NAMA.index("Surabaya"))
    kendaraan = c3.radio("Kendaraan", list(KENDARAAN), horizontal=True)

    d1, d2, d3 = st.columns(3)
    pilihan_via = [n for n in NAMA if n not in (asal, tujuan)]
    via = d1.multiselect("Harus lewat kota (opsional)", pilihan_via)
    berangkat = d2.time_input("Jam berangkat", value=datetime.strptime("08:00", "%H:%M").time())
    istirahat = d3.checkbox("Tambah istirahat 15 menit tiap 3 jam", value=True)

    if asal == tujuan:
        st.warning("Kota asal dan tujuan harus berbeda.")
    else:
        rute = [r for r in semua_rute(asal, tujuan, kendaraan) if all(v in r[0] for v in via)]
        rute.sort(key=lambda r: r[1])
        rute = rute[:3]

        if not rute:
            st.error("Tidak ada rute dengan pilihan ini. Kereta hanya bisa lewat jalur rel, atau coba kurangi kota yang harus dilewati.")
        else:
            label = lambda i: f"Rute {i + 1}{' (tercepat)' if i == 0 else ''}: " + " → ".join(rute[i][0])
            pilih = st.radio("Pilih rute", range(len(rute)), format_func=label)
            path, km = rute[pilih]
            jam = waktu_jam(km, kendaraan, istirahat)
            tiba = datetime.combine(date.today(), berangkat) + timedelta(hours=jam)
            hari = (tiba.date() - date.today()).days

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Jarak", f"{km} km")
            m2.metric("Estimasi waktu", fmt_durasi(jam))
            m3.metric("Perkiraan tiba", tiba.strftime("%H:%M") + (f" (+{hari} hari)" if hari else ""))
            m4.metric("Kota dilewati", len(path) - 2)

            st.pyplot(gambar(path))
            plt.close("all")

            rincian = [
                {
                    "Dari": f"{NOMOR[a]}. {a}",
                    "Ke": f"{NOMOR[b]}. {b}",
                    "Jarak (km)": GRAF[a][b][0],
                    "Waktu": fmt_durasi(GRAF[a][b][0] / KENDARAAN[kendaraan]["v"]),
                }
                for a, b in zip(path, path[1:])
            ]
            st.markdown("**Rincian per ruas** (waktu ruas belum termasuk istirahat)")
            st.dataframe(pd.DataFrame(rincian), hide_index=True, use_container_width=True)

            banding = [
                {"Rute": i + 1, "Lewat": " → ".join(r[0]), "Jarak (km)": r[1], "Estimasi": fmt_durasi(waktu_jam(r[1], kendaraan, istirahat))}
                for i, r in enumerate(rute)
            ]
            st.markdown("**Perbandingan rute**")
            st.dataframe(pd.DataFrame(banding), hide_index=True, use_container_width=True)

# --- Tab 2: graf & node ------------------------------------------------------
with tab_graf:
    g1, g2, g3 = st.columns(3)
    g1.metric("Jumlah node (kota)", len(NAMA))
    g2.metric("Jumlah edge (jalan)", len(JALAN))
    g3.metric("Total panjang jalan", f"{sum(j[2] for j in JALAN)} km")

    st.pyplot(gambar())
    plt.close("all")

    st.markdown("**Daftar node dan derajatnya** (derajat = jumlah jalan yang terhubung)")
    tabel_node = pd.DataFrame(
        [
            {"No": NOMOR[n], "Kota": n, "Derajat": len(GRAF[n]), "Terhubung ke": ", ".join(f"{NOMOR[t]}. {t}" for t in GRAF[n])}
            for n in NAMA
        ]
    )
    st.dataframe(tabel_node, hide_index=True, use_container_width=True)

    st.markdown("**Matriks adjacency berbobot** (jarak km, 0 = tidak ada jalan langsung)")
    N = len(NAMA)
    matriks = pd.DataFrame(0, index=[f"{NOMOR[n]}. {n}" for n in NAMA], columns=list(range(1, N + 1)))
    for a, b, km, _ in JALAN:
        matriks.iloc[NOMOR[a] - 1, NOMOR[b] - 1] = km
        matriks.iloc[NOMOR[b] - 1, NOMOR[a] - 1] = km
    st.dataframe(matriks, use_container_width=True)
    st.download_button("Download matriks (CSV)", matriks.to_csv().encode("utf-8"), "matriks_adjacency_jawa.csv", "text/csv")

# --- Tab 3: tentang ----------------------------------------------------------
with tab_info:
    st.markdown(
        """
**Cara kerja**
1. Kota dimodelkan sebagai **node** dan jalan antar kota sebagai **edge** berbobot (jarak km).
2. Aplikasi mencari semua rute yang mungkin dari asal ke tujuan, lalu mengurutkannya dari yang terpendek.
3. Estimasi waktu = jarak ÷ kecepatan rata-rata kendaraan, ditambah istirahat bila dipilih.
4. Kereta hanya memakai ruas yang punya jalur rel.

**Kecepatan rata-rata yang dipakai:** Mobil 65 km/jam, Motor 45 km/jam, Bus 50 km/jam, Kereta 70 km/jam.

**Catatan:** jarak dan kecepatan adalah perkiraan untuk keperluan belajar. Waktu nyata dipengaruhi macet, cuaca, dan jadwal.
"""
    )

# --- Tab 4: tim --------------------------------------------------------------
with tab_tim:
    st.subheader("Anggota Tim")
    # GANTI isi di bawah ini dengan nama, NIM, dan peran anggota tim kalian.
    TIM = [
        {"Nama": "Nama Anggota 1", "NIM": "00000000", "Peran": "Ketua / Algoritma rute"},
        {"Nama": "Nama Anggota 2", "NIM": "00000000", "Peran": "Data graf dan jarak"},
        {"Nama": "Nama Anggota 3", "NIM": "00000000", "Peran": "Tampilan aplikasi"},
        {"Nama": "Nama Anggota 4", "NIM": "00000000", "Peran": "Dokumentasi"},
    ]
    st.dataframe(pd.DataFrame(TIM), hide_index=True, use_container_width=True)
