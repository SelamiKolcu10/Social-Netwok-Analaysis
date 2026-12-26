"""SAHİBİ: Batuhan — Random Forest transfer tahmini. Çıktı: outputs/predictions.csv, outputs/model_scores.csv

"Yeni bağ": tahmin edilen sezondan önce hiç transfer yapmamış çift. Hem bütün çiftler hem
yalnız yeni bağlar için skor verilir, çünkü tekrar eden bir ortaklığı bilmek daha kolaydır.
"""
from itertools import combinations
import networkx as nx
import numpy as np
import pandas as pd

def pair_features(U: nx.Graph, pr: dict, sim: pd.DataFrame, emb=None, extra: dict | None = None) -> pd.DataFrame:
    """extra: {"btw": {...}, "div": {...}, "group": {...}} — bölüm 6 ölçüleri (betweenness, DivRank, Louvain)."""
    pairs = list(combinations(sorted(U), 2))
    aa = {(a, b): s for a, b, s in nx.adamic_adar_index(U, pairs)}
    rows = []
    for a, b in pairs:
        cos = 0.0
        if emb is not None:
            x, y = emb.loc[a].to_numpy(float), emb.loc[b].to_numpy(float)
            cos = float(x @ y / (np.linalg.norm(x) * np.linalg.norm(y)))
        rows.append({
            "a": a, "b": b,
            "common": len(set(U[a]) & set(U[b])),
            "adamic_adar": aa[(a, b)],
            "past": U.get_edge_data(a, b, {}).get("count", 0),
            "same_league": int(U.nodes[a]["league"] == U.nodes[b]["league"]),
            "pr_sum": pr[a] + pr[b],
            "simrank": sim.loc[a, b],
            "n2v_cos": cos,
        })
        if extra:
            rows[-1].update({
                "degree_sum": U.degree(a) + U.degree(b),
                "btw_sum": extra["btw"][a] + extra["btw"][b],
                "div_sum": extra["div"][a] + extra["div"][b],
                "same_group": int(extra["group"][a] == extra["group"][b]),
            })
    return pd.DataFrame(rows)

def train_and_test(X_train, y_train, X_test, y_test, seed=42):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import average_precision_score, roc_auc_score
    cols = [c for c in X_train if c not in ("a", "b")]
    model = RandomForestClassifier(n_estimators=300, min_samples_leaf=3,
                                   class_weight="balanced", random_state=seed)
    model.fit(X_train[cols], y_train)
    p = model.predict_proba(X_test[cols])[:, 1]
    scores = {
        "rf_auc": roc_auc_score(y_test, p),
        "rf_ap": average_precision_score(y_test, p),
        "baseline_auc": roc_auc_score(y_test, X_test["adamic_adar"]),
    }
    return model, X_test[["a", "b"]].assign(probability=p), scores


# ---- sezon ayrımlı kurulum (bölüm 5.4) -------------------------------------
def season_split(seasons: list[str]) -> dict:
    """5 sezon -> eğitim / test / gelecek. Her biri (özellik sezonları, cevap sezonu)."""
    s = sorted(seasons)
    return {"train": (s[0:3], s[3]), "test": (s[1:4], s[4]), "future": (s[2:5], None)}


def pair_table(transfers: pd.DataFrame, clubs: pd.DataFrame, feat_seasons, label_season=None,
               use_n2v: bool = True, seed: int = 42) -> pd.DataFrame:
    """Sızıntısız çift tablosu: bütün ağ ölçüleri ve Node2Vec SADECE feat_seasons ile hesaplanır.
    label = cevap sezonunda iki kulüp arasında (herhangi yönde) transfer var mı."""
    from src.community import louvain
    from src.divrank import divrank
    from src.graph import club_graph, undirected
    from src.simrank import simrank_table
    past = transfers[transfers["season"].isin(feat_seasons)]
    G = club_graph(past, clubs)
    U = undirected(G)
    pr = nx.pagerank(G, alpha=0.85, weight="count")
    sim = simrank_table(G)
    emb = None
    if use_n2v:
        from src.embedding import node2vec_vectors
        emb = node2vec_vectors(U, seed=seed)
    extra = {"btw": nx.betweenness_centrality(U),
             "div": dict(divrank(U).itertuples(index=False)),
             "group": dict(louvain(U)[0].itertuples(index=False))}
    X = pair_features(U, pr, sim, emb, extra)
    if label_season is not None:
        fut = transfers[transfers["season"] == label_season]
        moved = {frozenset(p) for p in zip(fut["from_club"], fut["to_club"])}
        X["label"] = [int(frozenset((a, b)) in moved) for a, b in zip(X["a"], X["b"])]
    return X


