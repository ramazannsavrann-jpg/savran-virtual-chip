# İş kaydı (çakışma önleme)

Birden fazla sohbet/hesap ve gece döngüsü aynı repoda çalışıyor. Bir işe başlamadan ÖNCE buraya tek satır yaz,
bitince durumunu güncelle. Satırı "devam" olan bir işi başka sohbet almaz. (Kurucu kuralı, 2026-11-28.)

Biçim: `kod | sohbet | durum | başlangıç | not`

| Kod | Sohbet | Durum | Başlangıç | Not |
|---|---|---|---|---|
| EXP-JC1b | gece döngüsü / ana çip sohbeti | sırada | 2026-11-28 | HANDOFF 7. bölüm |
| EXP-AB1 PNR | ana çip sohbeti | sırada | 2026-11-28 | RPS=2 N=4 PNR + güç |
| ARGE-M1 ölçüm sözleşmesi (ADR-009) | tartışma-masası sohbeti | devam | 2026-11-28 | Ar-Ge masası #1 kararı |
| ARGE-M2 izli güç akışı (VCD/SAIF) | tartışma-masası sohbeti | devam | 2026-11-28 | varsayılan aktivite yerine gerçek nonce taraması izi; önce SYNTH netlist, sonra PNR |
| ASAP7-1 7 nm sanal düğüm akışı | asap7 sohbeti | devam | 2026-11-28 | yalnız yeni klasör eda/asap7/ + docs; sky130 dosyalarına ve sıradaki işlere dokunmaz |
| EXP-DA1 Intel tur yeniden zamanlama (US10755242) | EXP-DA1 sohbeti | bitti (tutulmadı, sınırda) | 2026-11-28 | yalnız rtl/sha256d_miner_da.sv, eda/exp-da1/, test seçeneği --design da; diğer işlere dokunmaz |
