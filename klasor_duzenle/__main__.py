"""Komut satırı: klasor-duzenle <klasör> [--uygula | --geri-al]"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

from klasor_duzenle import geri_al, plan_yap, uygula


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="klasor-duzenle",
                                description="Dosyaları türüne göre alt klasörlere ayırır. Varsayılan: sadece önizleme.")
    p.add_argument("klasor", nargs="?", default=str(Path.home() / "Downloads"),
                   help="düzenlenecek klasör (varsayılan: İndirilenler)")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--uygula", action="store_true", help="dosyaları gerçekten taşı")
    g.add_argument("--geri-al", action="store_true", help="son düzenlemeyi geri al")
    a = p.parse_args(argv)
    try:
        if a.geri_al:
            sayi, atlanan = geri_al(a.klasor)
            print(f"{sayi} dosya eski yerine taşındı.")
            if atlanan:
                print(f"Atlanan ({len(atlanan)}): " + ", ".join(atlanan))
            return 0
        plan = plan_yap(a.klasor)
    except (OSError, ValueError) as e:
        print(f"hata: {e}", file=sys.stderr)
        return 1
    if not plan:
        print("Taşınacak dosya yok.")
        return 0
    for kaynak, hedef in plan:
        print(f"{kaynak.name}  ->  {hedef.parent.name}/{hedef.name}")
    ozet = Counter(h.parent.name for _, h in plan)
    print("\n" + ", ".join(f"{ad}: {n}" for ad, n in ozet.most_common()))
    if not a.uygula:
        print("\nBu bir önizleme. Taşımak için --uygula ekle.")
        return 0
    yapilan = uygula(a.klasor, plan)
    print(f"\n{len(yapilan)} dosya taşındı. Geri almak için: klasor-duzenle \"{a.klasor}\" --geri-al")
    return 0


if __name__ == "__main__":
    sys.exit(main())
