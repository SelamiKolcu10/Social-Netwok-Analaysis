"""SAHİBİ: Yunus — derece dağılımı, yoğunluk, çap.
Çıktı: outputs/stats.csv, outputs/degrees.csv, outputs/degree_distribution.csv"""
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
    """in/out_degree: kaç farklı kulüpten aldı / kaçına sattı. degree: yönsüz komşu sayısı."""
    df = pd.DataFrame({"in_degree": dict(G.in_degree()), "out_degree": dict(G.out_degree()),
                       "degree": dict(G.to_undirected().degree())})
    return df.sort_values("degree", ascending=False).rename_axis("club").reset_index()


def degree_distribution(degrees: pd.Series, network: str) -> pd.DataFrame:
    """Derece dağılımı: her derece değerinde kaç kulüp var, P(k) ve P(K ≥ k)."""
    n = degrees.value_counts().sort_index()
    return pd.DataFrame({"network": network, "degree": n.index, "clubs": n.values,
                         "p": n.values / n.sum(), "ccdf": n[::-1].cumsum()[::-1].values / n.sum()})
