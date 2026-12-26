"""Tasarım token'ları — TEK KAYNAK. SAHİBİ: Selami.
Renk/font değiştirmek isteyen buraya ekler, sayfalara sabit renk yazılmaz."""

INK = "#1B365D"        # yazı
ACCENT = "#D85A30"     # seçili kulüp, buton, tahmin bağı
MUTED = "#5B6B82"      # ikincil yazı
LINE = "#DDE3EA"       # çizgi / kenarlık
PAPER = "#FFFFFF"
PAPER_2 = "#F4F6F9"

LEAGUE_COLORS = {
    "Premier League": "#7F77DD", "La Liga": "#D4537E", "Serie A": "#378ADD",
    "Bundesliga": "#E24B4A", "Ligue 1": "#1D9E75", "Süper Lig": "#EF9F27",
    "Liga Portugal": "#7A8B2A", "Eredivisie": "#8A5A3C",
}
NO_GROUP = "#B8C2CF"   # o sezon bağlantısı olmayan kulüp, ligi bilinmeyen kulüp

# Heterojen ağdaki düğüm türleri
NODE_COLORS = {"player": "#9AA7B8", "club": INK, "league": "#EF9F27", "country": "#1D9E75"}

# Her kişinin sayfa etiketi rengi (sadece küçük sahiplik rozetinde kullanılır)
OWNERS = {
    "Selami": "Louvain · Betweenness",
    "Muhammet": "Veri · PageRank · Heterojen ağ",
    "Yunus": "DivRank · Node2Vec · Derece dağılımı",
    "Batuhan": "SimRank · Random Forest",
}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo+Narrow:wght@500;700&family=Source+Sans+3:wght@400;600&display=swap');
html, body, [class*="css"] {{ font-family: 'Source Sans 3', sans-serif; color: {INK}; }}
h1, h2, h3 {{ font-family: 'Archivo Narrow', sans-serif; letter-spacing: .01em; color: {INK}; }}
h1 {{ font-size: 2.4rem; line-height: 1.1; margin-bottom: .25rem; }}
.pfc-owner {{ display:inline-flex; gap:.5rem; align-items:center; font-size:.8rem;
  text-transform:uppercase; letter-spacing:.08em; color:{MUTED};
  border-top:3px solid {ACCENT}; padding-top:.35rem; }}
.pfc-owner b {{ color:{INK}; }}
.pfc-finding {{ font-size:1.15rem; line-height:1.5; max-width:70ch;
  border-left:3px solid {ACCENT}; padding:.25rem 0 .25rem .9rem; margin:1rem 0 1.5rem; }}
.pfc-finding.todo {{ border-left-color:{LINE}; color:{MUTED}; font-style:italic; }}
.pfc-card {{ border:1px solid {LINE}; border-radius:6px; padding:1rem 1.1rem; background:{PAPER}; }}
.pfc-card h3 {{ margin:0; font-size:1.6rem; text-transform:uppercase; }}
.pfc-card .league {{ font-size:.85rem; font-weight:600; }}
.pfc-row {{ display:flex; justify-content:space-between; padding:.4rem 0;
  border-bottom:1px solid {LINE}; font-size:.95rem; }}
.pfc-row span:last-child {{ font-family:'Archivo Narrow'; font-weight:700; }}
.pfc-sub {{ font-size:.75rem; text-transform:uppercase; letter-spacing:.08em; color:{MUTED}; margin-top:.9rem; }}
.pfc-empty {{ border:1px dashed {LINE}; border-radius:6px; padding:1.2rem; color:{MUTED}; }}
</style>
"""
