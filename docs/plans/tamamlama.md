# Tamamlama planı (tek dal: `selami/tamamlama`)

Gerçek veri: Kaggle `davidcariboo/player-scores` (2026-09-05 sürümü). 8 kulüp/lig yeterli
(817 transfer, yoğunluk 0,38, tek parça) → 48 kulüp kalıyor.

- [x] Muhammet: `prepare.py` (indir + temizle), kadro değeri dosyası, PR–kadro değeri Spearman, sayı/bonservis karşılaştırması
- [x] Selami: 20 seed modülerlik aralığı, grup×lig tablosu + NMI, sonuç cümleleri
- [x] Yunus: çeşitlilik ölçüleri (lig/grup/bağlı çift; yönsüz PR ile), Node2Vec 2B görünüm
- [x] Batuhan: sezon ayrımlı tahmin (sızıntısız), oyuncu–kulüp SimRank karşılaştırması, 26/27 bonus doğrulama
- [x] `outputs/findings.csv`: sayfa sonuç cümleleri pipeline'da üretilir (arayüz hesap yapmaz)
- [x] Arayüz sayfaları yeni çıktıları gösterir
- [x] `tests/`: örnek veri beklenen sayılar, prepare birim testleri, sızıntı testi, AppTest
- [x] Belgeler: ilerleme, `docs/RAPOR.md` (rapor taslağı, gerçek sayılarla)
