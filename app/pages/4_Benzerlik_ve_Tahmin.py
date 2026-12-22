"""Benzerlik ve Tahmin. SAHİBİ: Batuhan. Bu dosyayı sadece Batuhan düzenler."""
import boot  # noqa: F401
import streamlit as st

from app.core import ui

# TODO(Batuhan): gerçek veriden sonra sonuç cümlesini yaz.
ui.page_header("Benzerlik ve Tahmin", "Batuhan", None)
_, _, G = ui.inputs()
sim, pred, scores = ui.need("simrank.csv"), ui.need("predictions.csv"), ui.read_output("model_scores.csv")
club = st.selectbox("Kulüp", sorted(G))
if pred is not None:
    mine = pred[(pred["a"] == club) | (pred["b"] == club)].nlargest(3, "probability")
    ui.network(G, selected=club, predicted=list(zip(mine["a"], mine["b"])))
    st.caption("Kesikli turuncu çizgi = tahmin edilen transfer")
a, b = st.columns(2)
if sim is not None:
    a.subheader("En benzer kulüpler")
    a.dataframe(sim.loc[club].drop(club).nlargest(5).rename("simrank"), width="stretch")
if pred is not None:
    b.subheader("En olası 10 transfer")
    b.dataframe(pred.head(10), hide_index=True, width="stretch")
if scores is not None:
    st.dataframe(scores, hide_index=True)

ui.explain(
    "Hangi kulüpler benziyor, gelecek sezon kim kimle transfer yapar?",
    "SimRank (c=0,8) yönlü ağda. Random Forest çift özellikleriyle eğitilir; özellikler sadece geçmiş sezonlardan.",
    "ROC-AUC ve Average Precision, sadece Adamic-Adar kullanan basit yöntemle karşılaştırılır.",
)
