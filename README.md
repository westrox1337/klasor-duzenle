# klasor-duzenle

Dağınık bir klasörü (İndirilenler, Masaüstü...) dosya türüne göre alt klasörlere ayırır:
`Resimler`, `Videolar`, `Muzik`, `Belgeler`, `Arsivler`, `Programlar`, `Kod`, `Diger`.
Bağımlılık yok.

**Tarayıcıda önizle (dosya taşımaz):** https://westrox1337.github.io/klasor-duzenle/

## Güvenli

- **Varsayılan önizlemedir.** Ne yapacağını gösterir, hiçbir şeyi taşımaz. Taşımak için `--uygula`.
- **Üzerine yazmaz.** Hedefte aynı adlı dosya varsa `rapor (1).pdf` olarak taşır.
- **Geri alınabilir.** Her düzenleme `.klasor-duzenle.json` günlüğüne yazılır, `--geri-al` hepsini eski yerine koyar.
  Eski yerine o arada başka dosya geldiyse ona dokunmaz, atladığını söyler.
- İnmekte olan dosyalara (`.crdownload`, `.part`, `.tmp`), gizli dosyalara ve alt klasörlere dokunmaz.

## Kullanım

```
pip install .

klasor-duzenle                       # İndirilenler için önizleme
klasor-duzenle "C:\Users\ben\Desktop" --uygula
klasor-duzenle "C:\Users\ben\Desktop" --geri-al
```

Örnek çıktı:

```
fatura.pdf  ->  Belgeler/fatura.pdf
tatil.jpg  ->  Resimler/tatil.jpg
setup.exe  ->  Programlar/setup.exe

Belgeler: 1, Resimler: 1, Programlar: 1

Bu bir önizleme. Taşımak için --uygula ekle.
```

Python'dan:

```python
from klasor_duzenle import plan_yap, uygula, geri_al

plan = plan_yap("C:/Users/ben/Downloads")
uygula("C:/Users/ben/Downloads", plan)
```

Kategoriler `klasor_duzenle.KATEGORILER` sözlüğünde; uzantı ekleyip çıkarabilirsin.

## Test

```
pip install pytest
python -m pytest
```

Lisans: MIT
