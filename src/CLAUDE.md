# src/ — algoritmalar
- Sahipler: prepare/graph/pagerank = Muhammet · community/findings = Selami · divrank/stats/embedding = Yunus · simrank/predict = Batuhan
- Yön: PageRank, Ters PR, SimRank → yönlü `G`. Louvain, Betweenness, DivRank, Node2Vec, çap → yönsüz `undirected(G)`.
- Sabit tohum: `seed=42`. Betweenness ağırlıksız.
- Tahmin: PageRank/SimRank/Node2Vec sadece özellik sezonlarıyla yeniden hesaplanır (sızıntı yok).
- Yeni çıktı eklersen: `run_all.py` içine `step_*` ekle, `app/core/data.py` → `OUTPUT_OWNERS` güncelle.
- Örnek veri beklenen sonuçlar: modülerlik ≈0,61 · PR #1 Beşiktaş 0,128 · Ters PR #1 PSG 0,088 · Betweenness Man City 0,377.
- Gerçek veri: `python -m src.prepare [--download]` → `data/processed/` (depoda var). fee = M€, örnek veride M£.
- `findings.py` sayfa cümlelerini diğer çıktılardan üretir; `run_all.py` sonunda `findings` adımı. Gerçek veri sonuçları: `docs/RAPOR.md`.
- Test: `python -m pytest -q` (örnek veri sayıları burada sabit; değiştirirsen testler kırılır).
