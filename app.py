import streamlit as st
import networkx as nx
import folium
import requests
import math
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from itertools import islice

from streamlit_folium import st_folium


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Java Route | Graph Theory",
    page_icon="🌏",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. COLORS AND FONTS
# ==========================================

NAVY = "#142B45"
TEAL = "#168C8C"
SKY = "#8ECAE6"
BEIGE = "#F5F0E6"
WHITE = "#FFFFFF"

# Colors for the dark network graph (like the GraphLab screenshot)
GRAPH_BG = "#FFFFFF"
GRAPH_EDGE = "#B0B7C3"
GRAPH_NODE = "#8B0000"
GRAPH_PATH = "#FFC300"


# ==========================================
# 3. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #142B45;
}

.stApp {
    background-color: #F5F0E6;
}

section[data-testid="stSidebar"] {
    background-color: #142B45;
}

section[data-testid="stSidebar"] * {
    color: white;
}

.stButton > button {
    background-color: #168C8C;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px 22px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #116F70;
    color: white;
    border: none;
}

.hero {
    background: linear-gradient(120deg, #142B45, #116F80);
    padding: 45px;
    border-radius: 22px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white !important;
    font-size: 43px;
    line-height: 1.2;
}

.hero p {
    color: #E5F3F5;
    font-size: 16px;
}

.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 29px;
    color: #142B45;
    margin-top: 25px;
    margin-bottom: 15px;
}

.info-card {
    background: white;
    padding: 23px;
    border-radius: 17px;
    border: 1px solid #E4DED3;
    min-height: 125px;
}

.info-card h3 {
    font-size: 17px;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: #526477;
    margin-bottom: 8px;
}

.info-card h2 {
    font-family: 'Playfair Display', serif !important;
    color: #142B45;
    font-size: 30px;
    margin: 0;
}

.route-box {
    background: white;
    border-left: 6px solid #168C8C;
    padding: 16px 20px;
    border-radius: 12px;
    font-size: 16px;
    color: #142B45;
    margin-bottom: 15px;
}

.small-text {
    color: #68798A;
    font-size: 13px;
}

