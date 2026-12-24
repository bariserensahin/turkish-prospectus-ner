"""Havuz ön etiketlerini etiketleyicinin klasörüne yükler; sayfa açılınca düzeltilmeye hazır görünür.

  python src/annotate/on_etiket.py --kisi A --kaynak havuz_on_etiket.zip

Kaynak: içinde <kt_id>.conll dosyaları olan klasör ya da zip (metin içerir, depoya girmez).
- Yalnız kişiye atanan havuz KT'leri yüklenir. Başlanmış KT'ye dokunulmaz, bu yüzden iki kez çalıştırmak güvenlidir.
- Metin bu bilgisayardaki korpusla aynı değilse hiçbir şey yazılmaz.
- KT'ler "suruyor" görünür; insan baştan sona okuyup "Bitti" deyince denetlenmiş sayılır.
- Ön etiketin kendisi _gecmis.jsonl'de ilk sürüm olarak kalır; insanın ne kadar değiştirdiği buradan ölçülür.
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import server as sv  # noqa: E402


def unzip(src: Path, dst: Path) -> Path:
    """Zip'ten yalnız KT dosyalarını, klasör yollarını yok sayarak çıkarır."""
    with zipfile.ZipFile(src) as z:
        for i in z.infolist():
            if re.fullmatch(r"KT\d+\.conll", name := i.filename.replace("\\", "/").rsplit("/", 1)[-1]):
                (dst / name).write_bytes(z.read(i))
    return dst


def load(target: sv.Store, src: Path) -> tuple[list[str], list[str], list[str]]:
    """(yüklenen, atlanan, kaynakta olmayan) KT'ler. Önce hepsini doğrular, sonra yazar."""
    source = sv.Store(src, target.units, target.names, target.skip)
    have = [k for k in target.units if (src / f"{k}.conll").exists()]
    spans = {k: [b["spans"] for b in source.load(k)["birimler"]] for k in have}  # metin farklıysa ValueError
    begun = [k for k in have if target.entry(k)["surum"] or (target.folder / f"{k}.conll").exists()]
    fresh = [k for k in have if k not in begun]
    for k in fresh:
        note = "" if any(spans[k]) else "Ön etiket boş; metin bozuk olabilir."
        target.save(k, spans[k], "suruyor", 0, note, 0)
    return fresh, begun, [k for k in target.units if k not in have]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kisi", required=True, choices=["A", "B", "C"])
    ap.add_argument("--kaynak", type=Path, required=True)
    ap.add_argument("--cikti", type=Path, default=sv.DEFAULT_EXPORTS)
    a = ap.parse_args()
    if not a.kaynak.exists():
        raise SystemExit(f"bulunamadı: {a.kaynak}")
    target = sv.load_store(a.kisi, "havuz", a.cikti)
    with tempfile.TemporaryDirectory() as tmp:
        src = a.kaynak if a.kaynak.is_dir() else unzip(a.kaynak, Path(tmp))
        try:
            fresh, begun, missing = load(target, src)
        except ValueError as e:
            raise SystemExit(f"Hiçbir şey yüklenmedi: {e}")
    print(f"{len(fresh)} KT yüklendi, {len(begun)} KT'ye başlanmış olduğu için dokunulmadı, {len(missing)} KT kaynakta yok")


if __name__ == "__main__":
    main()
