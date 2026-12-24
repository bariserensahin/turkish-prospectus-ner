# Değerlendirme

Bütün model aileleri (encoder, GLiNER, LLM, sözlük) sonucu aynı biçimde yazar:
`experiments/runs/<veri>_<model>_<K etiketi>_s<tohum>/metrics.json` ve `predictions.jsonl`.
Ana ölçüt seqeval katı (strict, IOB2) span mikro F1'dir; makro F1 ve tür bazında F1 de kaydedilir.

## 1. Sonuçları toplamak

```powershell
python src/eval/collect.py --data tlner
```

`reports/results_tlner.csv` dosyasına koşu başına bir satır yazar ve her encoder için eksik K × tohum
kombinasyonlarını listeler.

## 2. Tablo ve çizimler

```powershell
python src/eval/make_report.py --data tlner
```

`reports/tlner/` altında:

- `learning_curve.png`: K'ya karşı mikro F1, model başına ortalama ve ±1 std bandı. K ekseni sıralı ve eşit
  aralıklı (0, 1, 5, 10, 20, 50, 100, tam).
- `per_type_<model>.png`: tür × K ısı haritası.
- `summary.md`: model × K tablosu (ortalama ± std, koşu sayısı) ve kesişme K'si (encoder'ın diğer modeli
  ortalamada ilk geçtiği K).

## 3. Anlamlılık testi

Ana tablo (`reports/<veri>/anlamlilik.md`):

```powershell
python src/eval/compare_models.py --data prosp
```

Eşleştirilmiş bootstrap (Dror ve ark., 2018; 10.000 örnek). Her örnekte iki modelin bütün tohumları aynı test
parçalarıyla puanlanır, tohum ortalamalarının farkı alınır. Prospektüste **KT'ler** çekilir, çünkü aynı KT'nin
cümleleri bağımsız değildir; TLNER'de belge kimliği olmadığından cümleler çekilir. p iki yönlüdür, Holm düzeltmesi
tablodaki bütün çiftlere birden yapılır. Test yalnız test örneklerinin belirsizliğini ölçer; hangi K alt kümesinin
çekildiğinden gelen belirsizlik özet tablodaki ± std'dedir.

İki tek koşuyu karşılaştırmak için:

```powershell
python src/eval/significance.py --data tlner --a experiments/runs/<A> --b experiments/runs/<B>
```

Bu betik cümle düzeyinde çeker; prospektüste güven aralığını olduğundan dar gösterebilir. Test cümleleri yerine koyarak
yeniden çekilir, iki sistem aynı örnekte puanlanır. Çıktı: iki F1, fark, farkın %95 güven aralığı ve
`p_a_not_better` = P(F1_A − F1_B ≤ 0). Yalnız iki koşunun ortak cümleleri kullanılır (ör. LLM test setinin bir
kısmında koşturulduysa).

## 4. Hata türleri ve ilk etiketler

```powershell
python src/eval/error_analysis.py --data prosp   # reports/prosp/hatalar.md
python src/eval/first_labels.py                  # reports/prosp/ilk_etiketler.md
```

`hatalar.md`: koşu başına ortalama sınır, tür, kaçırma ve fazladan sayısı. `ilk_etiketler.md`: aynı tahminler testin
son etiketleriyle ve kişilerin düzeltilmemiş ilk etiketleriyle puanlanır. Testin son kararlarını ve havuzun çoğunu
Claude etiketlediği için bu tablo sonuçlarla birlikte verilmelidir.
