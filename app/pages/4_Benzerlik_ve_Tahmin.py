"""Benzerlik ve Tahmin. SAHİBİ: Batuhan. Bu dosyayı sadece Batuhan düzenler."""
import boot  # noqa: F401
import streamlit as st

from app.core import ui

ui.page_header("Benzerlik ve Tahmin", "Batuhan", ui.finding("similarity"))
_, _, G = ui.inputs()
sim, pred, scores = ui.need("simrank.csv"), ui.need("predictions.csv"), ui.read_output("model_scores.csv")
SCORE_LABELS = {"rf_auc": "Random Forest ROC-AUC", "rf_ap": "Random Forest AP",
                "baseline_auc": "Adamic-Adar ROC-AUC", "baseline_ap": "Adamic-Adar AP",
                "positive_rate_test": "Transfer yapan çift oranı (test)",
                "train_pairs": "Eğitim çifti", "test_pairs": "Test çifti"}
if scores is not None and "rf_auc" in set(scores["metric"]):
    s = dict(zip(scores["metric"], scores["value"].astype(float)))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("RF ROC-AUC", f"{s['rf_auc']:.3f}", f"{s['rf_auc'] - s['baseline_auc']:+.3f} vs Adamic-Adar")
    c2.metric("RF AP", f"{s['rf_ap']:.3f}", f"{s['rf_ap'] - s['baseline_ap']:+.3f} vs Adamic-Adar")
    c3.metric("Adamic-Adar ROC-AUC", f"{s['baseline_auc']:.3f}")
    c4.metric("Pozitif oranı", f"{s['positive_rate_test']:.0%}")

club = st.selectbox("Kulüp", sorted(G))
if pred is not None:
    mine = pred[(pred["a"] == club) | (pred["b"] == club)].nlargest(3, "probability")
    ui.network(G, selected=club, predicted=list(zip(mine["a"], mine["b"])))
    st.caption("Kesikli turuncu çizgi = gelecek sezon için tahmin edilen transfer")
a, b = st.columns(2)
if sim is not None:
    a.subheader("En benzer kulüpler")
    a.dataframe(sim.loc[club].drop(club).nlargest(5).rename("simrank"), width="stretch")
if pred is not None:
    b.subheader("En olası 10 transfer")
    b.dataframe(pred.head(10), hide_index=True, width="stretch")

imp = ui.read_output("feature_importance.csv")
if imp is not None:
    st.subheader("Model hangi özelliğe bakıyor?")
    st.bar_chart(imp.set_index("feature")["importance"], horizontal=True)

cmp_ = ui.read_output("simrank_compare.csv")
if cmp_ is not None:
    with st.expander("SimRank: kulüp ağı ve oyuncu–kulüp ağı karşılaştırması"):
        st.dataframe(cmp_.head(20), hide_index=True, width="stretch")
        st.caption("Oyuncu–kulüp ağında bir oyuncu az kulübe bağlı olduğu için skorlar küçük kalır; "
                   "ana sonuç kulüp ağından gelir.")
if scores is not None:
    with st.expander("Tüm model skorları"):
        st.dataframe(scores.assign(metric=scores["metric"].map(lambda m: SCORE_LABELS.get(m, m))),
                     hide_index=True, width="stretch")

ui.explain(
    "Hangi kulüpler benziyor, gelecek sezon kim kimle transfer yapar?",
    "SimRank (c=0,8) yönlü ağda. Random Forest 1.128 kulüp çiftiyle eğitilir: özellikler 21/22–23/24, cevap 24/25; "
    "test özellikleri 22/23–24/25, cevap 25/26. PageRank, SimRank ve Node2Vec her seferinde sadece özellik "
    "sezonlarıyla yeniden hesaplanır (sızıntı yok). Gelecek tahmini 23/24–25/26 özellikleriyle yapılır.",
    "ROC-AUC ve Average Precision, sadece Adamic-Adar kullanan basit yöntemle karşılaştırılır. "
    "Transfer yapan çift az olduğu için AP, pozitif oranıyla kıyaslanmalıdır.",
)
