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
