"""docs/klasor-duzenle.js (web önizlemesi) Python plan_yap ile aynı planı çıkarmalı."""
import json
import random
import shutil
import subprocess
from pathlib import Path

import pytest

import klasor_duzenle as k

JS = Path(__file__).resolve().parent.parent / "docs" / "klasor-duzenle.js"
KOPRU = """
const api = require(process.argv[1]);
const g = JSON.parse(require("fs").readFileSync(0, "utf8"));
process.stdout.write(JSON.stringify(g.map(([d, m]) => api.planYap(d, m))));
"""
# sonu nokta olan adlar yok: Windows "ad." dosyasını "ad" olarak kaydeder
UZANTILAR = sorted(set().union(*k.KATEGORILER.values()) | k._ATLA | {".XYZ", "", ".PDF", ".Jpg"})


def _tekil(adlar):
    """Büyük/küçük harf duyarsız tekilleştir: Windows'ta a.PDF ile a.pdf aynı dosyadır."""
    return sorted({a.lower(): a for a in adlar}.values())


@pytest.mark.skipif(shutil.which("node") is None, reason="node kurulu değil")
def test_js_python_ile_ayni(tmp_path):
    r = random.Random(9)
    ad = lambda: r.choice(["a", "rapor", "Foto", "x y", ".gizli", "desktop", "a (1)", "b.tar"]) + r.choice(UZANTILAR)
    durumlar = [(_tekil(ad() for _ in range(r.randint(0, 12))),
                 {kat: _tekil(ad() for _ in range(r.randint(0, 3))) for kat in r.sample([*k.KATEGORILER, k.DIGER], 2)})
                for _ in range(150)]
    js = json.loads(subprocess.run(["node", "-e", KOPRU, str(JS)], input=json.dumps(durumlar), capture_output=True,
                                   text=True, encoding="utf-8", check=True).stdout)
    for i, ((dosyalar, mevcut), j) in enumerate(zip(durumlar, js)):
        kl = tmp_path / str(i)
        kl.mkdir()
        for d in dosyalar:
            (kl / d).write_text("x")
        for kat, adlar in mevcut.items():
            (kl / kat).mkdir()
            for d in adlar:
                (kl / kat / d).write_text("x")
        assert [[a.name, b.relative_to(kl).as_posix()] for a, b in k.plan_yap(kl)] == j, (dosyalar, mevcut)
