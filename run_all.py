"""Tüm algoritmaları çalıştırıp outputs/ klasörünü doldurur.

Kullanım:  python run_all.py            (hepsi)
           python run_all.py louvain    (sadece belirtilen adımlar)
Her adım bağımsızdır: biri hata verirse diğerleri yine çalışır.
`findings` en sonda çalışır; diğer adımların CSV'lerinden sayfa sonuç cümlelerini yazar.
"""
import sys
import traceback

import pandas as pd

from src.paths import OUTPUTS, data_dir, load_inputs, load_values
from src.graph import club_graph, undirected

transfers, clubs = load_inputs()
G = club_graph(transfers, clubs)
U = undirected(G)
OUTPUTS.mkdir(exist_ok=True)
REAL = transfers["season"].nunique() >= 5     # örnek veri tek sezonluk


def save(df: pd.DataFrame, name: str, index: bool = False) -> None:
    df.to_csv(OUTPUTS / name, index=index)
    print(f"  -> outputs/{name} ({len(df)} satır)")


def drop(name: str) -> None:
    """Bu veride üretilmeyen çıktıyı siler (örnek↔gerçek geçişinde eski dosya kalmasın)."""
    (OUTPUTS / name).unlink(missing_ok=True)


# ---- Muhammet ----
def step_pagerank():
    from src.pagerank import pagerank_table, value_correlation
    pr = pagerank_table(G)
    save(pr, "pagerank.csv")
    values = load_values()
    if values is not None:
        save(value_correlation(pr, values), "pagerank_value.csv")
    else:
        drop("pagerank_value.csv")


# ---- Selami ----
def step_louvain():
    from src.community import betweenness, league_overlap, louvain, seed_range
    groups, q = louvain(U)
    save(groups, "communities.csv")
    save(betweenness(U), "betweenness.csv")
    seeds = seed_range(U)
    save(seeds, "community_seeds.csv")
    table, scores = league_overlap(groups, clubs)
    save(table, "community_league.csv", index=True)
    save(pd.DataFrame([{"metric": "modularity", "value": q}]
                      + [{"metric": k, "value": v} for k, v in scores.items()]), "community_scores.csv")
    print(f"  modülerlik = {q:.3f} (20 seed: {seeds['modularity'].min():.3f}–{seeds['modularity'].max():.3f})")


# ---- Yunus ----
def step_divrank():
    from src.community import louvain
    from src.divrank import divrank, diversity, undirected_pagerank
    from src.pagerank import pagerank_table
    dr = divrank(U)
    pru = undirected_pagerank(U)
    save(dr.merge(pru, on="club"), "divrank.csv")
    groups, _ = louvain(U)
    rankings = {"PageRank (yönlü)": pagerank_table(G)["club"],
                "PageRank (yönsüz)": pru["club"], "DivRank": dr["club"]}
    save(diversity(rankings, U, clubs, groups), "diversity.csv")


def step_stats():
    from src.stats import basic_stats, degree_table
    save(basic_stats(G, U), "stats.csv")
    save(degree_table(G), "degrees.csv")


def step_node2vec():
    from src.embedding import node2vec_vectors, project_2d
    emb = node2vec_vectors(U)
    save(emb, "embeddings.csv", index=True)
    save(project_2d(emb), "embeddings_2d.csv")


# ---- Batuhan ----
def step_simrank():
    from src.simrank import compare, player_club_simrank, simrank_table
    sim = simrank_table(G)
    save(sim, "simrank.csv", index=True)
    df, rho = compare(sim, player_club_simrank(transfers))
    save(df, "simrank_compare.csv")
    print(f"  kulüp ağı ↔ oyuncu–kulüp ağı Spearman = {rho:.3f}")


def step_predict():
    """Gerçek veride sezon ayrımlı eğitim/test (bölüm 5.4).
    Örnek veri tek sezonluk: arayüz dolsun diye sadece Adamic-Adar skoru yazılır."""
    if not REAL:
        import networkx as nx
        pairs = [(a, b) for a in U for b in U if a < b and not U.has_edge(a, b)]
        aa = pd.DataFrame(nx.adamic_adar_index(U, pairs), columns=["a", "b", "score"])
        top = aa["score"].max() or 1
        save(aa.assign(probability=aa["score"] / top)[["a", "b", "probability"]]
               .sort_values("probability", ascending=False), "predictions.csv")
        save(pd.DataFrame([{"metric": "note", "value": "örnek veri: sadece Adamic-Adar"}]),
             "model_scores.csv")
        drop("feature_importance.csv")
        return
    from src.predict import run
    scores, future, importances, meta = run(transfers, clubs)
    save(future, "predictions.csv")
    save(scores, "model_scores.csv")
    save(importances, "feature_importance.csv")
    print(f"  eğitim {meta['train']} · test {meta['test']} · gelecek özellikleri {meta['future']}")


def step_findings():
    from src.findings import build
    save(build(OUTPUTS, transfers, clubs), "findings.csv")


STEPS = {"pagerank": step_pagerank, "louvain": step_louvain, "divrank": step_divrank,
         "stats": step_stats, "node2vec": step_node2vec, "simrank": step_simrank,
         "predict": step_predict, "findings": step_findings}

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
