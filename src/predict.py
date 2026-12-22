"""SAHİBİ: Batuhan — Random Forest transfer tahmini. Çıktı: outputs/predictions.csv, outputs/model_scores.csv"""
from itertools import combinations
import networkx as nx
import numpy as np
import pandas as pd

def pair_features(U: nx.Graph, pr: dict, sim: pd.DataFrame, emb=None) -> pd.DataFrame:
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