def new_pairs(X: pd.DataFrame, transfers: pd.DataFrame, before: str | None = None) -> pd.Series:
    """Çift, `before` sezonundan önce hiç transfer yapmamış mı? (before=None: bütün sezonlar)"""
    t = transfers if before is None else transfers[transfers["season"] < before]
    seen = {frozenset(p) for p in zip(t["from_club"], t["to_club"])}
    return pd.Series([frozenset(p) not in seen for p in zip(X["a"], X["b"])], index=X.index)


def run(transfers: pd.DataFrame, clubs: pd.DataFrame, use_n2v: bool = True, seed: int = 42):
    """Eğit (21–24 → 24/25), test et (22–25 → 25/26), sonra gelecek sezonu (26/27) tahmin et.
    Döner: scores (metric, value), future predictions (a, b, probability, rank, is_new, özellikler), importances."""
    from sklearn.metrics import average_precision_score, roc_auc_score
    split = season_split(transfers["season"].unique().tolist())
    tr = pair_table(transfers, clubs, *split["train"], use_n2v=use_n2v, seed=seed)
    te = pair_table(transfers, clubs, *split["test"], use_n2v=use_n2v, seed=seed)
    fu = pair_table(transfers, clubs, *split["future"], use_n2v=use_n2v, seed=seed)
    feats = [c for c in tr if c not in ("a", "b", "label")]

    model, pred, scores = train_and_test(tr[feats + ["a", "b"]], tr["label"],
                                      te[feats + ["a", "b"]], te["label"], seed=seed)
    scores["baseline_ap"] = average_precision_score(te["label"], te["adamic_adar"])
    scores["positive_rate_test"] = te["label"].mean()
    scores["train_pairs"], scores["test_pairs"] = len(tr), len(te)
    # yalnız yeni bağlar: test sezonundan önce hiç transfer yapmamış çiftler
    new = new_pairs(te, transfers, split["test"][1])
    y, p, aa = te.loc[new, "label"], pred.loc[new, "probability"], te.loc[new, "adamic_adar"]
    scores["new_pairs"], scores["new_positive_rate"] = int(new.sum()), y.mean()
    if y.nunique() == 2:
        scores["rf_auc_new"], scores["rf_ap_new"] = roc_auc_score(y, p), average_precision_score(y, p)
        scores["baseline_auc_new"], scores["baseline_ap_new"] = roc_auc_score(y, aa), average_precision_score(y, aa)
    importances = (pd.Series(model.feature_importances_, index=feats, name="importance")
                   .sort_values(ascending=False).rename_axis("feature").reset_index())

    # Gelecek sezon: eğitim + test çiftleriyle yeniden eğit, son 3 sezonun özellikleriyle tahmin et
    both = pd.concat([tr, te], ignore_index=True)
    final, _, _ = train_and_test(both[feats + ["a", "b"]], both["label"],
                                 te[feats + ["a", "b"]], te["label"], seed=seed)
    # Özellikler de yazılır: arayüz "bu iki kulüp transfer yapar mı, neden?" sorusunu hesap yapmadan cevaplar
    future = fu[["a", "b"]].assign(probability=final.predict_proba(fu[feats])[:, 1],
                                    is_new=new_pairs(fu, transfers), **{c: fu[c] for c in feats})
    future = future.sort_values("probability", ascending=False, ignore_index=True)
    future.insert(3, "rank", range(1, len(future) + 1))
    meta = {"train": split["train"], "test": split["test"], "future": split["future"][0]}
    return pd.DataFrame(scores.items(), columns=["metric", "value"]), future, importances, meta
