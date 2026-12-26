"""SAHİBİ: Selami — sezon sezon sonuçlar (arayüzdeki sezon seçimi bunları okur).

Çıktı: outputs/season_scores.csv (season, club, bütün ölçüler), outputs/season_stats.csv
Her sezon ayrı bir ağdır: yalnız o sezonun transferleriyle bütün algoritmalar yeniden çalışır.
"""
import networkx as nx
import pandas as pd

from src.community import betweenness, louvain
from src.divrank import divrank, undirected_pagerank
from src.graph import club_graph, undirected
from src.pagerank import pagerank_table


def season_scores(transfers: pd.DataFrame, clubs: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    scores, stats = [], []
    for season, t in transfers.groupby("season"):
        G = club_graph(t, clubs)
        U = undirected(G)
        groups, q = louvain(U)
        size = groups["community"].map(groups["community"].value_counts())
        groups.loc[size == 1, "community"] = -1          # o sezon bağlantısı olmayan kulüp
        df = pagerank_table(G)
        for part in (betweenness(U), divrank(U), undirected_pagerank(U), groups):
            df = df.merge(part, on="club")
        df["transfers_in"] = df["club"].map(dict(G.in_degree(weight="count")))
        df["transfers_out"] = df["club"].map(dict(G.out_degree(weight="count")))
        scores.append(df.assign(season=season))
        giant = U.subgraph(max(nx.connected_components(U), key=len))
        stats.append({"season": season, "transfers": len(t), "edges": G.number_of_edges(),
                      "active_clubs": sum(1 for _, d in U.degree() if d), "density": nx.density(G),
                      "diameter": nx.diameter(giant), "communities": groups.loc[groups["community"] >= 0, "community"].nunique(),
                      "modularity": q, "fee_total": t["fee"].sum(),
                      "top_buyer": df.nlargest(1, "pagerank_count")["club"].iloc[0],
                      "top_buyer_fee": df.nlargest(1, "pagerank_fee")["club"].iloc[0],
                      "top_bridge": df.nlargest(1, "betweenness")["club"].iloc[0]})
    return pd.concat(scores, ignore_index=True), pd.DataFrame(stats)
