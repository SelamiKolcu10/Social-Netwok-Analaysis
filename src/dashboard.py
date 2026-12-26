"""SAHİBİ: Selami — docs/PageRankFC.html içindeki veriyi outputs/ sonuçlarıyla günceller.

Sayfanın tasarımı HTML dosyasında durur; bu modül yalnız <script id="data"> bloğunu değiştirir.
Sayfadaki bütün sayılar bu bloktan okunur, elle sayı yazılmaz.
"""
import json
import re
from pathlib import Path

import pandas as pd

BLOCK = re.compile(r'(<script id="data" type="application/json">)(.*?)(</script>)', re.S)
SHORT = {"pagerank_count": "pc", "pagerank_fee": "pf", "reverse_pagerank": "rp", "betweenness": "b",
         "divrank": "d", "pagerank_u": "u", "community": "g"}


def _metrics(o: Path, name: str) -> dict:
    df = pd.read_csv(o / name)
    return {k: round(float(v), 4) for k, v in zip(df["metric"], df["value"])}


def _rows(df: pd.DataFrame, digits: int = 4) -> list:
    return json.loads(df.round(digits).to_json(orient="values", force_ascii=False))


def build(o: Path, transfers: pd.DataFrame, clubs: pd.DataFrame, values: pd.DataFrame, nationality: dict) -> dict:
    n = clubs.merge(values, on="club")
    for name in ("pagerank", "betweenness", "divrank", "communities", "embeddings_2d", "degrees"):
        n = n.merge(pd.read_csv(o / f"{name}.csv"), on="club")
    nodes = [{"c": r["club"], "l": r["league"], "v": r["squad_value"], "deg": int(r["degree"]),
              "x2": round(r["x"], 4), "y2": round(r["y"], 4),
              **{s: (int(r[k]) if s == "g" else round(r[k], 6)) for k, s in SHORT.items()}}
             for _, r in n.iterrows()]
    order = [x["c"] for x in nodes]

    ss = pd.read_csv(o / "season_scores.csv")
    seasons = {s: {r["club"]: [int(r[k]) if k == "community" else round(r[k], 5) for k in SHORT]
                   for _, r in t.iterrows()} for s, t in ss.groupby("season")}
    matrix = lambda f: _rows(pd.read_csv(o / f, index_col=0).loc[order, order])
    pred = pd.read_csv(o / "predictions.csv").assign(is_new=lambda d: d["is_new"].astype(int))
    views = pd.read_csv(o / "views.csv")
    return {
        "nodes": nodes, "keys": list(SHORT.values()), "seasons": seasons,
        "tr": _rows(transfers[["player", "from_club", "to_club", "season", "fee"]], 3),
        "country": dict(zip(clubs["league"], clubs["country"])),
        "nat": {p: nationality[p] for p in transfers["player"].unique() if p in nationality},
        "pred": _rows(pred[["a", "b", "probability", "is_new", "rank", "n2v_cos", "past", "common"]], 3),
        "sim": matrix("simrank.csv"), "psim": matrix("player_simrank.csv"),
        "simTop": _rows(pd.read_csv(o / "simrank_compare.csv").head(6)),
        "simRho": round(float(pd.read_csv(o / "simrank_compare.csv")[["club_simrank", "player_simrank"]]
                              .corr("spearman").iloc[0, 1]), 3),
        "stats": _metrics(o, "stats.csv"), "comm": _metrics(o, "community_scores.csv"),
        "scores": _metrics(o, "model_scores.csv"), "wide": _metrics(o, "wide_stats.csv"),
        "features": _rows(pd.read_csv(o / "feature_importance.csv")),
        "value": {r.measure: [round(r.spearman, 3), r.p_value] for r in pd.read_csv(o / "pagerank_value.csv").itertuples()},
        "seasonStats": json.loads(pd.read_csv(o / "season_stats.csv").round(3).to_json(orient="records", force_ascii=False)),
        "hetero": _rows(pd.read_csv(o / "hetero_stats.csv")),
        "natTop": _rows(pd.read_csv(o / "nationality.csv").head(10)),
        "views": {v: views.nlargest(10, v)["club"].tolist() for v in views.columns[1:]},
        "viewsCmp": _rows(pd.read_csv(o / "views_compare.csv"), 3),
        "dist": _rows(pd.read_csv(o / "degree_distribution.csv").query("network == 'main'")[["degree", "clubs"]]),
    }


def write(html: Path, payload: dict) -> int:
    text = html.read_text(encoding="utf-8")
    # "</" kaçışı: oyuncu adında ne olursa olsun script bloğu erken kapanmasın
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    new, n = BLOCK.subn(lambda m: m[1] + data + m[3], text)
    if n != 1:
        raise ValueError(f"{html.name}: veri bloğu bulunamadı")
    html.write_text(new, encoding="utf-8", newline="\n")
    return len(data)
