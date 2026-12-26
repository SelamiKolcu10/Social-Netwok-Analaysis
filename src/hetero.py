"""SAHİBİ: Muhammet — heterojen ağ (Oyuncu, Kulüp, Lig, Ülke) ve ağın farklı görünümleri.

Çıktı: outputs/hetero_stats.csv (network, kind, type, count), outputs/nationality.csv (country, players),
       outputs/views.csv (kulüp × görünüm PageRank), outputs/views_compare.csv, outputs/wide_stats.csv,
       outputs/wide_scores.csv
"""
import networkx as nx
import pandas as pd

VIEWS = {"club_count": "Kulüp ağı (transfer sayısı)", "club_fee": "Kulüp ağı (bonservis)",
         "hetero": "Heterojen ağ", "wide": "Geniş kulüp ağı"}


def type_counts(H: nx.MultiDiGraph, network: str) -> pd.DataFrame:
    """Her düğüm ve kenar türünden kaç tane var?"""
    nodes = pd.Series([n[0] for n in H]).value_counts()
    edges = pd.Series([d["type"] for *_, d in H.edges(data=True)]).value_counts()
    rows = [(network, "node", t, int(c)) for t, c in nodes.items()]
    rows += [(network, "edge", t, int(c)) for t, c in edges.items()]
    return pd.DataFrame(rows, columns=["network", "kind", "type", "count"])


def nationality_counts(transfers: pd.DataFrame, nationality: dict) -> pd.DataFrame:
    """Hangi ülkeden kaç farklı oyuncu ağda? (Ülke düğümünün oyuncu derecesi)"""
    s = pd.Series(transfers["player"].unique()).map(nationality).dropna().value_counts()
    return s.rename_axis("country").rename("players").reset_index()


def hetero_pagerank(H: nx.MultiDiGraph, alpha: float = 0.85) -> pd.Series:
    """Dört düğüm türü birlikteyken kulüplerin PageRank'i. Türler arası yön bir akış anlatmadığı
    için (oyuncu hem satana hem alana ok verir) ağ yönsüz okunur; puan kulüpler arasında yeniden 1'e tamamlanır."""
    pr = nx.pagerank(nx.Graph(H), alpha=alpha)
    s = pd.Series({n[1]: p for n, p in pr.items() if n[0] == "club"})
    return s / s.sum()


def views_table(pr: pd.DataFrame, hetero: pd.Series, wide: pd.Series | None) -> pd.DataFrame:
    """Aynı kulüplerin dört görünümdeki PageRank'i yan yana."""
    df = pr[["club"]].assign(club_count=pr["pagerank_count"], club_fee=pr["pagerank_fee"],
                             hetero=pr["club"].map(hetero))
    if wide is not None:
        df["wide"] = pr["club"].map(wide)
    return df


def compare_views(views: pd.DataFrame, k: int = 10) -> pd.DataFrame:
    """Görünüm çiftleri: sıralama uyumu (Spearman) ve ilk k'daki ortak kulüp sayısı."""
    from scipy.stats import spearmanr
    cols = [c for c in VIEWS if c in views]
    rows = []
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            common = set(views.nlargest(k, a)["club"]) & set(views.nlargest(k, b)["club"])
            rows.append({"a": a, "b": b, "spearman": float(spearmanr(views[a], views[b])[0]), "top10": len(common)})
    return pd.DataFrame(rows)


def wide_scores(G: nx.DiGraph, U: nx.Graph) -> tuple[pd.DataFrame, float]:
    """Geniş ağda ana ölçüler: PageRank, Ters PageRank, Betweenness, DivRank, Louvain."""
    from src.community import betweenness, louvain
    from src.divrank import divrank
    from src.pagerank import pagerank_table
    groups, q = louvain(U)
    df = pagerank_table(G)
    for part in (betweenness(U), divrank(U), groups):
        df = df.merge(part, on="club")
    df["league"] = df["club"].map(dict(G.nodes(data="league")))
    return df, q
