"""Benzerlik ve Tahmin. SAHİBİ: Batuhan. Bu dosyayı sadece Batuhan düzenler."""
import boot  # noqa: F401
import streamlit as st

from app.core import ui

ui.page_header("Benzerlik ve Tahmin", "Batuhan", ui.finding("similarity"))
season, leagues, weak = ui.filters(min_edge=3)
_, _, G = ui.inputs(season)
pred, scores = ui.need("predictions.csv"), ui.read_output("model_scores.csv")
SCORE_LABELS = {"rf_auc": "Random Forest ROC-AUC", "rf_ap": "Random Forest AP",
                "baseline_auc": "Adamic-Adar ROC-AUC", "baseline_ap": "Adamic-Adar AP",
                "positive_rate_test": "Transfer yapan çift oranı (test)",
                "train_pairs": "Eğitim çifti", "test_pairs": "Test çifti",
                "new_pairs": "Yeni çift (test)", "new_positive_rate": "Transfer yapan yeni çift oranı",
                "rf_auc_new": "Random Forest ROC-AUC (yeni bağlar)", "rf_ap_new": "Random Forest AP (yeni bağlar)",
                "baseline_auc_new": "Adamic-Adar ROC-AUC (yeni bağlar)",
                "baseline_ap_new": "Adamic-Adar AP (yeni bağlar)"}
FEATURES = {"adamic_adar": "Adamic-Adar", "n2v_cos": "Node2Vec benzerliği", "simrank": "SimRank",
            "btw_sum": "Betweenness toplamı", "div_sum": "DivRank toplamı", "pr_sum": "PageRank toplamı",
            "degree_sum": "Derece toplamı", "past": "Geçmiş transfer", "common": "Ortak komşu",
            "same_league": "Aynı lig", "same_group": "Aynı Louvain grubu"}
s = {}
if scores is not None and "rf_auc" in set(scores["metric"]):
    s = dict(zip(scores["metric"], scores["value"].astype(float)))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("RF ROC-AUC", f"{s['rf_auc']:.3f}", f"{s['rf_auc'] - s['baseline_auc']:+.3f} vs Adamic-Adar")
    c2.metric("RF AP", f"{s['rf_ap']:.3f}", f"{s['rf_ap'] - s['baseline_ap']:+.3f} vs Adamic-Adar")
    if "rf_auc_new" in s:
        c3.metric("RF ROC-AUC, yeni bağlar", f"{s['rf_auc_new']:.3f}",
                  f"{s['rf_auc_new'] - s['baseline_auc_new']:+.3f} vs Adamic-Adar")
    c4.metric("Pozitif oranı", f"{s['positive_rate_test']:.0%}")

names = sorted(G)
all_pred = pred
if all_pred is not None and "n2v_cos" in all_pred:
    st.subheader("Bu iki kulüp gelecek sezon transfer yapar mı?")
    a, b = st.columns(2)
    one = a.selectbox("Birinci kulüp", names, index=names.index("Juventus") if "Juventus" in names else 0)
    others = [n for n in names if n != one]
    two = b.selectbox("İkinci kulüp", others, index=others.index("Man City") if "Man City" in others else 0)
    hit = all_pred[((all_pred["a"] == one) & (all_pred["b"] == two)) | ((all_pred["a"] == two) & (all_pred["b"] == one))]
    if len(hit):
        r = hit.iloc[0]
        cells = [("Model puanı", f"{r['probability']:.2f}"), ("Sırası", f"{r['rank']} / {len(all_pred)}"),
                 ("Node2Vec benzerliği", f"{r['n2v_cos']:.2f}"), ("Transfer (son 3 sezon)", f"{r['past']}"),
                 ("Ortak komşu", f"{r['common']}"), ("SimRank", f"{r['simrank']:.3f}")]
        for c, (k, v) in zip(st.columns(len(cells)), cells):
            c.metric(k, v)
        st.caption(("Yeni bağ: beş sezonda aralarında hiç transfer yok. " if r["is_new"] else "Eski ortaklar: beş sezonda transfer yapmışlar. ")
                   + "Puan kesin olasılık değildir, sıraya bakın (1 = en olası çift). Yön ve oyuncu tahmin edilmez. "
                     "İpuçları 23/24–25/26 sezonlarından.")

a, b = st.columns([1, 2])
club = a.selectbox("Kulüp", names, index=names.index("Galatasaray") if "Galatasaray" in names else 0)
which = b.radio("Tahminler", ["Yeni bağlar", "Bütün çiftler"], horizontal=True,
                help="Yeni bağ: beş sezonda aralarında hiç transfer olmamış iki kulüp.")
