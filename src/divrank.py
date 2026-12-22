"""SAHİBİ: Yunus — DivRank. Çıktı: outputs/divrank.csv"""
import networkx as nx
import numpy as np
import pandas as pd

def divrank(U: nx.Graph, alpha=0.25, lam=0.9, max_iter=1000, tol=1e-10) -> pd.DataFrame:
    nodes = list(U)
    A = nx.to_numpy_array(U, nodelist=nodes, weight="count")
    row = A.sum(axis=1, keepdims=True)
    P0 = np.divide(alpha * A, row, out=np.zeros_like(A), where=row > 0)
    P0 += np.diag(np.where(row.ravel() > 0, 1 - alpha, 1.0))   # kendinde kalma payı
    prior = np.ones(len(nodes)) / len(nodes)
    pi = prior.copy()
    for _ in range(max_iter):
        W = P0 * pi                              # güçlü düğüm daha çok çeker
        W /= W.sum(axis=1, keepdims=True)
        new = (1 - lam) * prior + lam * (pi @ W)
        done = np.abs(new - pi).sum() < tol
        pi = new
        if done:
            break
    df = pd.DataFrame({"club": nodes, "divrank": pi})
    return df.sort_values("divrank", ascending=False, ignore_index=True)


def undirected_pagerank(U: nx.Graph, alpha: float = 0.85) -> pd.DataFrame:
    """Adil karşılaştırma: DivRank yönsüz ağda çalıştığı için PageRank de yönsüz ağda."""
    s = pd.Series(nx.pagerank(U, alpha=alpha, weight="count"), name="pagerank_u")
    return s.sort_values(ascending=False).rename_axis("club").reset_index()


def diversity(rankings: dict, U: nx.Graph, clubs: pd.DataFrame, communities: pd.DataFrame,
              k: int = 10) -> pd.DataFrame:
    """Her sıralamanın ilk k'sı için: kaç farklı lig, kaç farklı Louvain grubu,
    birbirine bağlı (en az bir transfer yapmış) kaç çift. rankings: {ad: [kulüp, ...]}"""
    league = dict(zip(clubs["club"], clubs["league"]))
    group = dict(zip(communities["club"], communities["community"]))
    rows = []
    for name, order in rankings.items():
        top = list(order)[:k]
        pairs = sum(U.has_edge(a, b) for i, a in enumerate(top) for b in top[i + 1:])
        rows.append({"ranking": name, "leagues": len({league[c] for c in top}),
                     "groups": len({group[c] for c in top}), "connected_pairs": pairs})
    return pd.DataFrame(rows)
