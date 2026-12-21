# Kararlar

Projede alınan kararlar ve gerekçeleri. Bir karar değişirse eski satır silinmez, altına tarihli yeni satır eklenir.

## Kapsam

- **Alan:** TİTCK onaylı ilaç Kullanma Talimatları (KT, hasta dili). Yargıtay kararları yeniden etiketlenmez; hukuk alanı için hazır [TLNER](https://huggingface.co/datasets/incidelen/TLNER) kullanılır. Gerekçe: Türkçe hukuk NER'inde etiketli veri zaten var, ilaç metninde açık veri seti yok.
- **Proje raporu:** https://claude.ai/artifact/YaRKELMjTwmFCnXudjRjJP

## Veri

- **Kaynak:** KT listesi https://www.titck.gov.tr/kubkt tablosundan, ATC kodları "Ruhsatlı Beşeri Tıbbi Ürünler Listesi"nden (https://www.titck.gov.tr/dinamikmodul/85) alınır.
- **Seçim:** Yalnız tek etkin maddeli ürünler; her etkin maddeden tek KT (en güncel onaylı); 14 ATC ana grubundan dengeli; tohum 42; 170 aday (bozuk PDF payı). Betik: `src/data/select_drugs.py`.
- **Bölme:** KT (= etkin madde) düzeyinde, ATC grubuna göre tabakalı, %30 test. Bölme bir kez dondurulur (`data/splits/split_v1.json`), sonra değiştirilmez.
- **Birim:** Cümle ya da madde işaretli öğe. Yan etki listeleri noktalama olmadan yazıldığı için madde işareti birim sınırıdır.
- **Tekrar:** Aynı kalıp cümle (rakamlar ve büyük/küçük harf yok sayılarak) derlemde en çok 3 kez kalır.
- **Tokenizasyon:** Boşluk + noktalama; kesme işaretli ek ayrı token (`PLUS'ı` → `PLUS` `'ı`) ve her zaman `O`.
- **Depoya girmeyen:** PDF'ler, çıkarılan metin, `corpus.jsonl`, TLNER kopyası. TİTCK metinlerinin yeniden dağıtım koşulu doğrulanana kadar depoda yalnız kimlik listeleri ve betikler tutulur. Herkes veriyi `python run_data_pipeline.py` ile kendi bilgisayarında üretir.

## Etiket şeması (taslak, pilotla kesinleşir)

`ILAC`, `ETKIN_MADDE`, `HASTALIK`, `YAN_ETKI`, `DOZ`, `SIKLIK_SURE`, `YOL`, `FORM` — tanımlar ve sınır kuralları `guidelines/kilavuz.md`.

## Deney

- **K:** Tür başına K varlık örneği; Yang & Katiyar (2020) açgözlü örnekleme. K ∈ {0, 1, 5, 10, 20, 50, 100} + tam havuz; her K için 5 tohum.
- **Geliştirme seti yok:** Hiperparametreler deneyden önce sabitlenir; test setine bakarak ayar yapılmaz.
- **Ölçüt:** seqeval katı span mikro F1 (`mode='strict'`, IOB2); ikincil olarak makro F1, tür bazında F1, kısmi eşleşme F1.

## Açık sorular

- [ ] TİTCK KT metinlerinin yeniden dağıtım koşulu (A)
- [ ] BioBERTurk lisansı: model sayfasında yok, yazarlara sorulacak (C)
- [ ] Kapalı LLM API bütçesi (C)
- [ ] Kod lisansı (öneri: MIT) ve veri lisansı (ekip kararı)
