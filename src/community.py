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


def seed_range(U: nx.Graph, seeds=range(20)) -> pd.DataFrame:
    """Louvain rastgele: farklı seed'lerde grup sayısı ve modülerlik (rapor için aralık)."""
    rows = []
    for s in seeds:
        groups = nx.community.louvain_communities(U, weight="count", seed=s)
        rows.append({"seed": s, "groups": len(groups),
                     "modularity": nx.community.modularity(U, groups, weight="count")})
    return pd.DataFrame(rows)


def league_overlap(communities: pd.DataFrame, clubs: pd.DataFrame):
    """Gruplar liglerle aynı mı? Grup×lig tablosu ve NMI (1 = birebir aynı, 0 = ilgisiz)."""
    from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score
    m = communities.merge(clubs, on="club")
    table = pd.crosstab(m["community"], m["league"])
    scores = {"nmi": normalized_mutual_info_score(m["league"], m["community"]),
              "ari": adjusted_rand_score(m["league"], m["community"]),
              # en kalabalık ligi grubun %50'sinden azsa "lig ötesi grup"
              "cross_league_groups": int((table.max(axis=1) / table.sum(axis=1) < 0.5).sum())}
    return table, scores
