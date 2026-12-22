"""Güç Sıralaması. SAHİBİ: Muhammet. Bu dosyayı sadece Muhammet düzenler."""
import boot  # noqa: F401
import streamlit as st

from app.core import ui

ui.page_header("Güç Sıralaması", "Muhammet", ui.finding("power"))
_, _, G = ui.inputs()
pr = ui.need("pagerank.csv")
LABELS = {"pagerank_count": "Transfer sayısı", "pagerank_fee": "Bonservis",
          "reverse_pagerank": "Satıcı (Ters PR)"}
if pr is not None:
    by = st.radio("Sırala", list(LABELS), horizontal=True, format_func=LABELS.get)
    ui.network(G, dict(zip(pr["club"], pr[by])), selected=pr.sort_values(by).iloc[-1]["club"])
    st.bar_chart(pr.nlargest(10, by).set_index("club")[by], horizontal=True)
    st.dataframe(pr.sort_values(by, ascending=False), hide_index=True, width="stretch")

    val = ui.read_output("pagerank_value.csv")
    if val is not None:
        st.subheader("PageRank ile kadro değeri uyuşuyor mu?")
        st.dataframe(val.assign(measure=val["measure"].map(LABELS)).rename(
            columns={"measure": "Sıralama", "spearman": "Spearman ρ", "p_value": "p"}),
            hide_index=True, width="stretch")
        st.caption("ρ 1'e yakınsa sıralama kadro değeriyle aynı yönde, 0'a yakınsa ilgisiz.")

ui.explain(
    "En güçlü alıcı ve en etkili satıcı kulüp kim?",
    "PageRank (α=0,85) yönlü satan→alan ağında. Ters PageRank'te oklar çevrilir. "
    "Kadro değeri: kulübün güncel oyuncularının piyasa değeri toplamı (Transfermarkt).",
    "Önemli kulüplerden oyuncu alan kulüp yükselir. Sayı ve bonservis ağırlığı farklı kulüpleri öne çıkarabilir: "
    "çok sayıda ucuz/bedelsiz transfer yapan kulüp sayıda, pahalı transfer yapan bonserviste öne geçer.",
)