.footer {
    text-align: center;
    color: #788696;
    padding: 30px;
    font-size: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. JAVA CITIES AND COORDINATES
# ==========================================

cities = {
    "Jakarta": (-6.2088, 106.8456),
    "Bogor": (-6.5971, 106.8060),
    "Bandung": (-6.9175, 107.6191),
    "Cirebon": (-6.7320, 108.5523),
    "Semarang": (-6.9667, 110.4167),
    "Yogyakarta": (-7.7956, 110.3695),
    "Surakarta": (-7.5755, 110.8243),
    "Madiun": (-7.6298, 111.5239),
    "Surabaya": (-7.2575, 112.7521),
    "Malang": (-7.9666, 112.6326),
    "Jember": (-8.1724, 113.7000),
    "Banyuwangi": (-8.2191, 114.3691),
    "Tegal": (-6.8694, 109.1402),
    "Pekalongan": (-6.8898, 109.6753),
    "Purwokerto": (-7.4243, 109.2396),
    "Kebumen": (-7.6681, 109.6522),
    "Magelang": (-7.4797, 110.2177),
    "Kediri": (-7.8480, 112.0178),
    "Pasuruan": (-7.6453, 112.9075),
    "Probolinggo": (-7.7543, 113.2159)
}


# ==========================================
# 5. GRAPH EDGES (WEIGHTED, APPROX. ROAD KM)
# ==========================================
# Each edge = a direct road connection between two neighbouring cities.
# The weight is an approximate road distance in kilometres.
# You can edit these numbers if your group has more accurate data.

edges = [
    ("Jakarta", "Bogor", 60),
    ("Jakarta", "Bandung", 150),
    ("Jakarta", "Cirebon", 220),
    ("Bogor", "Bandung", 125),
    ("Bandung", "Cirebon", 130),
    ("Bandung", "Purwokerto", 250),
    ("Cirebon", "Tegal", 75),
    ("Tegal", "Pekalongan", 65),
    ("Tegal", "Purwokerto", 90),
    ("Pekalongan", "Semarang", 100),
    ("Purwokerto", "Kebumen", 75),
    ("Kebumen", "Yogyakarta", 100),
    ("Semarang", "Magelang", 75),
    ("Magelang", "Yogyakarta", 45),
    ("Semarang", "Surakarta", 100),
    ("Semarang", "Surabaya", 350),
    ("Yogyakarta", "Surakarta", 65),
    ("Surakarta", "Madiun", 115),
    ("Madiun", "Kediri", 100),
    ("Madiun", "Surabaya", 170),
    ("Kediri", "Malang", 100),
    ("Kediri", "Surabaya", 125),
    ("Surabaya", "Malang", 90),
    ("Surabaya", "Pasuruan", 60),
    ("Malang", "Pasuruan", 55),
    ("Malang", "Jember", 180),
    ("Pasuruan", "Probolinggo", 40),
    ("Probolinggo", "Jember", 100),
    ("Probolinggo", "Banyuwangi", 200),
    ("Jember", "Banyuwangi", 100),
]

# Average speeds (km/h) used to ESTIMATE travel time from graph distance
average_speed = {
    "Private Car": 60,
    "Motorcycle": 50,
    "Intercity Bus": 45,
    "Train": 70,
}


def build_java_graph(excluded=None):
    """Build a weighted undirected graph of Java cities."""
    excluded = excluded or []
    G = nx.Graph()
    for city in cities:
        if city not in excluded:
            G.add_node(city)
    for u, v, w in edges:
        if u not in excluded and v not in excluded:
            G.add_edge(u, v, weight=w)
    return G


def format_duration(minutes_total):
    hours = int(minutes_total // 60)
    minutes = int(round(minutes_total % 60))
    if minutes == 60:
        hours += 1
        minutes = 0
    return f"{hours} hr {minutes} min" if hours else f"{minutes} min"


def draw_network(G, path):
    """Draw the Java network graph and highlight the shortest path."""
    # Use real coordinates: x = longitude, y = latitude
    pos = {city: (cities[city][1], cities[city][0]) for city in G.nodes}
    path_edges = set(zip(path, path[1:])) | set(zip(path[1:], path))

    normal_edges = [e for e in G.edges if e not in path_edges]
    highlight_edges = [e for e in G.edges if e in path_edges]

    fig, ax = plt.subplots(figsize=(13, 5.5), dpi=200)
    fig.patch.set_facecolor(GRAPH_BG)
    ax.set_facecolor(GRAPH_BG)

    nx.draw_networkx_edges(
        G, pos, edgelist=normal_edges, ax=ax,
        edge_color=GRAPH_EDGE, width=1.5
    )
    nx.draw_networkx_edges(
        G, pos, edgelist=highlight_edges, ax=ax,
        edge_color=GRAPH_PATH, width=4.5
    )

    edge_labels = nx.get_edge_attributes(G, "weight")
    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=edge_labels, ax=ax,
        font_size=9, font_color="#000000", font_weight="bold",
        bbox=dict(facecolor="white", edgecolor="none", alpha=1, pad=1)
    )

    node_colors = [
        GRAPH_PATH if city in path else GRAPH_NODE for city in G.nodes
    ]
    nx.draw_networkx_nodes(
        G, pos, ax=ax, node_color=node_colors,
        node_size=420, edgecolors="black", linewidths=1
    )
    nx.draw_networkx_labels(
        G, {c: (x, y + 0.12) for c, (x, y) in pos.items()}, ax=ax,
        font_size=8, font_color="black", font_weight="bold"
    )

    ax.axis("off")
    plt.tight_layout()
    return fig


# ==========================================
# 5b. GNN HELPERS (GCN WITH NUMPY)
# ==========================================

def haversine_km(a, b):
    """Straight-line distance (km) between two (lat, lon) points."""
    lat1, lon1 = map(math.radians, a)
    lat2, lon2 = map(math.radians, b)
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * math.asin(math.sqrt(h))


def train_gnn(G, cities, source, hidden=16, epochs=300,
              train_ratio=0.6, lr=0.02, seed=42):
    """
    Train a 2-layer Graph Convolutional Network (GCN) with NumPy.
    Task: estimate the road shortest-path distance from `source`
    to every city (node regression). Labels come from Dijkstra.
    """
    rng = np.random.default_rng(seed)
    names = list(G.nodes)
    n = len(names)
    idx = {c: i for i, c in enumerate(names)}

    # --- normalised adjacency:  A_hat = D^-1/2 (A + I) D^-1/2 ---
    A = nx.to_numpy_array(G, nodelist=names, weight=None)
    A_tilde = A + np.eye(n)
    d_inv_sqrt = np.diag(1.0 / np.sqrt(A_tilde.sum(axis=1)))
    A_hat = d_inv_sqrt @ A_tilde @ d_inv_sqrt

    # --- node features ---
    lats = np.array([cities[c][0] for c in names])
    lons = np.array([cities[c][1] for c in names])
    straight = np.array([haversine_km(cities[source], cities[c]) for c in names])
    degree = A.sum(axis=1)
    is_source = np.array([1.0 if c == source else 0.0 for c in names])

    def norm(v):
        return (v - v.mean()) / (v.std() + 1e-9)

    X = np.column_stack([
        norm(lats), norm(lons), straight / 1000.0, norm(degree), is_source
    ])

    # --- labels: true shortest distance from Dijkstra ---
    dist = nx.single_source_dijkstra_path_length(G, source, weight="weight")
    y_true = np.array([dist.get(c, np.nan) for c in names])
    reachable = ~np.isnan(y_true)
    # The GNN learns the *detour* (road distance - straight-line distance),
    # which is a much smoother signal than the raw distance.
    y = (np.nan_to_num(y_true) - straight) / 1000.0

    # --- train / test split (source is always a training node) ---
    candidates = [i for i in range(n) if reachable[i] and names[i] != source]
    rng.shuffle(candidates)
    n_train = max(2, int(round(train_ratio * len(candidates))))
    train_idx = set(candidates[:n_train]) | {idx[source]}
    train_mask = np.array([1.0 if i in train_idx else 0.0 for i in range(n)])
    test_mask = np.array([
        1.0 if (i not in train_idx and reachable[i]) else 0.0
        for i in range(n)
    ])

    # --- weights ---
    f = X.shape[1]
    W1 = rng.normal(0, np.sqrt(2.0 / f), (f, hidden))
    b1 = np.zeros(hidden)
    W2 = rng.normal(0, np.sqrt(1.0 / hidden), (hidden, 1))
    b2 = np.zeros(1)
    params = [W1, b1, W2, b2]
    m_ = [np.zeros_like(p) for p in params]
    v_ = [np.zeros_like(p) for p in params]

    AX = A_hat @ X
    losses = []
    for t in range(1, epochs + 1):
        # forward
        Z1 = AX @ W1 + b1
        H1 = np.maximum(Z1, 0)
        AH = A_hat @ H1
        Z2 = (AH @ W2 + b2).ravel()

        err = (Z2 - y) * train_mask
        loss = float((err ** 2).sum() / train_mask.sum())
        losses.append(loss)

        # backward
        dZ2 = (2 * err / train_mask.sum()).reshape(-1, 1)
        dW2 = AH.T @ dZ2
        db2 = dZ2.sum(axis=0)
        dH1 = A_hat @ dZ2 @ W2.T
        dZ1 = dH1 * (Z1 > 0)
        dW1 = AX.T @ dZ1
        db1 = dZ1.sum(axis=0)
        grads = [dW1, db1, dW2, db2]

        # Adam update
        for k, (p, g) in enumerate(zip(params, grads)):
            m_[k] = 0.9 * m_[k] + 0.1 * g
            v_[k] = 0.999 * v_[k] + 0.001 * g ** 2
            m_hat = m_[k] / (1 - 0.9 ** t)
            v_hat = v_[k] / (1 - 0.999 ** t)
            p -= lr * m_hat / (np.sqrt(v_hat) + 1e-8)
            if k in (0, 2):
                p *= (1 - 1e-3)               # weight decay

    # final prediction
    H1 = np.maximum(AX @ W1 + b1, 0)
    detour = (A_hat @ H1 @ W2 + b2).ravel() * 1000.0
    pred = np.maximum(straight + detour, 0)
    pred[idx[source]] = 0.0                      # the source is distance 0

    rows = []
    for i, c in enumerate(names):
        if not reachable[i]:
            continue
        rows.append({
            "City": c,
            "Set": "Train" if i in train_idx else "Test",
            "Dijkstra (km)": round(float(y_true[i]), 1),
            "Straight-line (km)": round(float(straight[i]), 1),
            "GNN Estimate (km)": round(float(pred[i]), 1),
            "Error (km)": round(float(abs(pred[i] - y_true[i])), 1),
        })

    def mae(mask):
        sel = mask.astype(bool)
        return float(np.abs(pred[sel] - y_true[sel]).mean()) if sel.any() else float("nan")

    return {
        "rows": rows,
        "losses": losses,
        "mae_train": mae(train_mask),
        "mae_test": mae(test_mask),
        "mae_straight": float(np.abs(straight[test_mask.astype(bool)] - y_true[test_mask.astype(bool)]).mean()) if test_mask.any() else float("nan"),
        "A_hat": A_hat,
        "names": names,
    }


# ==========================================
# 6. OSRM ROUTE FUNCTION (REAL ROADS)
# ==========================================

@st.cache_data(ttl=900)
def get_route(start, end):
    """Get a driving route from the public OSRM routing service."""
    start_lat, start_lon = start
    end_lat, end_lon = end

    url = (
        "https://router.project-osrm.org/route/v1/driving/"
        f"{start_lon},{start_lat};{end_lon},{end_lat}"
        "?overview=full&geometries=geojson&steps=false"
    )

    try:
        response = requests.get(
            url,
            headers={"User-Agent": "JavaRouteStudentProject/1.0"},
            timeout=25
        )
        response.raise_for_status()
        data = response.json()

        if data.get("code") != "Ok" or not data.get("routes"):
            return {"status": "NO_ROUTE"}

        route = data["routes"][0]
        coordinates = [
            [point[1], point[0]]
            for point in route["geometry"]["coordinates"]
        ]

        return {
            "status": "OK",
            "coordinates": coordinates,
            "distance": route["distance"] / 1000,
            "duration": route["duration"] / 60,
        }

    except requests.RequestException as error:
        return {"status": "CONNECTION_ERROR", "message": str(error)}
    except (KeyError, IndexError, TypeError, ValueError) as error:
        return {"status": "DATA_ERROR", "message": str(error)}


# ==========================================
# 7. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.markdown(
    "<h2 style='color:white;'>🌏 Java Route</h2>",
    unsafe_allow_html=True
)

