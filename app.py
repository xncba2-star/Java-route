"""
Discrete Mathematics Final Project: Graph Matrix + Java Route Finder
Jalankan:  streamlit run app.py
"""
import heapq
import math
import os
import random
from datetime import date, datetime, timedelta

import folium
import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st
from streamlit_folium import st_folium

# ======================= GANTI BAGIAN INI =======================
JUDUL = "DISCRETE MATHEMATICS FINAL PROJECT"
SUBJUDUL = "Advanced Graph Analysis Platform"
NAMA_PROYEK = "Graph Matrix Pro"
# foto: taruh gambar di folder "foto" di GitHub, tulis namanya di sini (boleh kosong).
TIM = [
    {"nama": "Muh Fauzi Fathurrahim hubu", "nim": "021202600015", "peran": "Ketua / Algoritma rute", "foto": "anggota1.jpg"},
    {"nama": "Jacqualin naftaly belicia", "nim": "021202600023", "peran": "Data graf dan peta", "foto": "anggota2.jpg"},
    {"nama": "fidela magda noreen", "nim": "021202600112", "peran": "Tampilan aplikasi", "foto": "anggota3.jpg"},
]
# ================================================================

st.set_page_config(page_title=NAMA_PROYEK, page_icon="🌐", layout="wide")
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;800&display=swap');
html, body, [class*="css"], .stApp { font-family: 'Montserrat', sans-serif; }
.stApp { background: #faf3e0; }
.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp li, .stApp span { color: #1f1e1c; }
[data-testid="stSidebar"] { background: #1f1e1c; }
[data-testid="stSidebar"] * { color: #ffffff; }
.stButton > button, .stDownloadButton > button {
  background: linear-gradient(90deg, #ff6b1a, #ff8c42); color: #fff !important; border: 0; border-radius: 14px;
  font-weight: 600; text-transform: uppercase; padding: .8rem 1rem; width: 100%; }
.stButton > button:hover { filter: brightness(1.08); }
[data-testid="stVerticalBlockBorderWrapper"] { background: #fff; border-radius: 22px; box-shadow: 0 6px 20px rgba(0,0,0,.07); border: 0; }
div[data-baseweb="select"] > div, .stTimeInput input, .stNumberInput input { background: #fff !important; border: 2px solid #fbe3b8 !important; border-radius: 14px !important; }
.banner { background: linear-gradient(90deg, #ff6b1a, #ff8c42); border-radius: 26px; padding: 2rem 2.2rem; box-shadow: 0 10px 30px rgba(255,107,26,.3); margin-bottom: 1.5rem; }
.banner h1 { color: #fff !important; margin: 0; font-weight: 800; font-size: 2rem; } .banner p { color: #fff !important; margin: .3rem 0 0; }
.bar { height: 4px; background: #ff6b1a; border-radius: 4px; margin-bottom: 1rem; }
.sec { font-weight: 800; text-transform: uppercase; font-size: 1.6rem; margin: .2rem 0 .8rem; }
.side-title { text-align: center; font-weight: 800; font-size: 1.25rem; line-height: 1.3; margin: 1.5rem 0 .4rem; color: #ff8c42 !important; }
.side-sub { text-align: center; opacity: .75; margin-bottom: 1.5rem; }
.card { background: #fff; border-radius: 20px; padding: 1rem; text-align: center; box-shadow: 0 6px 20px rgba(0,0,0,.08); }
.avatar { width: 100%; aspect-ratio: 1/1; border-radius: 16px; background: linear-gradient(135deg,#ff6b1a,#ff8c42); display: flex; align-items: center; justify-content: center; color: #fff !important; font-size: 3rem; font-weight: 800; }
.card h3 { margin: .8rem 0 .1rem; font-size: 1.1rem; } .card p { margin: 0; opacity: .75; font-size: .9rem; }
</style>
""",
    unsafe_allow_html=True,
)


def sec(teks):
    st.markdown(f'<div class="sec">{teks}</div>', unsafe_allow_html=True)


def header(judul, deskripsi):
    st.markdown(f'<div class="bar"></div><h1 style="font-weight:800">{judul}</h1><p>{deskripsi}</p>', unsafe_allow_html=True)


# =========================== GRAPH MATRIX ===========================
def acak(n, m):
    pasangan = [(i, j) for i in range(n) for j in range(i + 1, n)]
    M = [[0] * n for _ in range(n)]
    for i, j in random.sample(pasangan, min(m, len(pasangan))):
        M[i][j] = M[j][i] = random.randint(1, 20)
    return M


def dijkstra(M, s, t):
    n = len(M)
    dist, prev = [math.inf] * n, [None] * n
    dist[s] = 0
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v in range(n):
            if M[u][v] > 0 and d + M[u][v] < dist[v]:
                dist[v], prev[v] = d + M[u][v], u
                heapq.heappush(pq, (d + M[u][v], v))
    if dist[t] == math.inf:
        return None, None
    path, u = [], t
    while u is not None:
        path.append(u)
        u = prev[u]
    return path[::-1], dist[t]


def gambar_graf(M, path=None):
    n = len(M)
    pos = [(math.cos(2 * math.pi * i / n - math.pi / 2), math.sin(2 * math.pi * i / n - math.pi / 2)) for i in range(n)]
    on = set(zip(path or [], (path or [])[1:])) | set(zip((path or [])[1:], path or []))
    fig, ax = plt.subplots(figsize=(5.6, 5.2))
    for i in range(n):
        for j in range(i + 1, n):
            if M[i][j] > 0:
                hit = (i, j) in on
                ax.plot([pos[i][0], pos[j][0]], [pos[i][1], pos[j][1]], color="#ff6b1a" if hit else "#6b665c", lw=3 if hit else 1.4, zorder=1)
                ax.text((pos[i][0] + pos[j][0]) / 2, (pos[i][1] + pos[j][1]) / 2, str(M[i][j]), fontsize=8, ha="center", va="center",
                        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"), zorder=3)
    for i, (x, y) in enumerate(pos):
        ax.scatter(x, y, s=650, color="#ff6b1a", edgecolors="#1f1e1c" if path and i in path else "#ffffff", linewidths=2.5, zorder=4)
        ax.text(x, y, str(i + 1), color="white", ha="center", va="center", fontweight="bold", zorder=5)
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-1.3, 1.3)
    ax.set_aspect("equal")
    ax.set_axis_off()
    fig.patch.set_alpha(0)
    return fig


def halaman_matriks():
    header("GRAPH MATRIX APP", "Aplikasi ini mendemonstrasikan konsep teori graf: visualisasi graf, derajat node, dan matriks adjacency.")
    t1, t2, t3 = st.tabs(["🎲 GRAPH VISUALIZATION", "📈 NODE DEGREES", "🔢 ADJACENCY MATRIX"])
    with t1:
        kiri, kanan = st.columns([1, 1.5])
        with kiri.container(border=True):
            sec("⚙️ Graph Configuration")
            st.markdown("**Create a Random Graph**")
            n = st.slider("Number of Nodes", 2, 12, 6)
            m = st.slider("Number of Edges", 1, n * (n - 1) // 2, min(8, n * (n - 1) // 2))
            if st.button("🎲 Generate Random Graph"):
                st.session_state.M = acak(n, m)
                st.success(f"Generated graph with {n} nodes and {m} edges!")
        with kanan.container(border=True):
            sec("👁️ Graph Visualization")
            M = st.session_state.get("M")
            if M is None:
                st.info("Please generate a random graph using the controls on the left to see the visualization here.")
            else:
                labels = [str(i) for i in range(1, len(M) + 1)]
                p1, p2 = st.columns(2)
                s = p1.selectbox("Shortest path from node", labels, index=0)
                t = p2.selectbox("to node", labels, index=len(M) - 1)
                path, total = dijkstra(M, int(s) - 1, int(t) - 1)
                if path is None:
                    st.warning("Tidak ada jalur antara kedua node itu.")
                else:
                    st.success(f"Path: {' → '.join(str(p + 1) for p in path)}  |  Total weight: {total}")
                st.pyplot(gambar_graf(M, path))
                plt.close("all")
    M = st.session_state.get("M")
    with t2:
        if M is None:
            st.info("Generate a graph first.")
        else:
            n = len(M)
            df = pd.DataFrame({"Node": [str(i + 1) for i in range(n)], "Degree": [sum(1 for v in M[u] if v > 0) for u in range(n)],
                               "Weighted degree": [sum(M[u]) for u in range(n)]})
            st.dataframe(df, hide_index=True, use_container_width=True)
            st.bar_chart(df.set_index("Node")["Degree"])
            st.caption(f"Jumlah node: {n}  |  Jumlah edge: {sum(1 for i in range(n) for j in range(i + 1, n) if M[i][j] > 0)}")
    with t3:
        if M is None:
            st.info("Generate a graph first.")
        else:
            lab = [str(i) for i in range(1, len(M) + 1)]
            dfm = pd.DataFrame(M, index=lab, columns=lab)
            st.dataframe(dfm, use_container_width=True)
            st.download_button("Download matrix (CSV)", dfm.to_csv().encode("utf-8"), "adjacency_matrix.csv", "text/csv")


# =========================== JAVA ROUTE ===========================
# nama: (latitude, longitude)
KOTA = {
    "Jakarta": (-6.2088, 106.8456), "Tangerang": (-6.1783, 106.6319), "Serang": (-6.1200, 106.1503),
    "Bekasi": (-6.2383, 106.9756), "Depok": (-6.4025, 106.7942), "Bogor": (-6.5950, 106.8166),
    "Sukabumi": (-6.9277, 106.9300), "Bandung": (-6.9175, 107.6191), "Garut": (-7.2279, 107.9087),
    "Tasikmalaya": (-7.3274, 108.2207), "Cirebon": (-6.7063, 108.5570), "Tegal": (-6.8694, 109.1402),
    "Pekalongan": (-6.8886, 109.6753), "Purwokerto": (-7.4242, 109.2302), "Cilacap": (-7.7268, 109.0156),
    "Semarang": (-6.9667, 110.4167), "Magelang": (-7.4706, 110.2177), "Yogyakarta": (-7.7956, 110.3695),
    "Gunung Kidul (Wonosari)": (-7.9644, 110.6000), "Surakarta (Solo)": (-7.5666, 110.8167),
    "Madiun": (-7.6298, 111.5239), "Kediri": (-7.8480, 112.0178), "Blitar": (-8.0954, 112.1609),
    "Tuban": (-6.8976, 112.0645), "Mojokerto": (-7.4704, 112.4401), "Surabaya": (-7.2575, 112.7521),
    "Sidoarjo": (-7.4478, 112.7183), "Malang": (-7.9666, 112.6326), "Pasuruan": (-7.6453, 112.9075),
    "Probolinggo": (-7.7543, 113.2159), "Jember": (-8.1845, 113.6681), "Banyuwangi": (-8.2192, 114.3691),
}
OSRM = "https://router.project-osrm.org/route/v1/driving"
SEPEDA = "https://routing.openstreetmap.de/routed-bike/route/v1/driving"
# kendaraan: (server, pengali durasi, kecepatan rata-rata km/jam untuk perkiraan cadangan)
PROFIL = {"🚗 Mobil": (OSRM, 1.0, 65), "🏍️ Motor": (OSRM, 1.1, 50), "🚌 Bus": (OSRM, 1.35, 45), "🚲 Sepeda": (SEPEDA, 1.0, 15)}


def hav(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def jalan_utama(rt):
    tot = {}
    for leg in rt["legs"]:
        for s in leg["steps"]:
            if s.get("name"):
                tot[s["name"]] = tot.get(s["name"], 0) + s["distance"]
    return ", ".join(n for n, _ in sorted(tot.items(), key=lambda x: -x[1])[:3])


@st.cache_data(ttl=3600, show_spinner=False)
def ambil_rute(base, titik, alt):
    koord = ";".join(f"{lon},{lat}" for lat, lon in titik)
    r = requests.get(f"{base}/{koord}", timeout=15, headers={"User-Agent": "student-java-route-finder"},
                     params={"overview": "full", "geometries": "geojson", "steps": "true", "alternatives": "true" if alt else "false"})
    r.raise_for_status()
    d = r.json()
    if d.get("code") != "Ok":
        raise ValueError(d.get("code"))
    return [{"km": x["distance"] / 1000, "detik": x["duration"], "lewat": jalan_utama(x),
             "geo": [(la, lo) for lo, la in x["geometry"]["coordinates"]]} for x in d["routes"]]


def peta(titik, rute, pilih):
    m = folium.Map(location=[-7.4, 110.3], zoom_start=7, tiles="OpenStreetMap")
    for nama, (la, lo) in KOTA.items():
        folium.CircleMarker((la, lo), radius=4, color="#6b665c", fill=True, tooltip=nama).add_to(m)
    for i, r in enumerate(rute):
        if i != pilih:
            folium.PolyLine(r["geo"], color="#6b8cff", weight=4, opacity=0.6).add_to(m)
    if rute:
        folium.PolyLine(rute[pilih]["geo"], color="#ff6b1a", weight=6, opacity=0.95).add_to(m)
        folium.Marker(titik[0], icon=folium.Icon(color="green", icon="play"), tooltip="Start").add_to(m)
        folium.Marker(titik[-1], icon=folium.Icon(color="red", icon="stop"), tooltip="Tujuan").add_to(m)
        m.fit_bounds(rute[pilih]["geo"])
    return m


def fmt(detik):
    mnt = int(round(detik / 60))
    return f"{mnt // 60} jam {mnt % 60} menit"


def halaman_rute():
    header("JAVA ROUTE FINDER", "Pilih kota asal, tujuan, dan kendaraan untuk melihat rute, pilihan jalur, dan estimasi waktu perjalanan.")
    kiri, kanan = st.columns([1, 1.5])
    with kiri.container(border=True):
        sec("📍 Select Your Route")
        asal = st.selectbox("Start City", list(KOTA), index=list(KOTA).index("Jakarta"))
        tujuan = st.selectbox("Destination City", list(KOTA), index=list(KOTA).index("Surakarta (Solo)"))
        kendaraan = st.radio("Vehicle", list(PROFIL), horizontal=True)
        via = st.multiselect("Lewat kota (opsional)", [k for k in KOTA if k not in (asal, tujuan)])
        sec("🔧 Routing Options")
        pakai_osrm = st.checkbox("Use OSRM for accurate routing (recommended)", value=True)
        alt = st.checkbox("Show alternative routes", value=True)
        berangkat = st.time_input("Jam berangkat", value=datetime.strptime("08:00", "%H:%M").time())
        istirahat = st.checkbox("Tambah istirahat 15 menit tiap 3 jam", value=True)
        cari = st.button("🔎 Find Route")

    if cari:
        if asal == tujuan:
            st.session_state.hasil = None
            kiri.warning("Kota asal dan tujuan harus berbeda.")
        else:
            titik = tuple([KOTA[asal]] + [KOTA[v] for v in via] + [KOTA[tujuan]])
            base, faktor, v = PROFIL[kendaraan]
            try:
                if not pakai_osrm:
                    raise RuntimeError("osrm off")
                with st.spinner("Mencari rute..."):
                    rute = ambil_rute(base, titik, alt and not via)
                for r in rute:
                    r["detik"] = r["detik"] * faktor
                sumber = "OSRM"
            except Exception:
                km = sum(hav(a, b) for a, b in zip(titik, titik[1:])) * 1.3
                rute = [{"km": km, "detik": km / v * 3600, "lewat": "garis lurus x 1,3 (perkiraan)", "geo": list(titik)}]
                sumber = "PERKIRAAN"
            st.session_state.hasil = dict(titik=titik, rute=rute, sumber=sumber, kendaraan=kendaraan, istirahat=istirahat, berangkat=berangkat)

    h = st.session_state.get("hasil")
    with kanan.container(border=True):
        sec("🗺️ Interactive Java Map")
        pilih = 0
        if h:
            if h["sumber"] == "PERKIRAAN":
                st.warning("Server rute tidak bisa dihubungi atau OSRM dimatikan. Yang tampil adalah perkiraan garis lurus, bukan jalan sebenarnya.")
            pilih = st.radio("Pilih rute", range(len(h["rute"])), format_func=lambda i: (
                f"Rute {i + 1}{' (tercepat)' if i == 0 else ''}: {h['rute'][i]['km']:.0f} km, {fmt(h['rute'][i]['detik'])}"
                f" | lewat {h['rute'][i]['lewat'] or '-'}"))
            r = h["rute"][pilih]
            detik = r["detik"] + (int(r["detik"] // 10800) * 900 if h["istirahat"] else 0)
            tiba = datetime.combine(date.today(), h["berangkat"]) + timedelta(seconds=detik)
            hari = (tiba.date() - date.today()).days
            a, b, c = st.columns(3)
            a.metric("Jarak", f"{r['km']:.0f} km")
            b.metric("Estimasi waktu", fmt(detik))
            c.metric("Perkiraan tiba", tiba.strftime("%H:%M") + (f" (+{hari} hari)" if hari else ""))
        st_folium(peta(h["titik"] if h else (), h["rute"] if h else [], pilih), height=470, use_container_width=True, returned_objects=[])
        if h:
            st.caption("Waktu motor dan bus dihitung dari waktu mobil dengan pengali (1,1 dan 1,35). Itu perkiraan, bukan data resmi.")


# =========================== TEAM ===========================
def halaman_tim():
    st.markdown(f'<div class="banner"><h1>TEAM MEMBER PROFILES</h1><p>Meet the talented team behind {NAMA_PROYEK}</p></div>', unsafe_allow_html=True)
    for k, m in zip(st.columns(len(TIM)), TIM):
        with k:
            foto = os.path.join("foto", m["foto"]) if m["foto"] else ""
            if foto and os.path.exists(foto):
                st.image(foto, use_container_width=True)
                st.markdown(f'<div class="card"><h3>{m["nama"]}</h3><p>{m["nim"]}</p><p>{m["peran"]}</p></div>', unsafe_allow_html=True)
            else:
                ini = "".join(w[0] for w in m["nama"].split()[:2]).upper()
                st.markdown(f'<div class="card"><div class="avatar">{ini}</div><h3>{m["nama"]}</h3><p>{m["nim"]}</p><p>{m["peran"]}</p></div>', unsafe_allow_html=True)


# =========================== NAVIGASI ===========================
HALAMAN = {"👥 TEAM PROFILES": halaman_tim, "📊 GRAPH MATRIX APP": halaman_matriks, "🗺️ JAVA ROUTE FINDER": halaman_rute}
st.session_state.setdefault("halaman", "👥 TEAM PROFILES")
with st.sidebar:
    st.markdown(f'<div class="side-title">🌐 {JUDUL}</div><div class="side-sub">{SUBJUDUL}</div><hr>', unsafe_allow_html=True)
    for nama in HALAMAN:
        if st.button(nama, key=f"nav_{nama}", use_container_width=True):
            st.session_state.halaman = nama
HALAMAN[st.session_state.halaman]()
