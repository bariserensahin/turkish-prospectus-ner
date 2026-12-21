# TrProspNER · Türkçe ilaç prospektüslerinde az veriyle NER

Proje raporu ve kişi bazında aşama planları: [docs/proje_raporu.md](docs/proje_raporu.md)

TİTCK onaylı Türkçe ilaç kullanma talimatlarından (prospektüs) BIO formatında etiketli bir NER veri seti ve
az veriyle (few-shot) varlık tanıma benchmark'ı. Aynı protokol hukuk alanında hazır [TLNER](https://huggingface.co/datasets/incidelen/TLNER)
veri setinde de tekrarlanır.

- Proje raporu (aşamalar, görev dağılımı): https://claude.ai/artifact/YaRKELMjTwmFCnXudjRjJP
- Kararlar: [DECISIONS.md](DECISIONS.md) · Etiketleme kılavuzu: [guidelines/kilavuz.md](guidelines/kilavuz.md)

## Kurulum

```powershell
python -m pip install -r requirements.txt
```

GPU ile eğitim için PyTorch'un CUDA sürümü gerekir; `pip` varsayılan olarak CPU sürümünü kurar. Sanal ortamı
OneDrive dışında tutun (OneDrive binlerce küçük dosyayı eşitlemeye çalışır) ve Python 3.12 kullanın (GLiNER gibi
paketlerin 3.14 sürümü olmayabilir). RTX 40xx ve güncel sürücüde örnek kurulum:

```powershell
py -3.12 -m venv $HOME\venvs\trprospner
& $HOME\venvs\trprospner\Scripts\Activate.ps1
python -m pip install torch --index-url https://download.pytorch.org/whl/cu130
python -m pip install -r requirements.txt
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

Başka bir CUDA sürümü için komutu https://pytorch.org/get-started/locally/ adresinden alın.

PDF'ten metin çıkarmak için `pdftotext` (poppler) önerilir; yoksa betik otomatik olarak `pypdf` kullanır
(çıktı biraz farklı olabilir, aynı derlemi üretmek için herkes aynı aracı kullanmalı).

## Veriyi üretmek

Ham PDF'ler, çıkarılan metin ve TLNER kopyası depoya girmez (TİTCK metinlerinin yeniden dağıtım koşulu henüz
doğrulanmadı; TLNER CC BY-NC). Herkes veriyi kendi bilgisayarında üretir:

```powershell
python run_data_pipeline.py
```

| Adım | Betik | Çıktı | Depoda mı |
| --- | --- | --- | --- |
| catalog | `src/data/fetch_catalog.py` | `data/catalog/` (15.975 KT kaydı, ATC'li ruhsat listesi) | hayır |
| select | `src/data/select_drugs.py` | `data/selection/selected_kt.csv` (170 KT, 14 ATC grubu) | evet |
| download | `src/data/download_kt.py` | `data/raw/kt/*.pdf` | hayır |
| extract | `src/data/extract_text.py` | `data/interim/text/*.txt`, `extract_report.csv` | hayır |
| corpus | `src/data/build_corpus.py` | `data/processed/corpus.jsonl` (~25 bin birim) | hayır |
| split | `src/data/make_split.py` | `data/splits/split_v1.json` (52 test / 113 havuz KT, dondurulmuş) | evet |
| sample | `src/data/sample_units.py` | `data/splits/annotation_units_v1.json` (936 test / 2.034 havuz birim) | evet |
| inception | `src/data/export_inception.py` | `data/annotation/inception_import/{test,pool}/*.conll` | hayır |
| tlner | `src/data/fetch_tlner.py` | `data/external/tlner/*.jsonl` | hayır |

Yalnız bir adımdan başlamak için: `python run_data_pipeline.py --from corpus`.
TİTCK listeleri her hafta güncellenir; `select` adımının sonucu depodaki `selected_kt.csv` ile sabitlenmiştir,
ekip üyeleri `--from download` ile başlayarak aynı 170 KT'yi indirir.

## Model eğitimi (ilk sürüm)

```powershell
python src/models/train_encoder.py --data tlner --model dbmdz/bert-base-turkish-cased --seed 1 --batch 8 --grad-accum 2
```

CUDA varsa fp16 otomatik açılır (`--no-fp16` ile kapatılır). 6 GB bellekli GPU'da `--batch 8 --grad-accum 2`
etkin batch'i 16'da tutar. `metrics.json` ayrıca eğitim süresini, cihazı ve `max_len` yüzünden kesilen test
kelimelerini (`test_truncation`) kaydeder; kesilen kelimeler tahminde `O` sayılır.

Sonuçlar `experiments/runs/<ad>/metrics.json` (katı span mikro/makro F1, tür bazında) ve `predictions.jsonl`.

## Sonuçlar

Koşuların ayrıntısı `experiments/runs/` altında (depoya girmez); özet tablolar `reports/` altında.

| Veri | Model | K | Mikro F1 | Makro F1 | Not |
| --- | --- | --- | --- | --- | --- |
| TLNER | BERTurk (`dbmdz/bert-base-turkish-cased`) | tam (1.509 cümle) | 0,947 | 0,952 | tohum 1, RTX 4050, 4 dk; en zayıf tür LEG (0,87) |

## Klasörler

```
data/        selection/ ve splits/ depoda; diğer alt klasörler yerel
guidelines/  etiketleme kılavuzu
src/data/    veri hattı
src/models/  encoder, GLiNER ve LLM deneyleri
src/eval/    değerlendirme ve istatistik
experiments/ alt küme dosyaları (depoda), çalıştırma çıktıları (yerel)
reports/     sonuç tabloları ve grafikler
paper/       makale taslağı
```

## Ekip

| Rol | Sorumluluk |
| --- | --- |
| A · Veri ve altyapı | veri hattı, alt küme dosyaları, yayın |
| B · Etiketleme ve kalite | kılavuz, pilot, uyum, hakemlik, hata analizi |
| C · Modeller ve değerlendirme | encoder / GLiNER / LLM deneyleri, değerlendirme, grafikler |
