"""SAHİBİ: Muhammet — PageRank ve Ters PageRank. Çıktı: outputs/pagerank.csv"""
import networkx as nx
import pandas as pd

def pagerank_table(G: nx.DiGraph, alpha: float = 0.85) -> pd.DataFrame:
    df = pd.DataFrame({
        "pagerank_count": nx.pagerank(G, alpha=alpha, weight="count"),
        "pagerank_fee": nx.pagerank(G, alpha=alpha, weight="fee"),
        "reverse_pagerank": nx.pagerank(G.reverse(), alpha=alpha, weight="count"),
    })
    return df.sort_values("pagerank_count", ascending=False).rename_axis("club").reset_index()
