// klasor_duzenle'nin önizleme kısmının JavaScript karşılığı (tarayıcı ve Node). Dosya taşımaz.
(function (kok) {
  "use strict";
  const KATEGORILER = {"Resimler": [".bmp", ".gif", ".heic", ".ico", ".jpeg", ".jpg", ".png", ".raw", ".svg", ".tif", ".tiff", ".webp"], "Videolar": [".avi", ".flv", ".m4v", ".mkv", ".mov", ".mp4", ".webm", ".wmv"], "Muzik": [".aac", ".flac", ".m4a", ".mp3", ".ogg", ".opus", ".wav", ".wma"], "Belgeler": [".csv", ".doc", ".docx", ".epub", ".md", ".ods", ".odt", ".pdf", ".ppt", ".pptx", ".rtf", ".txt", ".xls", ".xlsx"], "Arsivler": [".7z", ".bz2", ".gz", ".rar", ".tar", ".xz", ".zip"], "Programlar": [".apk", ".appx", ".bat", ".cmd", ".deb", ".dmg", ".exe", ".iso", ".msi", ".msix"], "Kod": [".c", ".cpp", ".cs", ".css", ".go", ".h", ".html", ".ipynb", ".java", ".js", ".json", ".ps1", ".py", ".rs", ".sh", ".sql", ".ts", ".yaml", ".yml"]};
  const ATLA = [".crdownload", ".download", ".part", ".partial", ".tmp"];
  const DIGER = "Diger", GUNLUK = ".klasor-duzenle.json";

  function uzanti(ad) { // Python Path.suffix ile aynı
    const i = ad.lastIndexOf(".");
    return i <= 0 || i === ad.length - 1 ? "" : ad.slice(i);
  }

  function kategori(ad) {
    const u = uzanti(ad).toLowerCase();
    for (const [k, liste] of Object.entries(KATEGORILER)) if (liste.includes(u)) return k;
    return DIGER;
  }

  // dosyalar: klasördeki dosya adları; mevcut: {kategori: [o alt klasörde zaten olan adlar]}
  function planYap(dosyalar, mevcut = {}) {
    const ayrilan = new Set(), plan = [];
    const dolu = (k, ad) => (mevcut[k] || []).includes(ad) || ayrilan.has(k + "/" + ad);
    const sirali = [...dosyalar].sort((a, b) => (a.toLowerCase() < b.toLowerCase() ? -1 : a.toLowerCase() > b.toLowerCase() ? 1 : 0));
    for (const ad of sirali) {
      if (ad === GUNLUK || ad.startsWith(".") || ATLA.includes(uzanti(ad).toLowerCase()) || ad.toLowerCase() === "desktop.ini") continue;
      const k = kategori(ad), u = uzanti(ad), govde = u ? ad.slice(0, -u.length) : ad;
      let hedef = ad;
      for (let n = 1; dolu(k, hedef); n++) hedef = govde + " (" + n + ")" + u;
      ayrilan.add(k + "/" + hedef);
      plan.push([ad, k + "/" + hedef]);
    }
    return plan;
  }

  const api = { kategori, planYap, KATEGORILER };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else kok.KlasorDuzenle = api;
})(this);
