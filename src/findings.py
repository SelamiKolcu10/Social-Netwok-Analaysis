"""SAHİBİ: Selami — sayfa sonuç cümleleri. Çıktı: outputs/findings.csv (page, text)

Arayüz hesap yapmaz: cümleler burada, diğer adımların CSV'lerinden kurulur.
Bir CSV eksikse o sayfanın cümlesi atlanır (sayfa "henüz yazılmadı" gösterir).
"""
from pathlib import Path

import pandas as pd


def num(x: float, d: int = 2) -> str:
    """Türkçe ondalık: 0.23 -> 0,23 ; negatif işaret tipografik."""
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def _read(folder: Path, name: str, **kw):
    p = folder / name
    return pd.read_csv(p, **kw) if p.exists() else None


def _metrics(df: pd.DataFrame) -> dict:
    return dict(zip(df["metric"], df["value"]))


def home(o: Path, transfers, clubs) -> str | None:
    stats, pr, bt = _read(o, "stats.csv"), _read(o, "pagerank.csv"), _read(o, "betweenness.csv")
    if stats is None or pr is None or bt is None:
        return None
    s = _metrics(stats)
    seasons = sorted(transfers["season"].unique())
    span = seasons[0] if len(seasons) == 1 else f"{seasons[0]}–{seasons[-1]}"
    parts = "tek parça" if int(s["components"]) == 1 else f"{int(s['components'])} parça (çap en büyük parçada)"
    return (f"{clubs['league'].nunique()} ligin {int(s['nodes'])} kulübü arasında {span} döneminde "
            f"{int(s['transfers'])} transfer. Ağ {parts}, çapı {int(s['diameter'])}: "
            f"en güçlü alıcı {pr.iloc[0]['club']}, en büyük köprü {bt.iloc[0]['club']}.")


def power(o: Path, transfers, clubs) -> str | None:
    pr = _read(o, "pagerank.csv")
    if pr is None:
        return None
    league = dict(zip(clubs["club"], clubs["league"]))
    top10 = pr.nlargest(10, "pagerank_count")["club"]
    lead_league = top10.map(league).value_counts()
    fee_top = pr.nlargest(1, "pagerank_fee")["club"].iloc[0]
    seller = pr.nlargest(1, "reverse_pagerank")["club"].iloc[0]
    text = (f"Transfer sayısına göre en güçlü alıcı {pr.iloc[0]['club']} "
            f"(ilk 10'da {lead_league.iloc[0]} {lead_league.index[0]} kulübü); bonservise göre {fee_top}, "
            f"en etkili satıcı {seller}.")
    val = _read(o, "pagerank_value.csv")
    if val is not None:
        rho = dict(zip(val["measure"], val["spearman"]))
        text += (f" Kadro değeriyle uyum: bonservis PageRank'i ρ={num(rho['pagerank_fee'])}, "
                 f"sayı PageRank'i ρ={num(rho['pagerank_count'])} — sayı ve para farklı kulüpleri öne çıkarıyor.")
    return text


def network(o: Path, transfers, clubs) -> str | None:
    ht, nat, vc = _read(o, "hetero_stats.csv"), _read(o, "nationality.csv"), _read(o, "views_compare.csv")
    if ht is None or vc is None:
        return None
    total = ht.groupby(["network", "kind"])["count"].sum()
    dot = lambda x: f"{int(x):,}".replace(",", ".")
    text = (f"Ana heterojen ağda oyuncu, kulüp, lig ve ülke birlikte {dot(total['main', 'node'])} düğüm ve "
            f"{dot(total['main', 'edge'])} kenar ediyor")
    if ("wide", "node") in total.index:
        text += f"; geniş ağda {dot(total['wide', 'node'])} düğüm ve {dot(total['wide', 'edge'])} kenar var"
    text += "."
    if nat is not None and len(nat):
        text += f" Ağa en çok oyuncu veren ülke {nat.iloc[0]['country']} ({nat.iloc[0]['players']} oyuncu)."
    r = vc[(vc["a"] == "club_count") & (vc["b"] == "hetero")]
    if len(r):
        text += (f" Kulüp ağı ile heterojen ağın PageRank sıraları kısmen uyuşuyor (ρ={num(r.iloc[0]['spearman'])}, "
                 f"ilk 10'da {r.iloc[0]['top10']} ortak kulüp).")
    return text


