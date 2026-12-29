"""GitHub Pages için tek dosyalık index.html üretir. SAHİBİ: Selami.

Kullanım:  python run_all.py         (outputs/ klasörünü doldurur)
           python web_olustur.py     (index.html dosyasını yazar)

Uygulamanın kodu, verisi ve outputs/*.csv index.html içine gömülür. Sayfa açılınca
Streamlit, stlite sayesinde ziyaretçinin tarayıcısında çalışır; sunucu gerekmez.
Kod, veri ya da sonuçlar değişince yeniden çalıştırıp index.html'i GitHub'a gönder.
"""
import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STLITE = "https://cdn.jsdelivr.net/npm/@stlite/browser@1.16.0/build"
PATTERNS = ["app/**/*.py", "src/__init__.py", "src/graph.py", "src/paths.py",
            "data/processed/*.csv", "outputs/*.csv"]
REQUIREMENTS = ["pyvis"]     # pandas, altair ve networkx bununla ya da Streamlit'le gelir

TEMPLATE = """<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PageRank FC</title>
<link rel="stylesheet" href="__STLITE__/stlite.css">
<style>
  #yukleniyor { position: fixed; inset: 0; z-index: 10; display: flex; flex-direction: column;
    align-items: center; justify-content: center; gap: .5rem; padding: 1.5rem; text-align: center;
    background: #FFFFFF; color: #1B365D; font-family: system-ui, sans-serif; pointer-events: none; }
  #yukleniyor strong { font-size: 1.6rem; }
  #yukleniyor span { max-width: 45ch; line-height: 1.5; color: #5B6B82; }
</style>
</head>
<body>
<div id="root"></div>
<div id="yukleniyor" role="status">
  <strong>PageRank FC</strong>
  <span id="durum">Uygulama yükleniyor. İlk açılış bir dakikayı bulabilir.</span>
</div>
<script type="module">
const kapat = new MutationObserver(() => {
  if (document.querySelector("#root h1, #root [data-testid='stException']")) {
    document.getElementById("yukleniyor").remove();
    kapat.disconnect();
  }
});
kapat.observe(document.getElementById("root"), { childList: true, subtree: true });
try {
  const { mount } = await import("__STLITE__/stlite.js");
  mount(__CONFIG__, document.getElementById("root"));
} catch (hata) {
  document.getElementById("durum").textContent =
    "Uygulama yüklenemedi. İnternet bağlantını kontrol edip sayfayı yenile.";
  console.error(hata);
}
</script>
</body>
</html>
"""


def collect() -> dict[str, str]:
    files = {}
    for pattern in PATTERNS:
        for path in sorted(ROOT.glob(pattern)):
            files[path.relative_to(ROOT).as_posix()] = path.read_text(encoding="utf-8") or "\n"
    return files


def main() -> None:
    sys.path.insert(0, str(ROOT))
    from app.core.data import OUTPUT_OWNERS
    missing = [n for n in OUTPUT_OWNERS if not (ROOT / "outputs" / n).exists()]
    if missing:
        sys.exit("Eksik çıktı: " + ", ".join(missing) + "\nÖnce şunu çalıştır: python run_all.py")

    theme = tomllib.loads((ROOT / ".streamlit/config.toml").read_text(encoding="utf-8"))["theme"]
    files = collect()
    config = {"entrypoint": "app/Ana_Sayfa.py", "requirements": REQUIREMENTS, "files": files,
              "streamlitConfig": {f"theme.{k}": v for k, v in theme.items()}}
    # "<" kaçışı: gömülü koddaki HTML etiketleri <script> bloğunu kapatmasın
    text = json.dumps(config, ensure_ascii=False).replace("<", "\\u003c")
    html = TEMPLATE.replace("__STLITE__", STLITE).replace("__CONFIG__", text)
    (ROOT / "index.html").write_text(html, encoding="utf-8", newline="\n")
    print(f"index.html yazıldı: {len(files)} dosya gömüldü, {len(html.encode()) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
