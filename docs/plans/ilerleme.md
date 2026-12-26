# İlerleme

## Aşama 1 — Hazırlık
- [x] Klasör yapısı, örnek veri (`data/sample/`)
- [x] `src/` modülleri (mimari belgeden), `run_all.py`
- [x] Örnek veride tüm sonuçlar belgeyle tutuyor (testlerde: `tests/test_sample_results.py`)
- [x] Arayüz iskeleti: `app/core/` (theme, data, ui) + 5 sayfa
- [x] CLAUDE.md (kök + src + app), README, requirements, .gitignore
- [x] `.claude/settings.json` deny kuralları: içerik hazır (aşağıda); Katman kancası ajan yazmasını engellediği için yapıştırılması yeterli

## Aşama 2–4 — Algoritmalar, yapay zekâ, birleştirme (tamam, dal `selami/tamamlama`)
- [x] Muhammet: `prepare.py` (Kaggle indir + temizle, kiralık dönüşü), 48 kulüp yeterli; Spearman kadro değeri
- [x] Selami: 20 seed modülerlik aralığı, grup×lig + NMI/ARI, `src/findings.py` sonuç cümleleri
- [x] Yunus: çeşitlilik ölçüleri (lig / grup / bağlı çift, yönsüz PR ile), Node2Vec 2B harita
- [x] Batuhan: sezon ayrımlı sızıntısız tahmin, özellik önemi, oyuncu–kulüp SimRank karşılaştırması
- [x] Tüm sayfalar gerçek sonuçları ve sonuç cümlesini gösteriyor
- [x] `tests/` 20 test geçiyor (örnek veri sayıları, temizleme, sızıntı, AppTest)

## Aşama 5 — Teslim (insan işi)
- [x] Rapor taslağı gerçek sayılarla: `docs/RAPOR.md` (herkes kendi bölümünü son hâline getirir)
- [x] Hoca kapsam mesajı hazır: `docs/SUNUM.md` (gönderilmesi yeterli)
- [x] Prova metni ve olası sorular hazır: `docs/SUNUM.md`
- [x] Dal `main`'e birleştirildi, GitHub'a gönderildi

## Aşama 6 — Öneriyle tam uyum (dal `selami/oneri-tamamlama`)
- [x] 8 lig, 84 kulüp; 714 kulüplük geniş ağ (küme düşenler dahil, en az 5 transfer); uyruk bağlı heterojen ağ ve görünüm karşılaştırması
- [x] Sezon sonuçları ve süzgeci, derece dağılımı, Gephi dosyaları, yeni bağ tahmini, oyuncu–kulüp SimRank arayüzde
- [x] `docs/PageRankFC.html`, `docs/Gorev.html`, rapor ve sunum metni yeni sayılarla
- [x] Gephi görüntüsü raporda (`docs/gephi_kulup_agi.png`)
- [x] İki kulüp sorgusu ("transfer yapar mı?") ve Node2Vec yakınları: Streamlit ve `PageRankFC.html`
- [ ] İnsan işi: hocaya kapsam mesajı, herkes kendi rapor bölümü, prova (kişi kişi: `docs/PROJE_MIMARISI.md` bölüm 1)

## `.claude/settings.json` (kopyala-yapıştır)
```json
{ "permissions": { "deny": [
  "Read(./.venv/**)", "Read(./data/raw/**)", "Read(./outputs/**)", "Read(./**/__pycache__/**)"
] } }
```
