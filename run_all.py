"""Tüm algoritmaları çalıştırıp outputs/ klasörünü doldurur.

Kullanım:  python run_all.py            (hepsi)
           python run_all.py louvain    (sadece belirtilen adımlar)
Her adım bağımsızdır: biri hata verirse diğerleri yine çalışır.
`findings` ve `dashboard` en sonda çalışır; diğer adımların CSV'lerini okurlar.
"""
import sys
import traceback

import pandas as pd

from src.paths import OUTPUTS, data_dir, load_inputs, load_nationality, load_values, load_wide
from src.graph import club_graph, hetero_graph, undirected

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


def step_hetero():
    """Heterojen ağ, geniş ağ ve görünümlerin karşılaştırması."""
    from src import hetero as ht
    from src.pagerank import pagerank_table
    from src.stats import basic_stats
    nat = load_nationality()
    known = {p: nat[p] for p in transfers["player"].unique() if p in nat}
    H = hetero_graph(transfers, clubs, known)
    counts = [ht.type_counts(H, "main")]
    save(ht.nationality_counts(transfers, nat), "nationality.csv")
    wide, wide_pr = load_wide(), None
    if wide is not None:
        wt, wc = wide
        WG = club_graph(wt, wc)
        WU = undirected(WG)
        WH = hetero_graph(wt, wc, {p: nat[p] for p in wt["player"].unique() if p in nat})
        counts.append(ht.type_counts(WH, "wide"))
        scores, q = ht.wide_scores(WG, WU)
        wide_pr = scores.set_index("club")["pagerank_count"]
        save(scores, "wide_scores.csv")
        stats = basic_stats(WG, WU)
        stats.loc[len(stats)] = ["modularity", q]
        stats.loc[len(stats)] = ["communities", scores["community"].nunique()]
        save(stats, "wide_stats.csv")
    else:
        drop("wide_scores.csv"), drop("wide_stats.csv")
    save(pd.concat(counts), "hetero_stats.csv")
    views = ht.views_table(pagerank_table(G), ht.hetero_pagerank(H), wide_pr)
    save(views, "views.csv")
    save(ht.compare_views(views), "views_compare.csv")


# ---- Selami ----
def step_seasons():
    from src.seasons import season_scores
    scores, stats = season_scores(transfers, clubs)
    save(scores, "season_scores.csv")
    save(stats, "season_stats.csv")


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
    from src.stats import basic_stats, degree_distribution, degree_table
    save(basic_stats(G, U), "stats.csv")
    deg = degree_table(G)
    save(deg, "degrees.csv")
    dist = [degree_distribution(deg["degree"], "main")]
    wide = load_wide()
    if wide is not None:
        dist.append(degree_distribution(degree_table(club_graph(*wide))["degree"], "wide"))
    save(pd.concat(dist), "degree_distribution.csv")


def step_gephi():
    """Gephi dosyaları. Diğer adımların CSV'leri varsa ölçüler de düğümlere yazılır."""
    from src.export import club_gexf, hetero_gexf
    out = OUTPUTS / "gephi"
    out.mkdir(exist_ok=True)
    cols = {}
    for name, col in (("divrank.csv", "divrank"), ("betweenness.csv", "betweenness"), ("communities.csv", "community")):
        if (OUTPUTS / name).exists():
            cols[col] = dict(pd.read_csv(OUTPUTS / name)[["club", col]].itertuples(index=False))
    club_gexf(G, out / "kulup_agi.gexf", cols)
    nat = load_nationality()
    hetero_gexf(hetero_graph(transfers, clubs, {p: nat[p] for p in transfers["player"].unique() if p in nat}),
                out / "heterojen_ag.gexf")
    wide = load_wide()
    if wide is not None:
        club_gexf(club_graph(*wide), out / "genis_ag.gexf")
    else:
        (out / "genis_ag.gexf").unlink(missing_ok=True)
    print("  -> outputs/gephi/:", ", ".join(sorted(p.name for p in out.glob("*.gexf"))))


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
    player_sim = player_club_simrank(transfers)
    save(player_sim, "player_simrank.csv", index=True)
    df, rho = compare(sim, player_sim)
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
        save(aa.assign(probability=aa["score"] / top, is_new=True)[["a", "b", "probability", "is_new"]]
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


def step_dashboard():
    """docs/PageRankFC.html içindeki veriyi günceller (yalnız gerçek veride)."""
    from src.dashboard import build, write
    from src.paths import ROOT
    html, values = ROOT / "docs" / "PageRankFC.html", load_values()
    if values is None or not html.exists():
        print("  atlandı (gerçek veri veya HTML dosyası yok)")
        return
    size = write(html, build(OUTPUTS, transfers, clubs, values, load_nationality()))
    print(f"  -> docs/{html.name} ({size // 1024} KB veri)")


STEPS = {"pagerank": step_pagerank, "hetero": step_hetero, "louvain": step_louvain, "seasons": step_seasons,
         "divrank": step_divrank, "stats": step_stats, "node2vec": step_node2vec, "gephi": step_gephi,
         "simrank": step_simrank, "predict": step_predict, "findings": step_findings,
         "dashboard": step_dashboard}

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