if pred is not None:
    if which == "Yeni bağlar":
        pred = pred[pred["is_new"]]
    mine = pred[(pred["a"] == club) | (pred["b"] == club)].nlargest(3, "probability")
    show = ui.keep_leagues(G, leagues)
    links = [(x, y) for x, y in zip(mine["a"], mine["b"]) if x in show and y in show]
    ui.network(show, selected=club, predicted=links, min_edge=weak)
    st.caption("Kesikli turuncu çizgi = gelecek sezon için tahmin edilen transfer. "
               "Tahminler beş sezonun tamamından gelir, sezon seçimi yalnız haritadaki bağları değiştirir.")
a, b = st.columns(2)
a.subheader("En benzer kulüpler")
NETS = {"SimRank, kulüp ağı": "simrank.csv", "SimRank, oyuncu–kulüp ağı": "player_simrank.csv"}
has_n2v = all_pred is not None and "n2v_cos" in all_pred
net = a.radio("Neye göre?", list(NETS) + (["Node2Vec"] if has_n2v else []), horizontal=True)
sim = ui.need(NETS[net]) if net in NETS else None
if net == "Node2Vec":
    near = all_pred[(all_pred["a"] == club) | (all_pred["b"] == club)].nlargest(5, "n2v_cos")
    near = near.assign(club=near["a"].where(near["a"] != club, near["b"]))
    ui.table(near[["club", "n2v_cos"]].rename(columns={"n2v_cos": "Node2Vec benzerliği"}), host=a)
    a.caption("Vektörlerin kosinüsü; 1'e yakın = yürüyüşlerde hep birlikte geçiyorlar. 23/24–25/26 ağı.")
if sim is not None and club in sim.index:
    ui.table(sim.loc[club].drop(club).nlargest(5).rename("simrank").rename_axis("club").reset_index(), host=a)
if pred is not None:
    b.subheader("En olası 10 yeni bağ" if which == "Yeni bağlar" else "En olası 10 transfer")
    ui.table(pred.head(10), ["a", "b", "probability"] + ([] if which == "Yeni bağlar" else ["is_new"]), host=b)

imp = ui.read_output("feature_importance.csv")
if imp is not None:
    st.subheader("Model hangi özelliğe bakıyor?")
    ui.bars(imp.assign(feature=imp["feature"].map(lambda f: FEATURES.get(f, f))), "feature", "importance", "Önem")

cmp_ = ui.read_output("simrank_compare.csv")
if cmp_ is not None:
    with st.expander("SimRank: kulüp ağı ve oyuncu–kulüp ağı karşılaştırması"):
        ui.table(cmp_.head(20))
        st.caption("Oyuncu–kulüp ağında bir oyuncu az kulübe bağlı olduğu için skorlar küçük kalır. "
                   "Kulüp ağı 'aynı yerden alanları', oyuncu–kulüp ağı 'aynı oyuncuları paylaşanları' benzer bulur.")
if scores is not None:
    with st.expander("Tüm model skorları"):
        st.dataframe(scores.assign(metric=scores["metric"].map(lambda m: SCORE_LABELS.get(m, m))).rename(
            columns={"metric": "Ölçü", "value": "Değer"}), hide_index=True, width="stretch")

pairs = f"{int(s['train_pairs']):,}".replace(",", ".") if s else "bütün"
ui.explain(
    "Hangi kulüpler benziyor, gelecek sezon kim kimle transfer yapar?",
    f"SimRank (c=0,8) iki ağda: yönlü kulüp ağı ve oyuncu–kulüp ağı. Random Forest {pairs} kulüp çiftiyle eğitilir: "
    "özellikler 21/22–23/24, cevap 24/25; test özellikleri 22/23–24/25, cevap 25/26. Bütün ağ ölçüleri ve Node2Vec "
    "her seferinde sadece özellik sezonlarıyla yeniden hesaplanır (sızıntı yok). Gelecek tahmini 23/24–25/26 özellikleriyle yapılır.",
    "ROC-AUC ve Average Precision, sadece Adamic-Adar kullanan basit yöntemle karşılaştırılır. "
    "Yeni bağlarda (daha önce hiç transfer yapmamış çiftler) skor ayrıca verilir; tekrar eden ortaklığı bilmek daha kolaydır.",
)
