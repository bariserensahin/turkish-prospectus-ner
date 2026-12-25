# TrProspNER · Türkçe ilaç prospektüslerinde az veriyle NER

**Güncel sıra ve görevler: [docs/pr_plani.md](docs/pr_plani.md)**

Elle etiketleme, adım adım: [docs/etiketleme_rehberi.md](docs/etiketleme_rehberi.md)  
Etiketleme sayfası: [docs/etiketleme_sayfasi.md](docs/etiketleme_sayfasi.md)  
Eski belgeler (ilk rapor ve INCEpTION planı): [docs/proje_raporu.md](docs/proje_raporu.md), [docs/etiketleme_plani.md](docs/etiketleme_plani.md)

TİTCK onaylı Türkçe ilaç kullanma talimatlarından (prospektüs) BIO formatında etiketli bir NER veri seti ve
az veriyle (few-shot) varlık tanıma benchmark'ı. Aynı protokol hukuk alanında hazır [TLNER](https://huggingface.co/datasets/incidelen/TLNER)
veri setinde de tekrarlanır.

- Proje raporu (aşamalar, görev dağılımı): https://claude.ai/artifact/YaRKELMjTwmFCnXudjRjJP
- Kararlar: [DECISIONS.md](DECISIONS.md) · Etiketleme kılavuzu: [guidelines/kilavuz.md](guidelines/kilavuz.md)

## Kurulum