st.sidebar.markdown(
    "<p style='color:#B8DDE5;'>Graph Theory Project</p>",
    unsafe_allow_html=True
)

menu = st.sidebar.radio(
    "NAVIGATION",
    [
        "Home",
        "Team Profiles",
        "Graph Matrix",
        "Java Route Finder",
        "GNN"
    ]
)

st.sidebar.markdown("---")

st.sidebar.markdown(
    "<p style='font-size:12px;color:#B8DDE5;'>"
    "Explore · Plan · Travel<br>"
    "Graph Theory Application"
    "</p>",
    unsafe_allow_html=True
)


# ==========================================
# 8. HOME / DASHBOARD
# ==========================================

if menu == "Home":

    st.markdown("""
    <div class="hero">
        <p style="letter-spacing:4px;font-size:12px;">
            EXPLORE · PLAN · TRAVEL
        </p>
        <h1>Discover the Best Route<br>Across Java</h1>
        <p>
            With Graph Theory, explore the network,
            find the shortest path, and travel smarter.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">Project Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="info-card">
            <h3>City Locations</h3>
            <h2>{len(cities)}</h2>
            <p class="small-text">Cities across Java Island</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="info-card">
            <h3>Road Connections</h3>
            <h2>{len(edges)}</h2>
            <p class="small-text">Weighted edges in the graph</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="info-card">
            <h3>Algorithm</h3>
            <h2>Dijkstra</h2>
            <p class="small-text">Shortest path + real road routing</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">About This Project</div>',
        unsafe_allow_html=True
    )

    st.write("""
    Java Route is an interactive application based on
    Discrete Mathematics and Graph Theory.

    This project represents cities as vertices and connections
    between cities as edges. It demonstrates how graph concepts
    can be used to understand networks and shortest paths.
    """)

    st.info(
        "Explore the navigation menu to discover the project features."
    )


# ==========================================
# 9. TEAM PROFILES
# ==========================================

elif menu == "Team Profiles":

    st.markdown(
        '<div class="section-title">Meet Our Team</div>',
        unsafe_allow_html=True
    )

    st.write("The people behind this Graph Theory project.")

    members = [
        {
            "name": "Muh Fauzi Fathurrahim Hubu",
            "role": "Project Leader",
            "description": "Responsible for project planning and development.",
            "photo": "assets/anggota1.jpg"
        },
        {
            "name": "Jacqualin Naftaly Belicia",
            "role": "Research & Analysis",
            "description": "Responsible for research and graph analysis.",
            "photo": "assets/anggota2.jpg"
        },
        {
            "name": "Fidela Magda Noreen",
            "role": "UI & Documentation",
            "description": "Responsible for interface design and documentation.",
            "photo": "assets/anggota3.jpg"
        }
    ]

    cols = st.columns(3)

    for index, member in enumerate(members):
        with cols[index]:
            with st.container(border=True):
                try:
                    st.image(member["photo"], width=200)
                except Exception:
                    st.markdown("👤")

                st.markdown(
                    f"<h3>{member['name']}</h3>",
                    unsafe_allow_html=True
                )
                st.markdown(
                    f"<p style='color:#168C8C;font-weight:700;'>"
                    f"{member['role']}</p>",
                    unsafe_allow_html=True
                )
                st.write(member["description"])


# ==========================================
# 10. GRAPH MATRIX
# ==========================================

elif menu == "Graph Matrix":

    st.markdown(
        '<div class="section-title">Graph Matrix</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Explore graph structures, vertices, edges, and adjacency matrices."
    )

    graph_type = st.selectbox(
        "Choose Graph Type",
        ["Complete Graph", "Path Graph", "Cycle Graph", "Random Graph"]
    )

    number = st.slider(
        "Number of Vertices",
        min_value=3,
        max_value=10,
        value=5
    )

    nodes = list(range(1, number + 1))

    if graph_type == "Random Graph":
        max_edges = number * (number - 1) // 2
        num_edges = st.slider(
            "Number of Edges",
            min_value=number - 1,
            max_value=max_edges,
            value=min(number + 2, max_edges)
        )
        G = nx.gnm_random_graph(number, num_edges, seed=42)
        G = nx.relabel_nodes(G, {i: i + 1 for i in range(number)})
    elif graph_type == "Complete Graph":
        G = nx.complete_graph(nodes)
    elif graph_type == "Path Graph":
        G = nx.path_graph(nodes)
    else:
        G = nx.cycle_graph(nodes)

    st.markdown("### Graph Visualization")

    positions = nx.spring_layout(G, seed=42)

    fig, ax = plt.subplots(figsize=(9, 5))

    nx.draw_networkx(
        G,
        positions,
        ax=ax,
        node_color=SKY,
        edge_color=TEAL,
        node_size=1300,
        font_size=12,
        font_weight="bold",
        font_color=NAVY,
        width=2
    )

    ax.set_facecolor(BEIGE)
    fig.patch.set_facecolor(BEIGE)
    ax.axis("off")

    st.pyplot(fig)
    plt.close(fig)

    st.markdown("### Adjacency Matrix")

    matrix = nx.to_numpy_array(G, nodelist=nodes, dtype=int)
    st.dataframe(matrix, use_container_width=True)

    st.markdown("### Vertex Degrees")

    degree_data = {
        "Vertex": nodes,
        "Degree": [G.degree(node) for node in nodes]
    }
    st.dataframe(degree_data, use_container_width=True)

    st.markdown("### Graph Information")

    c1, c2, c3 = st.columns(3)
    c1.metric("Vertices", G.number_of_nodes())
    c2.metric("Edges", G.number_of_edges())
    c3.metric("Graph Type", graph_type)


# ==========================================
# 11. JAVA ROUTE FINDER
# ==========================================

elif menu == "Java Route Finder":

    st.markdown("""
    <div class="hero">
        <p style="letter-spacing:3px;font-size:12px;">
            JAVA ISLAND NETWORK
        </p>
        <h1>Find Your Best Route</h1>
        <p>
            Pick two cities, choose a method, and compare the results.
        </p>
    </div>
    """, unsafe_allow_html=True)

    city_names = list(cities.keys())

    col1, col2 = st.columns(2)
    with col1:
        start_city = st.selectbox("Starting Point", city_names, index=0)
    with col2:
        end_city = st.selectbox("Destination", city_names, index=9)

    method = st.radio(
        "Route Method",
        [
            "Shortest Path (Dijkstra on Graph)",
            "Real Road Route (OSRM Map)"
        ],
        horizontal=True
    )

    # ------------------------------------------
    # METHOD A: DIJKSTRA ON THE JAVA GRAPH
    # ------------------------------------------
    if method == "Shortest Path (Dijkstra on Graph)":

        c1, c2, c3 = st.columns(3)
        with c1:
            transport = st.selectbox(
                "Transportation (for time estimate)",
                list(average_speed.keys())
            )
        with c2:
            avoid = st.multiselect(
                "Avoid cities (optional)",
                [c for c in city_names if c not in (start_city, end_city)]
            )
        with c3:
            via = st.multiselect(
                "Must pass through (optional)",
                [
                    c for c in city_names
                    if c not in (start_city, end_city) and c not in avoid
                ]
            )

        if start_city == end_city:
            st.warning("Please select two different cities.")
        else:
            current_dijkstra = (
                start_city, end_city, transport, tuple(avoid), tuple(via)
            )

            if st.button("Find the Route", key="find_dijkstra_route"):
                st.session_state.dijkstra_selection = current_dijkstra

            # Results only appear after the button is pressed, and are
            # hidden again if the selections change.
            if st.session_state.get("dijkstra_selection") != current_dijkstra:
                st.info(
                    "Choose your cities and press Find the Route "
                    "to see the result."
                )
            else:
                G = build_java_graph(excluded=avoid)

                path = None
                route_options = []

                try:
                    if via:
                        # Keep only simple routes that pass through every
                        # required city, then take the 3 shortest ones.
                        needed = set(via)
                        for candidate in islice(
                            nx.shortest_simple_paths(
                                G, start_city, end_city, weight="weight"
                            ), 3000
                        ):
                            if needed.issubset(candidate):
                                route_options.append(candidate)
                                if len(route_options) == 3:
                                    break

                        if route_options:
                            path = route_options[0]
                            total_km = nx.path_weight(G, path, weight="weight")
                        else:
                            st.error(
                                "No route passes through all the required "
                                "cities. Remove a city from the "
                                "Must pass through list or the avoid list."
                            )
                    else:
                        path = nx.dijkstra_path(
                            G, start_city, end_city, weight="weight"
                        )
                        total_km = nx.dijkstra_path_length(
                            G, start_city, end_city, weight="weight"
                        )
                        route_options = list(islice(
                            nx.shortest_simple_paths(
                                G, start_city, end_city, weight="weight"
                            ), 3
                        ))
                except nx.NetworkXNoPath:
                    st.error(
                        f"No path from {start_city} to {end_city} with the "
                        "selected cities avoided. Remove a city from the "
                        "avoid list and try again."
                    )
                    path = None

                if path:
                    speed = average_speed[transport]
                    est_minutes = total_km / speed * 60

                    st.markdown(
                        f"<div class='route-box'><b>Route:</b> "
                        f"{' → '.join(path)}</div>",
                        unsafe_allow_html=True
                    )
                    if via:
                        st.caption(
                            "Required stops: " + ", ".join(via)
                            + (" | Avoided: " + ", ".join(avoid) if avoid else "")
                        )
                    elif avoid:
                        st.caption("Avoided: " + ", ".join(avoid))

                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Total Distance", f"{total_km} km")
                    m2.metric("Estimated Time", format_duration(est_minutes))
                    m3.metric("Cities Passed", len(path))
                    m4.metric("Avg. Speed Used", f"{speed} km/h")

                    st.markdown("### Java Island Network Graph & Map")
                    net_map = folium.Map(
                        location=[-7.3, 110.0],
                        zoom_start=7,
                        tiles="OpenStreetMap"
                    )
                    path_pairs = set(zip(path, path[1:])) | set(zip(path[1:], path))

                    # Possible routes: the shortest path + up to 2 alternatives
                    # (route_options was computed above)
                    alt_pairs = set()
                    alt_nodes = set()
                    for option in route_options:
                        alt_pairs |= set(zip(option, option[1:]))
                        alt_pairs |= set(zip(option[1:], option))
                        alt_nodes |= set(option)

                    def edge_label(text, bg):
                        return folium.DivIcon(
                            icon_size=(34, 16),
                            icon_anchor=(17, 8),
                            html=(
                                "<div style='font-size:11px;font-weight:700;"
                                "color:#000;background:" + bg + ";"
                                "border:1px solid #888;border-radius:4px;"
                                "text-align:center;line-height:14px;'>"
                                + str(text) + "</div>"
                            )
                        )

                    # 1) edges that are not chosen (gray)
                    for u, v, w in edges:
                        if (u, v) in alt_pairs and (u, v) not in path_pairs:
                            folium.PolyLine(
                                [cities[u], cities[v]],
                                color=GRAPH_EDGE, weight=2, opacity=0.9
                            ).add_to(net_map)
                            mid = [
                                (cities[u][0] + cities[v][0]) / 2,
                                (cities[u][1] + cities[v][1]) / 2
                            ]
                            folium.Marker(
                                mid, icon=edge_label(w, "#FFFFFF")
                            ).add_to(net_map)

                    # 2) chosen path (yellow with a dark outline)
                    path_coords = [cities[c] for c in path]
                    folium.PolyLine(
                        path_coords, color="#000000", weight=9, opacity=0.8
                    ).add_to(net_map)
                    folium.PolyLine(
                        path_coords, color=GRAPH_PATH, weight=6, opacity=1,
                        tooltip="Dijkstra shortest path"
                    ).add_to(net_map)
                    for u, v in zip(path, path[1:]):
                        mid = [
                            (cities[u][0] + cities[v][0]) / 2,
                            (cities[u][1] + cities[v][1]) / 2
                        ]
                        folium.Marker(
                            mid, icon=edge_label(G[u][v]["weight"], GRAPH_PATH)
                        ).add_to(net_map)

                    # 3) city nodes
                    for city in alt_nodes:
                        on_path = city in path
                        folium.CircleMarker(
                            location=cities[city],
                            radius=9 if on_path else 7,
                            color="black", weight=2,
                            fill=True,
                            fill_color=GRAPH_PATH if on_path else GRAPH_NODE,
                            fill_opacity=1,
                            tooltip=city
                        ).add_to(net_map)
                        folium.Marker(
                            cities[city],
                            icon=folium.DivIcon(
                                icon_size=(90, 14),
                                icon_anchor=(45, 24),
                                html=(
                                    "<div style='font-size:10px;"
                                    "font-weight:800;color:#000;"
                                    "text-align:center;"
                                    "text-shadow:-1px -1px 0 #fff,"
                                    "1px -1px 0 #fff,-1px 1px 0 #fff,"
                                    "1px 1px 0 #fff;'>"
                                    + city + "</div>"
                                )
                            )
                        ).add_to(net_map)

                    folium.Marker(
                        cities[start_city], tooltip=f"Start: {start_city}",
                        icon=folium.Icon(color="green", icon="play")
                    ).add_to(net_map)
                    folium.Marker(
                        cities[end_city], tooltip=f"Destination: {end_city}",
                        icon=folium.Icon(color="red", icon="flag")
                    ).add_to(net_map)

                    net_map.fit_bounds([cities[c] for c in alt_nodes])
                    st_folium(
                        net_map, key="dijkstra_map",
                        use_container_width=True, height=600
                    )
                    st.caption(
                        "Only the possible routes are shown. The yellow line "
                        "is the shortest path. Gray lines and dark red nodes "
                        "are alternative routes. Numbers on the lines are "
                        "approximate road distances (km)."
                    )

                    option_rows = []
                    for i, option in enumerate(route_options, start=1):
                        option_rows.append({
                            "Option": "Shortest" if i == 1 else f"Alternative {i - 1}",
                            "Route": " → ".join(option),
                            "Total (km)": nx.path_weight(G, option, weight="weight"),
                        })
                    st.dataframe(
                        pd.DataFrame(option_rows),
                        use_container_width=True,
                        hide_index=True
                    )

                    st.markdown("### Step-by-Step Route")
                    steps = []
                    cumulative = 0
                    for i, (u, v) in enumerate(zip(path, path[1:]), start=1):
                        leg = G[u][v]["weight"]
                        cumulative += leg
                        steps.append({
                            "Step": i,
                            "From": u,
                            "To": v,
                            "Distance (km)": leg,
                            "Cumulative (km)": cumulative,
                            "Est. Time": format_duration(leg / speed * 60),
                        })
                    st.dataframe(
                        pd.DataFrame(steps),
                        use_container_width=True,
                        hide_index=True
                    )

                    with st.expander("How Dijkstra found this route"):
                        st.write(
                            "Dijkstra's algorithm starts at the origin with "
                            "distance 0, then repeatedly visits the unvisited "
                            "city with the smallest known distance and updates "
                            "its neighbours. Below is the final shortest "
                            f"distance from **{start_city}** to every city."
                        )
                        all_dist = nx.single_source_dijkstra_path_length(
                            G, start_city, weight="weight"
                        )
                        dist_table = pd.DataFrame(
                            sorted(all_dist.items(), key=lambda x: x[1]),
                            columns=["City", "Shortest Distance (km)"]
                        )
                        st.dataframe(
                            dist_table,
                            use_container_width=True,
                            hide_index=True
                        )

                    st.caption(
                        "Distances are approximate graph weights and time is "
                        "estimated as distance ÷ average speed. For real road "
                        "data, switch to the OSRM method above."
                    )

    # ------------------------------------------
    # METHOD B: REAL ROAD ROUTE (OSRM)
    # ------------------------------------------
    else:

        transport = st.selectbox(
            "Transportation",
            [
                "Private Car",
                "Intercity Bus",
                "TransJakarta",
                "MRT Jakarta",
                "LRT Jakarta",
                "LRT Jabodebek"
            ]
        )

        if "java_route_result" not in st.session_state:
            st.session_state.java_route_result = None
        if "java_route_selection" not in st.session_state:
            st.session_state.java_route_selection = None

        if start_city == end_city:
            st.warning("Please select two different cities.")
            st.session_state.java_route_result = None
            st.session_state.java_route_selection = None

        elif st.button("Calculate Route", key="calculate_java_route"):
            st.session_state.java_route_selection = (
                start_city, end_city, transport
            )

            if transport != "Private Car":
                st.session_state.java_route_result = {
                    "status": "NO_TRANSPORT",
                    "transport": transport
                }
            else:
                with st.spinner("Calculating driving route..."):
                    result = get_route(cities[start_city], cities[end_city])
                st.session_state.java_route_result = result

        current_selection = (start_city, end_city, transport)
        saved_result = st.session_state.java_route_result

        if (
            saved_result is not None
            and st.session_state.java_route_selection == current_selection
        ):
            if saved_result["status"] == "NO_TRANSPORT":
                st.warning(
                    f"No Transportation: OSRM public routing supports road "
                    f"driving routes only. A verified {transport} route is "
                    f"not available in this project."
                )
                st.info(
                    "Distance and travel time are not displayed because a "
                    "verified route for this transportation mode is "
                    "unavailable."
                )

            elif saved_result["status"] == "NO_ROUTE":
                st.warning(
                    f"No Transportation: OSRM could not find a driving "
                    f"route from {start_city} to {end_city}."
                )

            elif saved_result["status"] != "OK":
                st.error(
                    "Unable to retrieve the route. Details: "
                    f"{saved_result.get('message', saved_result['status'])}"
                )

            else:
                route_coordinates = saved_result["coordinates"]
                distance = saved_result["distance"]
                duration = saved_result["duration"]

                st.success("Driving route calculated successfully!")

                c1, c2, c3 = st.columns(3)
                c1.metric("Distance", f"{distance:.2f} km")
                c2.metric("Estimated Duration", format_duration(duration))
                c3.metric("Transportation", "Private Car")

                # Compare with the graph result
                try:
                    graph_km = nx.dijkstra_path_length(
                        build_java_graph(), start_city, end_city,
                        weight="weight"
                    )
                    st.info(
                        f"For comparison: Dijkstra on our graph gives "
                        f"{graph_km} km for {start_city} → {end_city}."
                    )
                except nx.NetworkXNoPath:
                    pass

                google_maps_url = (
                    "https://www.google.com/maps/dir/?api=1"
                    f"&origin={requests.utils.quote(start_city + ', Indonesia')}"
                    f"&destination={requests.utils.quote(end_city + ', Indonesia')}"
                    "&travelmode=driving"
                )
                st.markdown(
                    f"[Open this route in Google Maps]({google_maps_url})"
                )

                st.markdown("### Route Map")
                java_map = folium.Map(
                    location=[-7.3, 110.0],
                    zoom_start=7,
                    tiles="OpenStreetMap"
                )

                for city, coordinates in cities.items():
                    folium.CircleMarker(
                        location=coordinates,
                        radius=5,
                        color=TEAL,
                        fill=True,
                        fill_color=TEAL,
                        fill_opacity=0.8,
                        tooltip=city
                    ).add_to(java_map)

                folium.Marker(
                    cities[start_city],
                    tooltip=f"Start: {start_city}",
                    icon=folium.Icon(color="green", icon="play")
                ).add_to(java_map)

                folium.Marker(
                    cities[end_city],
                    tooltip=f"Destination: {end_city}",
                    icon=folium.Icon(color="red", icon="flag")
                ).add_to(java_map)

                folium.PolyLine(
                    route_coordinates,
                    color=TEAL,
                    weight=5,
                    opacity=0.9,
                    tooltip="OSRM driving route"
                ).add_to(java_map)

                java_map.fit_bounds(route_coordinates)
                st_folium(
                    java_map,
                    key="java_route_map",
                    use_container_width=True,
                    height=550
                )

                st.caption(
                    "Driving distance and estimated duration are provided "
                    "by the public OSRM routing service. Actual travel "
                    "conditions may change. Public OSRM service is provided "
                    "for demonstration and limited use."
                )


# ==========================================
# 12. GNN (GRAPH NEURAL NETWORK)
# ==========================================

elif menu == "GNN":

    st.markdown("""
    <div class="hero">
        <p style="letter-spacing:3px;font-size:12px;">
            GRAPH NEURAL NETWORK
        </p>
        <h1>Estimate Shortest Paths<br>with a GNN</h1>
        <p>
            The same Java Island graph, now used to train a neural
            network that estimates distances between cities.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">How It Works</div>',
        unsafe_allow_html=True
    )

    st.write("""
    A Graph Neural Network (GNN) learns from the structure of a graph.
    Here, every **city is a node** and every **road is an edge**, exactly
    like the Java Route Finder. In each layer, a city collects information
    from its neighbouring cities (message passing) and updates its own
    representation. This project uses a 2-layer Graph Convolutional
    Network (GCN):
    """)

    st.latex(
        r"H^{(l+1)} = \sigma\left(\hat{A}\, H^{(l)} W^{(l)}\right), "
        r"\quad \hat{A} = D^{-1/2}(A + I)D^{-1/2}"
    )

    st.write("""
    **Task:** choose a source city. Dijkstra gives the true shortest
    distance to every city. The GNN only sees the true distance of some
    cities (training set) and must **estimate** the rest (test set), using
    each city's coordinates, number of connections, straight-line distance
    to the source, and its neighbours' information.
    """)

    city_names = list(cities.keys())

    col1, col2 = st.columns(2)
    with col1:
        gnn_source = st.selectbox(
            "Source City", city_names, index=0, key="gnn_source"
        )
    with col2:
        gnn_dest = st.selectbox(
            "Destination City (to estimate)", city_names, index=9,
            key="gnn_dest"
        )

    p1, p2, p3 = st.columns(3)
    with p1:
        hidden_units = st.slider("Hidden Units", 4, 32, 16, step=4)
    with p2:
        epochs = st.slider("Training Epochs", 100, 600, 300, step=100)
    with p3:
        train_ratio = st.slider(
            "Training Data (%)", 30, 80, 60, step=10
        )

    if gnn_source == gnn_dest:
        st.warning("Please select two different cities.")
    else:
        G_java = build_java_graph()
        settings = (
            gnn_source, hidden_units, epochs, train_ratio
        )

        if st.button("Train GNN", key="train_gnn"):
            with st.spinner("Training the GNN..."):
                st.session_state.gnn_result = train_gnn(
                    G_java, cities, gnn_source,
                    hidden=hidden_units, epochs=epochs,
                    train_ratio=train_ratio / 100
                )
            st.session_state.gnn_settings = settings

        result = st.session_state.get("gnn_result")

        if result is not None and st.session_state.get("gnn_settings") == settings:
            table = pd.DataFrame(result["rows"])
            dest_row = table[table["City"] == gnn_dest].iloc[0]

            st.success("GNN training finished!")

            st.markdown(
                f"### Estimate: {gnn_source} → {gnn_dest}"
            )
            m1, m2, m3 = st.columns(3)
            m1.metric("Dijkstra (true)", f"{dest_row['Dijkstra (km)']} km")
            m2.metric(
                "GNN Estimate",
                f"{dest_row['GNN Estimate (km)']} km",
                delta=f"{dest_row['GNN Estimate (km)'] - dest_row['Dijkstra (km)']:+.1f} km",
                delta_color="off"
            )
            m3.metric("City Used In", dest_row["Set"])

            st.markdown("### Model Accuracy")
            a1, a2, a3 = st.columns(3)
            a1.metric("GNN Error (test)", f"{result['mae_test']:.1f} km")
            a2.metric("GNN Error (train)", f"{result['mae_train']:.1f} km")
            a3.metric(
                "Straight-line Baseline Error",
                f"{result['mae_straight']:.1f} km"
            )
            st.caption(
                "Mean absolute error against Dijkstra. Test cities were "
                "hidden during training. A GNN error lower than the "
                "straight-line baseline means the graph structure helped."
            )

            st.markdown("### Shortest Path Used as Reference")
            ref_path = nx.dijkstra_path(
                G_java, gnn_source, gnn_dest, weight="weight"
            )
            st.markdown(
                f"<div class='route-box'><b>Dijkstra route:</b> "
                f"{' → '.join(ref_path)}</div>",
                unsafe_allow_html=True
            )
            fig = draw_network(G_java, ref_path)
            st.pyplot(fig)
            plt.close(fig)

            st.markdown("### Estimates for All Cities")
            st.dataframe(
                table, use_container_width=True, hide_index=True
            )

            g1, g2 = st.columns(2)
            with g1:
                st.markdown("#### Training Loss")
                st.line_chart(
                    pd.DataFrame({"Loss": result["losses"]})
                )
            with g2:
                st.markdown("#### Dijkstra vs GNN")
                fig2, ax2 = plt.subplots(figsize=(5, 4), dpi=150)
                train_df = table[table["Set"] == "Train"]
                test_df = table[table["Set"] == "Test"]
                top = max(table["Dijkstra (km)"].max(),
                          table["GNN Estimate (km)"].max())
                ax2.plot([0, top], [0, top], color=GRAPH_EDGE, linestyle="--")
                ax2.scatter(
                    train_df["Dijkstra (km)"], train_df["GNN Estimate (km)"],
                    color=GRAPH_NODE, label="Train", edgecolors="black"
                )
                ax2.scatter(
                    test_df["Dijkstra (km)"], test_df["GNN Estimate (km)"],
                    color=GRAPH_PATH, label="Test", edgecolors="black"
                )
                ax2.set_xlabel("Dijkstra (km)")
                ax2.set_ylabel("GNN Estimate (km)")
                ax2.legend()
                fig2.tight_layout()
                st.pyplot(fig2)
                plt.close(fig2)

            with st.expander("Normalised adjacency matrix (Â)"):
                st.write(
                    "This is the matrix the GCN uses for message passing "
                    "between connected cities."
                )
                st.dataframe(
                    pd.DataFrame(
                        np.round(result["A_hat"], 2),
                        index=result["names"], columns=result["names"]
                    ),
                    use_container_width=True
                )
        else:
            st.info(
                "Set the parameters above and press Train GNN."
            )


# ==========================================
# 13. FOOTER
# ==========================================

st.markdown("""
<div class="footer">
    <hr>
    <p>JAVA ROUTE · GRAPH THEORY PROJECT</p>
    <p>Explore · Plan · Travel</p>
</div>
""", unsafe_allow_html=True)
