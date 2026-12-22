# İlerleme

## Aşama 1 — Hazırlık
- [x] Klasör yapısı, örnek veri (`data/sample/`)
- [x] `src/` modülleri (mimari belgeden), `run_all.py`
- [x] Örnek veride tüm sonuçlar belgeyle tutuyor (Q=0,608 · PR Beşiktaş 0,128 · Ters PR PSG 0,088 · BC Man City 0,377 · SimRank Ars–Tot 0,40 · çap 7)
- [x] Arayüz iskeleti: `app/core/` (theme, data, ui) + 5 sayfa, hepsi AppTest'ten geçiyor
- [x] CLAUDE.md (kök + src + app), README, requirements, .gitignore
- [ ] `.claude/settings.json` deny kuralları (Selami elle ekleyecek; Katman kancası ajan yazmasını engelliyor)
- [ ] GitHub deposu + dallar (`isim/konu`)

## Sıradaki işler (kişi başı)
- Muhammet: `prepare.py` → `data/processed/` ; ağ seyrekse lig başına 10-12 kulüp
- Selami: 20 seed modülerlik aralığı, grup×lig yorumu, sayfa sonuç cümlesi
- Yunus: çeşitlilik ölçüleri (lig / grup / bağlı çift), Node2Vec görünümü
- Batuhan: sezon ayrımlı `pair_features` + `train_and_test` (`run_all.step_predict` içindeki TODO)
