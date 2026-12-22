"""Çeşitlilik. SAHİBİ: Yunus. Bu dosyayı sadece Yunus düzenler."""
import boot  # noqa: F401
import streamlit as st

from app.core import ui

ui.page_header("Çeşitlilik", "Yunus", ui.finding("diversity"))
_, clubs, G = ui.inputs()
dr, stats = ui.need("divrank.csv"), ui.read_output("stats.csv")
STAT_LABELS = {"nodes": "Kulüp", "edges": "Kenar", "transfers": "Transfer", "density": "Yoğunluk",
               "components": "Parça", "giant_size": "En büyük parça", "diameter": "Çap",
               "avg_degree": "Ort. derece"}
if stats is not None:
    cols = st.columns(len(stats))
    for c, r in zip(cols, stats.itertuples()):
        c.metric(STAT_LABELS.get(r.metric, r.metric), f"{float(r.value):.3g}")
if dr is not None:
    ui.network(G, dict(zip(dr["club"], dr["divrank"])))
    div = ui.read_output("diversity.csv")
    if div is not None:
        st.subheader("İlk 10 ne kadar çeşitli?")
        st.dataframe(div.rename(columns={"ranking": "Sıralama", "leagues": "Farklı lig",
                                         "groups": "Farklı Louvain grubu",
                                         "connected_pairs": "Birbirine bağlı çift"}),
                     hide_index=True, width="stretch")
    st.subheader("İlk 10: yönsüz PageRank ve DivRank")
    a, b = st.columns(2)
    if "pagerank_u" in dr:
        a.dataframe(dr.nlargest(10, "pagerank_u")[["club", "pagerank_u"]].merge(clubs, on="club"),
                    hide_index=True, width="stretch")
    b.dataframe(dr.head(10)[["club", "divrank"]].merge(clubs, on="club"), hide_index=True, width="stretch")

xy = ui.read_output("embeddings_2d.csv")
if xy is not None:
    st.subheader("Node2Vec haritası")
    ui.league_scatter(xy.merge(clubs, on="club"))
    st.caption("Her nokta bir kulüp. Yürüyüşlerde birlikte geçen kulüpler yakın düşer (32 boyut → PCA ile 2 boyut).")

ui.explain(
    "Önemli ama birbirinin kopyası olmayan kulüpler kim?",
    "DivRank (α=0,25, λ=0,9) yönsüz ağda; puan o an güçlü komşuya akar. Adil karşılaştırma için PageRank de yönsüz ağda.",
    "DivRank ilk 10'unda bağlı çift sayısı PageRank'ten azsa liste daha çeşitlidir. "
    "DivRank 'her ligden bir kulüp' garantisi vermez, ağdaki komşuluğa bakar.",
)
