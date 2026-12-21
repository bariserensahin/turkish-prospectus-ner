# LLM ile az-veri NER

```powershell
ollama pull <model>
python src/models/run_llm.py --data tlner --model <model> --k 0
python src/models/run_llm.py --data tlner --model <model> --k 5 --seed 1 --num-ctx 4096
```

- **Prompt:** sistem mesajında görev, alan ve her türün bir satırlık tanımı (`configs/labels_<veri>.json`).
  Ardından K alt kümesindeki cümleler kullanıcı/asistan sırasıyla örnek olarak verilir (cümle → JSON), en
  sonda test cümlesi.
- **Örnekler:** yalnız `experiments/splits/<veri>_K<K>_seed<s>.json` alt kümesinden. Alt küme `--max-demos`'tan
  (20) büyükse test cümlesine BM25 ile en benzer 20 cümle alınır; en benzer olan test cümlesine en yakın konur.
- **Çıktı:** Ollama `format` parametresine JSON şeması verilir: `{"varliklar": [{"metin", "tur"}]}`, `tur`
  izin verilen türlerden biri. Sıcaklık 0, `think: false`.
- **Kaynak metne eşleme:** `src/eval/spans.py` `surface_to_bio`. Her `metin` cümlede soldan sağa, önceki
  eşleşmelerle çakışmadan aranır; boşluk, büyük/küçük harf ve kesme işareti farkı önemsizdir. Bulunamayan
  çıktı "uydurma" sayılır: `metrics.json` içinde `span_matching` ve `hallucination_rate`.
- **Önbellek:** her istek ve cevap `experiments/cache/llm_<model>.jsonl` (depoya girmez, kaynak metin içerir).
  Aynı istek tekrar modele gönderilmez; koşu yarıda kalırsa aynı komut kaldığı yerden sürer.
- **Bellek:** 6 GB GPU'da 4B bir model 8192 bağlamla kısmen CPU'ya taşar ve ~3 kat yavaşlar; `--num-ctx 4096`
  ile tamamen GPU'da çalışır. K = 5'te prompt ~1.500 token; K ≥ 20'de 20 örnekle 4096 yetmeyebilir.
- **Kapalı API modeli:** aynı prompt ve şema ile ayrı bir sağlayıcı fonksiyonu eklenecek (bütçe kararı bekliyor).
  Anahtar `.env` dosyasında tutulur.
