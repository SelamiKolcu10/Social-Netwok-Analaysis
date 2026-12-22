"""SAHİBİ: Selami — Louvain ve Betweenness. Çıktı: outputs/communities.csv, outputs/betweenness.csv"""
import networkx as nx
import pandas as pd

def louvain(U: nx.Graph, seed: int = 42):
    groups = nx.community.louvain_communities(U, weight="count", seed=seed)
    groups = sorted(groups, key=len, reverse=True)
    q = nx.community.modularity(U, groups, weight="count")
    rows = [(c, i) for i, g in enumerate(groups) for c in sorted(g)]
    return pd.DataFrame(rows, columns=["club", "community"]), q

def betweenness(U: nx.Graph) -> pd.DataFrame:
    # Ağırlık verilmez: NetworkX ağırlığı "uzaklık" sayar, çok transfer uzak görünür.
    s = pd.Series(nx.betweenness_centrality(U), name="betweenness")
    return s.sort_values(ascending=False).rename_axis("club").reset_index()