def groups(o: Path, transfers, clubs) -> str | None:
    sc, seeds, bt = _read(o, "community_scores.csv"), _read(o, "community_seeds.csv"), _read(o, "betweenness.csv")
    com = _read(o, "communities.csv")
    if sc is None or bt is None or com is None:
        return None
    s = _metrics(sc)
    m = com.merge(clubs, on="club")
    spread = m.groupby("league")["community"].nunique().sort_values(ascending=False)
    text = f"Louvain {com['community'].nunique()} grup buldu (Q={num(s['modularity'])}"
    if seeds is not None:
        text += f"; 20 seed'de {num(seeds['modularity'].min())}–{num(seeds['modularity'].max())}"
    text += (f"). Gruplar liglere kısmen denk geliyor (NMI={num(s['nmi'])}); {spread.index[0]} kulüpleri "
             f"{spread.iloc[0]} gruba dağılıyor, yani ligi aşan transfer koridorları var. "
             f"En büyük köprü {bt.iloc[0]['club']}.")
    return text


def diversity(o: Path, transfers, clubs) -> str | None:
    dv = _read(o, "diversity.csv")
    if dv is None:
        return None
    d = dv.set_index("ranking")
    base = "PageRank (yönsüz)" if "PageRank (yönsüz)" in d.index else d.index[0]
    a, b = d.loc[base], d.loc["DivRank"]
    verdict = ("daha çeşitli" if b["connected_pairs"] < a["connected_pairs"] else "çeşitlilikte fark yaratmıyor")
    return (f"İlk 10'da DivRank {b['leagues']} lig, {b['groups']} Louvain grubu ve {b['connected_pairs']} bağlı çift içeriyor; "
            f"yönsüz PageRank'te {a['leagues']} lig, {a['groups']} grup, {a['connected_pairs']} bağlı çift. "
            f"DivRank listesi {verdict}: birbirine transfer yapan kulüplerden yalnız biri öne çıkıyor.")


def similarity(o: Path, transfers, clubs) -> str | None:
    sc, sim = _read(o, "model_scores.csv"), _read(o, "simrank_compare.csv")
    parts = []
    if sim is not None and len(sim):
        r = sim.iloc[0]
        parts.append(f"En benzer çift (SimRank) {r['a']}–{r['b']} ({num(r['club_simrank'])}).")
    if sc is not None:
        s = _metrics(sc)
        if "rf_auc" in s:
            rf, ba = float(s["rf_auc"]), float(s["baseline_auc"])
            verb = "geçiyor" if rf > ba else "geçemiyor"
            parts.append(f"Random Forest test sezonunda ROC-AUC {num(rf)} / AP {num(float(s['rf_ap']))} ile "
                         f"yalnız Adamic-Adar'ı ({num(ba)} / {num(float(s['baseline_ap']))}) {verb}; "
                         f"transfer yapan çift oranı %{num(100 * float(s['positive_rate_test']), 0)}.")
            if "rf_auc_new" in s:
                rn, bn = float(s["rf_auc_new"]), float(s["baseline_auc_new"])
                parts.append(f"Daha önce hiç transfer yapmamış çiftlerde iş daha zor: Random Forest {num(rn)}, "
                             f"Adamic-Adar {num(bn)}.")
    return " ".join(parts) or None


PAGES = {"home": home, "network": network, "power": power, "groups": groups, "diversity": diversity, "similarity": similarity}


def build(outputs: Path, transfers: pd.DataFrame, clubs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for page, fn in PAGES.items():
        text = fn(outputs, transfers, clubs)
        if text:
            rows.append({"page": page, "text": text})
    return pd.DataFrame(rows, columns=["page", "text"])
