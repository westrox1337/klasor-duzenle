"""Bir klasördeki dosyaları türüne göre alt klasörlere ayırır. Hiçbir dosyanın üzerine yazmaz."""
from __future__ import annotations

import json
import shutil
from datetime import datetime
from pathlib import Path

__all__ = ["KATEGORILER", "GUNLUK", "plan_yap", "uygula", "geri_al"]
__version__ = "0.1.0"

GUNLUK = ".klasor-duzenle.json"

KATEGORILER: dict[str, set[str]] = {
    "Resimler": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".heic", ".svg", ".ico", ".tif", ".tiff", ".raw"},
    "Videolar": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm", ".flv", ".m4v"},
    "Muzik": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a", ".wma", ".opus"},
    "Belgeler": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".odt", ".ods", ".txt", ".rtf",
                 ".csv", ".md", ".epub"},
    "Arsivler": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Programlar": {".exe", ".msi", ".msix", ".appx", ".bat", ".cmd", ".apk", ".dmg", ".deb", ".iso"},
    "Kod": {".py", ".js", ".ts", ".html", ".css", ".json", ".java", ".c", ".cpp", ".h", ".cs", ".go", ".rs",
            ".sql", ".sh", ".ps1", ".yaml", ".yml", ".ipynb"},
}
DIGER = "Diger"
# yarım inen dosyalara dokunma: tarayıcı indirmeyi bitirince adını değiştiriyor
_ATLA = {".crdownload", ".part", ".partial", ".tmp", ".download"}


def kategori(dosya: Path) -> str:
    uzanti = dosya.suffix.lower()
    for ad, uzantilar in KATEGORILER.items():
        if uzanti in uzantilar:
            return ad
    return DIGER


def _bos_ad(hedef: Path, ayrilan: set[Path]) -> Path:
    """Hedef doluysa "ad (1).uzt", "ad (2).uzt" ... dener."""
    aday, n = hedef, 1
    while aday.exists() or aday in ayrilan:
        aday = hedef.with_name(f"{hedef.stem} ({n}){hedef.suffix}")
        n += 1
    return aday


def plan_yap(klasor: str | Path) -> list[tuple[Path, Path]]:
    """Taşıma planı: [(kaynak, hedef), ...]. Sadece klasörün kendi dosyaları; alt klasörlere girmez."""
    k = Path(klasor)
    if not k.is_dir():
        raise NotADirectoryError(f"Klasör bulunamadı: {k}")
    plan, ayrilan = [], set()
    for f in sorted(k.iterdir(), key=lambda p: p.name.lower()):
        if not f.is_file() or f.is_symlink() or f.name == GUNLUK or f.name.startswith(".") \
                or f.suffix.lower() in _ATLA or f.name.lower() == "desktop.ini":
            continue
        hedef = _bos_ad(k / kategori(f) / f.name, ayrilan)
        ayrilan.add(hedef)
        plan.append((f, hedef))
    return plan


def uygula(klasor: str | Path, plan: list[tuple[Path, Path]]) -> list[tuple[Path, Path]]:
    """Planı uygular ve geri alma günlüğünü yazar. Taşınanları döner."""
    yapilan = []
    gunluk = Path(klasor) / GUNLUK
    try:
        for kaynak, hedef in plan:
            if hedef.exists():  # plan yapıldıktan sonra biri oluşturduysa üzerine yazma
                hedef = _bos_ad(hedef, set())
            hedef.parent.mkdir(exist_ok=True)
            shutil.move(str(kaynak), str(hedef))
            yapilan.append((kaynak, hedef))
    finally:  # yarıda hata olsa bile yapılanlar geri alınabilsin
        if yapilan:
            gunluk.write_text(json.dumps({
                "tarih": datetime.now().isoformat(timespec="seconds"),
                "tasinanlar": [[str(a), str(b)] for a, b in yapilan],
            }, ensure_ascii=False, indent=1), encoding="utf-8")
    return yapilan


def geri_al(klasor: str | Path) -> tuple[int, list[str]]:
    """Son düzenlemeyi geri alır. (geri alınan sayısı, atlanan dosyalar) döner."""
    k = Path(klasor)
    gunluk = k / GUNLUK
    if not gunluk.exists():
        raise FileNotFoundError("Geri alınacak bir düzenleme yok.")
    kayit = json.loads(gunluk.read_text(encoding="utf-8"))
    sayi, atlanan = 0, []
    for eski, yeni in reversed(kayit["tasinanlar"]):
        eski_p, yeni_p = Path(eski), Path(yeni)
        if not yeni_p.exists() or eski_p.exists():  # silinmiş/taşınmış ya da eski yer dolu: dokunma
            atlanan.append(eski_p.name)
            continue
        shutil.move(str(yeni_p), str(eski_p))
        sayi += 1
        try:
            yeni_p.parent.rmdir()  # sadece boşsa siler
        except OSError:
            pass
    if not atlanan:
        gunluk.unlink()
    return sayi, atlanan