Python **3.12** kullanın (3.14'te `torch`/`gliner` gibi paketlerin hazır sürümü olmayabilir). Sanal ortamı
OneDrive dışında kurun (OneDrive binlerce küçük dosyayı eşitlemeye çalışır):

```powershell
py -3.12 -m venv $HOME\venvs\trprospner
& $HOME\venvs\trprospner\Scripts\Activate.ps1
```

GPU ile eğitim için PyTorch'un CUDA sürümü gerekir; `pip` varsayılan olarak CPU sürümünü kurar ve sonradan CUDA
sürümünü "zaten kurulu" diye atlar. Bu yüzden torch'u `requirements.txt`'ten **önce** kurun (RTX 40xx, güncel sürücü):

```powershell
python -m pip install torch --index-url https://download.pytorch.org/whl/cu130
```

Sonra:

```powershell
python -m pip install -r requirements.txt
python -c "import torch; print(torch.cuda.is_available())"   # GPU'lu kurulumda True
```

Başka bir CUDA sürümü için komutu https://pytorch.org/get-started/locally/ adresinden alın. Yalnız etiketleme ve
veri hattı için GPU gerekmez.

### pdftotext (poppler) kurulumu

Metin çıkarma için `pdftotext` önerilir; yoksa betik otomatik olarak `pypdf` kullanır.
**Önemli:** Farklı araçlar farklı metin üretebilir ve birim kimlikleri
(`KTxxxx-sN-<özet>`) değişir; ekiptekiler aynı aracı kullanmalı.

- **Windows:** [poppler-windows](https://github.com/oschwartz10612/poppler-windows/releases)
  sürümünü indirip `bin/` klasörünü PATH'e ekleyin; ya da
  [xpdf](https://www.xpdfreader.com/download.html) kurun.
  Doğrulandı: `pdftotext` 4.06 (xpdf) ile hattın tamamı çalışıyor ve
  dondurulmuş birim kimlikleri birebir aynı çıkıyor.
- **Linux:** `sudo apt install poppler-utils` · **macOS:** `brew install poppler`

Sürümü `pdftotext -v` ile not edin. Kurulumdan sonra:

```powershell
pdftotext -v    # kurulu mu?
python run_data_pipeline.py --from download   # ~5-10 dk (170 PDF)
git status      # temiz olmalı: data/splits/ altındaki v1 ve v2 dosyaları değişmemeli
```

### Sorun giderme

- `ModuleNotFoundError: datasets` → `python -m pip install datasets`
  (veri hattının son adımı TLNER için gerekir).
- TİTCK bağlantı/SSL hatası → `truststore` zaten `requirements.txt`'te;
  kurulu olduğundan emin olun.
- `pdftotext` yoksa ya da sürümü farklıysa metin farklılaşır ve birim kimlikleri
  `annotation_units_v2.json` ile tutmaz; INCEpTION dosyalarında blok eksik çıkar.
  Kontrol: `pdftotext -v` → 4.06 (xpdf). Çıkan dosya depodakiyle
  uyuşmuyorsa `pdftotext` kurup `--from extract` ile yeniden çalıştırın.
- `split` ve `sample` adımları dondurulmuş dosya varken atlanır; yeniden
  üretmek için dosyayı silip `python src/data/make_split.py` /
  `python src/data/sample_units.py` çalıştırın (çıktı birebir aynı olmalı).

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
| split | `src/data/make_split.py` | `data/splits/split_v2.json` (52 test / 113 havuz KT, dondurulmuş; v1 ile aynı; testin 30'u etiketlenir) | evet |
| sample | `src/data/sample_units.py` | `data/splits/annotation_units_v2.json` (936 test / 2.034 havuz birim, dondurulmuş) | evet |
| inception | `src/data/export_inception.py` | `data/annotation/inception_import/{test,pool}/*.conll` | hayır |
| tlner | `src/data/fetch_tlner.py` | `data/external/tlner/*.jsonl` | hayır |

Yalnız bir adımdan başlamak için: `python run_data_pipeline.py --from corpus`.

**Geçerli sürüm v2.** v1 dosyaları donmuş kalır ama kullanılmaz (bölüm kalıbı düzeltmesi KT0003 ve KT0146'nın
birim kimliklerini değiştirdi; `DECISIONS.md`). Betikler `data/splits/` içindeki en son sürümü okur.

**main'i çektikten sonra** veri hattı betiklerinde değişiklik varsa korpusu ve etiketleme dosyalarını yeniden
üretin: `python run_data_pipeline.py --from corpus`. Eski korpusla içe aktarma "corpus'ta yok" ya da "blok
sayısı" hatası verir.

**Atlanan birimler:** `data/splits/skip_units.json`'daki birimler (PDF'in e-imza altbilgisi ve bozuk metin)
etiketleme dosyalarında durur, böylece blok sırası manifestle aynı kalır; etiketlenmez ve `import_annotations.py`
bunları çıktıya almaz.
TİTCK listeleri her hafta güncellenir; `select` adımının sonucu depodaki `selected_kt.csv` ile sabitlenmiştir,
ekip üyeleri `--from download` ile başlayarak aynı 170 KT'yi indirir.

## Model eğitimi (ilk sürüm)

```powershell
python src/models/train_encoder.py --data tlner --model dbmdz/bert-base-turkish-cased --seed 1 --batch 8 --grad-accum 2
# XLM-R, 35 koşu; 6 GB GPU'da batch 8 belleğe sığmaz, etkin batch yine 16:
python src/models/run_matrix.py --data tlner --model FacebookAI/xlm-roberta-base --batch 4 --grad-accum 4
```

CUDA varsa fp16 otomatik açılır (`--no-fp16` ile kapatılır). 6 GB bellekli GPU'da `--batch 8 --grad-accum 2`
etkin batch'i 16'da tutar. `metrics.json` ayrıca eğitim süresini, cihazı ve `max_len` yüzünden kesilen test
kelimelerini (`test_truncation`) kaydeder; kesilen kelimeler tahminde `O` sayılır.

Sonuçlar `experiments/runs/<ad>/metrics.json` (katı span mikro/makro F1, tür bazında) ve `predictions.jsonl`.

## GLiNER zero-shot

```powershell
python src/models/run_gliner.py --data tlner --lang tr   # etiket adları: configs/labels_tlner.json
```

Sonuç `experiments/runs/tlner_gliner-multi-v2.1-<dil>_K0_s0/` altına `train_encoder.py` ile aynı biçimde yazılır
(`src/eval/score.py`). Karakter aralıkları `src/eval/spans.py` ile token BIO etiketlerine çevrilir.

## Etiketleme sonrası betikler

| Betik | İş |
| --- | --- |
| `src/data/import_annotations.py` | etiketleme sayfasının (ya da INCEpTION'ın) CoNLL dosyalarını `data/annotated/{pool,test}.jsonl`'e çevirir (token doğrulama + BIO onarımı) |
| `src/data/build_dataset.py` | Etiketleri doğru yerden toplar, `data/annotated/` dosyalarını ve `data/splits/data_v1.json`'ı (sayılar, SHA-256) üretir; `--check` karşılaştırır |
| `src/eval/agreement.py` | İki etiketleyicinin dışa aktarımından çiftler arası katı span F1, %95 güven aralığı, sınır/tür/kaçırma sayıları + anlaşmazlık CSV'si |
| `src/eval/consistency.py` | Aynı yüzey biçiminin farklı etiketlenmesini listeler |
| `src/models/run_dictionary.py` | Sözlük taban çizgisi (ILAC/ETKIN_MADDE); `--gold` ile F1 |
| `src/eval/compare_models.py` | Model çiftleri arasındaki fark, güven aralığı ve Holm düzeltmeli p |
| `src/eval/error_analysis.py` | Hataları sınır, tür, kaçırma, fazladan diye sayar |
| `src/eval/first_labels.py` | Prospektüs sonuçlarını kişilerin ilk etiketleriyle de puanlar |
| `src/data/audit_units.py` | Rastgele 50 birimi yazdırır; hatalar `reports/unit_audit_v1.csv`'ye |
| `src/data/corpus_stats.py` | `reports/corpus_stats.md` üretir |
| `src/data/license_dates.py` | `selected_kt.csv`'ye yaklaşık ruhsat tarihi ekler (katalog gerekir) |

Çıktıların çoğu metin içerir; `data/annotation/agreement|consistency`,
`data/annotated`, `experiments/runs` git dışıdır.

## Sonuçlar

Koşuların ayrıntısı `experiments/runs/` altında (depoya girmez); özet tablolar `reports/` altında.

Katı span mikro F1, 5 tohumun ortalaması (tam: bütün eğitim verisi).

| Veri | Model | K=0 | K=1 | K=5 | K=10 | K=20 | tam |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Prospektüs | BERTurk | | 0,274 | 0,355 | 0,444 | 0,515 | 0,754 |
| Prospektüs | XLM-R | | 0,265 | 0,349 | 0,433 | 0,478 | 0,739 |
| Prospektüs | Qwen3-VL 4B (en çok 20 örnek cümle) | 0,367 | 0,517 | 0,545 | 0,557 | 0,567 | |
| Prospektüs | Turkish-Gemma-9b-T1 (4 bit) | 0,423 | | | | | |
| Prospektüs | GLiNER multi v2.1 (tr) | 0,472 | | | | | |
| Prospektüs | Sözlük (yalnız ILAC, ETKIN_MADDE) | 0,343 | | | | | |
| TLNER | BERTurk | | 0,595 | 0,728 | 0,787 | 0,829 | 0,950 |
| TLNER | XLM-R | | 0,577 | 0,687 | 0,763 | 0,808 | 0,951 |
| TLNER | GLiNER multi v2.1 (tr) | 0,378 | | | | | |

Tamamı: `reports/prosp/summary.md`, `reports/tlner/summary.md`; farkların güven aralıkları `anlamlilik.md`
dosyalarında. **Prospektüs sayıları okunurken:** testin son etiketlerini ve eğitim havuzunun çoğunu Claude verdi.
Kişilerin düzeltilmemiş ilk etiketleriyle puanlanınca BERTurk (tam) 0,754'ten 0,668 ve 0,628'e iner
(`reports/prosp/ilk_etiketler.md`).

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
| A · Veri ve altyapı | Barış Ercan: veri hattı (tamamlandı), 15 test KT'si, havuz taslağına ilk bakış |
| B · Etiketleme ve kalite | KaniCan: A'nın 15 test KT'sinin ikinci etiketi |
| C · Modeller ve değerlendirme | Barış: 15 test KT'si, kılavuz, encoder / GLiNER / LLM deneyleri, hata analizi, yayın |
