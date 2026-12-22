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


def value_correlation(pr: pd.DataFrame, values: pd.DataFrame) -> pd.DataFrame:
    """PageRank sırası kadro değeri sırasıyla ne kadar uyuşuyor? (Spearman)"""
    from scipy.stats import spearmanr
    m = pr.merge(values, on="club")
    rows = []
    for col in ("pagerank_count", "pagerank_fee", "reverse_pagerank"):
        rho, p = spearmanr(m[col], m["squad_value"])
        rows.append({"measure": col, "spearman": rho, "p_value": p})
    return pd.DataFrame(rows)


def top_overlap(pr: pd.DataFrame, a: str = "pagerank_count", b: str = "pagerank_fee", k: int = 10) -> int:
    """İki sıralamanın ilk k'sında ortak kulüp sayısı."""
    return len(set(pr.nlargest(k, a)["club"]) & set(pr.nlargest(k, b)["club"]))
