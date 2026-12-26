"""SAHİBİ: Muhammet — ağ kurma. Herkes bu fonksiyonları kullanır."""
import networkx as nx
import pandas as pd

def club_graph(transfers: pd.DataFrame, clubs: pd.DataFrame) -> nx.DiGraph:
    """Yönlü kulüp ağı. count = transfer sayısı, fee = toplam bonservis."""
    G = nx.DiGraph()
    for r in clubs.itertuples():
        G.add_node(r.club, league=r.league)
    for (a, b), g in transfers.groupby(["from_club", "to_club"]):
        G.add_edge(a, b, count=len(g), fee=float(g["fee"].fillna(0).sum()))
    return G

def undirected(G: nx.DiGraph) -> nx.Graph:
    """A→B ve B→A varsa ağırlıkları toplar. G.to_undirected() bunu yapmaz."""
    U = nx.Graph()
    U.add_nodes_from(G.nodes(data=True))
    for a, b, d in G.edges(data=True):
        old = U.get_edge_data(a, b, {"count": 0, "fee": 0.0})
        U.add_edge(a, b, count=old["count"] + d["count"], fee=old["fee"] + d["fee"])
    return U

def hetero_graph(transfers, clubs, nationality=None) -> nx.MultiDiGraph:
    """Dört düğüm türlü ağ. nationality: {oyuncu: ülke}"""
    H = nx.MultiDiGraph()
    for r in clubs.itertuples():
        H.add_node(("club", r.club))
        if pd.isna(r.league):        # geniş ağda ligi bilinmeyen kulüp
            continue
        H.add_edge(("club", r.club), ("league", r.league), type="plays_in")
        if not H.has_edge(("league", r.league), ("country", r.country)):
            H.add_edge(("league", r.league), ("country", r.country), type="located_in")
    for r in transfers.itertuples():
        H.add_edge(("player", r.player), ("club", r.from_club), type="from", season=r.season)
        H.add_edge(("player", r.player), ("club", r.to_club), type="to", season=r.season)
    for p, c in (nationality or {}).items():
        H.add_edge(("player", p), ("country", c), type="nationality")
    return H
