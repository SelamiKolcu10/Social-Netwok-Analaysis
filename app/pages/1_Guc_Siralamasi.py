"""Güç Sıralaması. SAHİBİ: Muhammet. Bu dosyayı sadece Muhammet düzenler."""
import boot  # noqa: F401
import streamlit as st

from app.core import ui

# TODO(Muhammet): gerçek veriden sonra sonuç cümlesini yaz.
ui.page_header("Güç Sıralaması", "Muhammet", None)
_, _, G = ui.inputs()
pr = ui.need("pagerank.csv")
if pr is not None:
    by = st.radio("Sırala", ["pagerank_count", "pagerank_fee", "reverse_pagerank"], horizontal=True,
                  format_func={"pagerank_count": "Transfer sayısı", "pagerank_fee": "Bonservis",
                               "reverse_pagerank": "Satıcı (Ters PR)"}.get)
    ui.network(G, dict(zip(pr["club"], pr[by])), selected=pr.sort_values(by).iloc[-1]["club"])
    st.bar_chart(pr.nlargest(10, by).set_index("club")[by], horizontal=True)
    st.dataframe(pr.sort_values(by, ascending=False), hide_index=True, width="stretch")
    # TODO(Muhammet): kadro değeri ile Spearman korelasyonu tablosu.

ui.explain(
    "En güçlü alıcı ve en etkili satıcı kulüp kim?",
    "PageRank (α=0,85) yönlü satan→alan ağında. Ters PageRank'te oklar çevrilir.",
    "Önemli kulüplerden oyuncu alan kulüp yükselir. Sayı ve bonservis ağırlığı farklı kulüpleri öne çıkarabilir.",
)
