"""SAHİBİ: Yunus — derece dağılımı, yoğunluk, çap. Çıktı: outputs/stats.csv"""
import networkx as nx
import pandas as pd


def basic_stats(G: nx.DiGraph, U: nx.Graph) -> pd.DataFrame:
    """Çap en büyük bağlı parçada hesaplanır (ağ tek parça olmayabilir)."""
    giant = U.subgraph(max(nx.connected_components(U), key=len))
    rows = {
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "transfers": int(sum(d["count"] for _, _, d in G.edges(data=True))),
        "density": nx.density(G),
        "components": nx.number_connected_components(U),
        "giant_size": giant.number_of_nodes(),
        "diameter": nx.diameter(giant),
        "avg_degree": sum(dict(U.degree()).values()) / U.number_of_nodes(),
    }
    return pd.DataFrame(rows.items(), columns=["metric", "value"])


def degree_table(G: nx.DiGraph) -> pd.DataFrame:
    df = pd.DataFrame({"in_degree": dict(G.in_degree()), "out_degree": dict(G.out_degree())})
    return df.rename_axis("club").reset_index()
