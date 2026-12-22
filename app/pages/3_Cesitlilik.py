"""Çeşitlilik. SAHİBİ: Yunus. Bu dosyayı sadece Yunus düzenler."""
import boot  # noqa: F401
import streamlit as st

from app.core import ui

# TODO(Yunus): gerçek veriden sonra sonuç cümlesini yaz.
ui.page_header("Çeşitlilik", "Yunus", None)
_, clubs, G = ui.inputs()
dr, pr, stats = ui.need("divrank.csv"), ui.read_output("pagerank.csv"), ui.read_output("stats.csv")
if stats is not None:
    cols = st.columns(len(stats))
    for c, r in zip(cols, stats.itertuples()):
        c.metric(r.metric, f"{float(r.value):.3g}")
if dr is not None:
    ui.network(G, dict(zip(dr["club"], dr["divrank"])))
    if pr is not None:
        st.subheader("İlk 10: PageRank ve DivRank")
        a, b = st.columns(2)
        a.dataframe(pr.head(10)[["club", "pagerank_count"]].merge(clubs, on="club"), hide_index=True)
        b.dataframe(dr.head(10).merge(clubs, on="club"), hide_index=True)
    # TODO(Yunus): çeşitlilik ölçüleri (lig sayısı, Louvain grup sayısı, bağlı çift) + Node2Vec 2B görünümü.

ui.explain(
    "Önemli ama birbirinin kopyası olmayan kulüpler kim?",
    "DivRank (α=0,25, λ=0,9) yönsüz ağda; puan o an güçlü komşuya akar.",
    "DivRank ilk 10'unda bağlı çift sayısı PageRank'ten azsa liste daha çeşitlidir.",
)
