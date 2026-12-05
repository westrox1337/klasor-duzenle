import pytest

from klasor_duzenle import GUNLUK, geri_al, plan_yap, uygula
from klasor_duzenle.__main__ import main


def _dosyalar(k, *adlar):
    for ad in adlar:
        (k / ad).write_text(ad, encoding="utf-8")


def test_plan_kategoriler(tmp_path):
    _dosyalar(tmp_path, "foto.JPG", "film.mp4", "rapor.pdf", "kurulum.exe", "garip.xyz", "kod.py")
    plan = {k.name: h.relative_to(tmp_path).as_posix() for k, h in plan_yap(tmp_path)}
    assert plan == {"foto.JPG": "Resimler/foto.JPG", "film.mp4": "Videolar/film.mp4", "rapor.pdf": "Belgeler/rapor.pdf",
                    "kurulum.exe": "Programlar/kurulum.exe", "garip.xyz": "Diger/garip.xyz", "kod.py": "Kod/kod.py"}


def test_onizleme_hicbir_seyi_tasimaz(tmp_path):
    _dosyalar(tmp_path, "a.pdf")
    assert main([str(tmp_path)]) == 0
    assert (tmp_path / "a.pdf").exists() and not (tmp_path / "Belgeler").exists()


def test_atlananlar(tmp_path):
    _dosyalar(tmp_path, "iniyor.crdownload", ".gizli", "desktop.ini", GUNLUK)
    (tmp_path / "altklasor").mkdir()
    _dosyalar(tmp_path / "altklasor", "icerde.pdf")
    assert plan_yap(tmp_path) == []


def test_ayni_ad_uzerine_yazmaz(tmp_path):
    (tmp_path / "Belgeler").mkdir()
    (tmp_path / "Belgeler" / "a.pdf").write_text("eski", encoding="utf-8")
    _dosyalar(tmp_path, "a.pdf")
    uygula(tmp_path, plan_yap(tmp_path))
    assert (tmp_path / "Belgeler" / "a.pdf").read_text(encoding="utf-8") == "eski"
    assert (tmp_path / "Belgeler" / "a (1).pdf").read_text(encoding="utf-8") == "a.pdf"


def test_uygula_ve_geri_al(tmp_path):
    _dosyalar(tmp_path, "a.pdf", "b.png", "c.zip")
    assert len(uygula(tmp_path, plan_yap(tmp_path))) == 3
    assert (tmp_path / "Arsivler" / "c.zip").exists()
    sayi, atlanan = geri_al(tmp_path)
    assert sayi == 3 and atlanan == []
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.pdf", "b.png", "c.zip"]  # boş klasörler ve günlük silindi


def test_geri_al_dolu_yere_yazmaz(tmp_path):
    _dosyalar(tmp_path, "a.pdf")
    uygula(tmp_path, plan_yap(tmp_path))
    (tmp_path / "a.pdf").write_text("yeni", encoding="utf-8")
    sayi, atlanan = geri_al(tmp_path)
    assert sayi == 0 and atlanan == ["a.pdf"]
    assert (tmp_path / "a.pdf").read_text(encoding="utf-8") == "yeni"
    assert (tmp_path / "Belgeler" / "a.pdf").exists() and (tmp_path / GUNLUK).exists()


def test_geri_alinacak_yok(tmp_path):
    with pytest.raises(FileNotFoundError):
        geri_al(tmp_path)
    assert main([str(tmp_path), "--geri-al"]) == 1


def test_olmayan_klasor(tmp_path):
    assert main([str(tmp_path / "yok")]) == 1


def test_cli_uygula(tmp_path, capsys):
    _dosyalar(tmp_path, "a.pdf")
    assert main([str(tmp_path), "--uygula"]) == 0
    assert (tmp_path / "Belgeler" / "a.pdf").exists()
    assert "1 dosya taşındı" in capsys.readouterr().out
