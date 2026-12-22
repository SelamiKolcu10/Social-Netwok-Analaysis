"""Tüm algoritmaları çalıştırıp outputs/ klasörünü doldurur.

Kullanım:  python run_all.py            (hepsi)
           python run_all.py louvain    (sadece belirtilen adımlar)
Her adım bağımsızdır: biri hata verirse diğerleri yine çalışır.
"""
import sys
import traceback

import pandas as pd

from src.paths import OUTPUTS, data_dir, load_inputs
from src.graph import club_graph, undirected

transfers, clubs = load_inputs()
G = club_graph(transfers, clubs)
U = undirected(G)
OUTPUTS.mkdir(exist_ok=True)


def save(df: pd.DataFrame, name: str, index: bool = False) -> None:
    df.to_csv(OUTPUTS / name, index=index)
    print(f"  -> outputs/{name} ({len(df)} satır)")


# ---- Muhammet ----
def step_pagerank():
    from src.pagerank import pagerank_table
    save(pagerank_table(G), "pagerank.csv")


# ---- Selami ----
def step_louvain():
    from src.community import louvain, betweenness
    groups, q = louvain(U)
    save(groups, "communities.csv")
    save(betweenness(U), "betweenness.csv")
    print(f"  modülerlik = {q:.3f}")


# ---- Yunus ----
def step_divrank():
    from src.divrank import divrank
    save(divrank(U), "divrank.csv")


def step_stats():
    from src.stats import basic_stats, degree_table
    save(basic_stats(G, U), "stats.csv")
    save(degree_table(G), "degrees.csv")


def step_node2vec():
    from src.embedding import node2vec_vectors
    save(node2vec_vectors(U), "embeddings.csv", index=True)


# ---- Batuhan ----
def step_simrank():
    from src.simrank import simrank_table
    save(simrank_table(G), "simrank.csv", index=True)


def step_predict():
    """Gerçek veride sezon ayrımlı eğitim/test yapılır (bölüm 5.4).
    Örnek veri tek sezonluk olduğu için burada sadece Adamic-Adar ile
    arayüzün dolması için geçici bir 'olasılık' üretilir."""
    import networkx as nx
    if transfers["season"].nunique() < 5:
        pairs = [(a, b) for a in U for b in U if a < b and not U.has_edge(a, b)]
        aa = pd.DataFrame(nx.adamic_adar_index(U, pairs), columns=["a", "b", "score"])
        top = aa["score"].max() or 1
        save(aa.assign(probability=aa["score"] / top)[["a", "b", "probability"]]
               .sort_values("probability", ascending=False), "predictions.csv")
        save(pd.DataFrame([{"metric": "note", "value": "örnek veri: sadece Adamic-Adar"}]),
             "model_scores.csv")
        return
    raise NotImplementedError("TODO(Batuhan): sezon ayrımlı pair_features + train_and_test")


STEPS = {"pagerank": step_pagerank, "louvain": step_louvain, "divrank": step_divrank,
         "stats": step_stats, "node2vec": step_node2vec, "simrank": step_simrank,
         "predict": step_predict}

if __name__ == "__main__":
    print(f"Veri: {data_dir()}  |  {G.number_of_nodes()} kulüp, {G.number_of_edges()} kenar")
    failed = []
    for name in sys.argv[1:] or STEPS:
        print(f"[{name}]")
        try:
            STEPS[name]()
        except Exception:
            failed.append(name)
            traceback.print_exc(limit=2)
    print("Hatalı adımlar:", failed or "yok")
    sys.exit(1 if failed else 0)
