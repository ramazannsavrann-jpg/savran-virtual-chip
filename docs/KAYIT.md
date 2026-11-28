# İş kaydı (çakışma önleme)

Birden fazla sohbet/hesap ve gece döngüsü aynı repoda çalışıyor. Bir işe başlamadan ÖNCE buraya tek satır yaz,
bitince durumunu güncelle. Satırı "devam" olan bir işi başka sohbet almaz. (Kurucu kuralı, 2026-11-28.)

Biçim: `kod | sohbet | durum | başlangıç | not`

| Kod | Sohbet | Durum | Başlangıç | Not |
|---|---|---|---|---|
| EXP-JC1b | gece döngüsü / ana çip sohbeti | sırada | 2026-11-28 | HANDOFF 7. bölüm |
| EXP-AB1 PNR | ana çip sohbeti | sırada | 2026-11-28 | RPS=2 N=4 PNR + güç |
| ARGE-M1 ölçüm sözleşmesi (ADR-009) | tartışma-masası sohbeti | bitti | 2026-11-28 | Ar-Ge masası #1 kararı |
| ARGE-M2 izli güç akışı (VCD) SYNTH | tartışma-masası sohbeti | bitti | 2026-11-28 | docs/benchmarks/2026-11-28-arge-m2-traced-power.md |
| ARGE-M3 izli güç PNR (RPS=2 eşit sıkılık) | tartışma-masası sohbeti | bitti | 2026-11-28 | config eda/pnr/miner_rps2_t9 (9,0 ns); cloud_pnr.sh artık 6_final.v/.spef saklıyor; Hetzner token bu sohbette verilmeli |
| ASAP7-1 7 nm sanal düğüm akışı | asap7 sohbeti | tamam (madenci: global route; ayrıntılı route 8 GB bellekte kaldı → Hetzner) | 2026-11-28 | yalnız yeni klasör eda/asap7/ + docs; sky130 dosyalarına ve sıradaki işlere dokunmaz |
| ASAP7-2 madenci ayrıntılı kablolama (GitHub Actions 16 GB) | asap7 sohbeti | devam | 2026-11-28 | yalnız .github/workflows/asap7-pnr.yml + eda/asap7/; dal asap7-route; Hetzner kullanmaz |
| EXP-DA1 Intel tur yeniden zamanlama (US10755242) | EXP-DA1 sohbeti | bitti (tutulmadı, sınırda) | 2026-11-28 | yalnız rtl/sha256d_miner_da.sv, eda/exp-da1/, test seçeneği --design da; diğer işlere dokunmaz |
| EXP-DA1b izli güç (DA=0/1/3, RPS=2, SYNTH) | EXP-DA1 sohbeti | bitti (RED: enerji +%7,6/+%10,2) | 2026-11-28 | bulutsuz; ARGE-M2 akışını yalnız kullanır (eda/trace-power dosyalarını değiştirmez), çıktılar eda/exp-da1/trace/ |
| EXP-AB1-TP AsicBoost izli güç (RPS=2 N=4, SYNTH) | EXP-DA1 sohbeti | devam | 2026-11-28 | bulutsuz; yalnız yeni klasör eda/exp-ab1-tp/; eda/trace-power ve AB1 PNR işine dokunmaz |
| ARGE-M4 RPS=3/4 izli güç (SYNTH) | tartışma-masası sohbeti | devam | 2026-11-28 | bulutsuz; eda/trace-power/reproduce.sh ile, çıktı docs/benchmarks; enerji hedefi 7,5 nJ yolu |
| ASAP7-1b madenci ayrıntılı kablolama (asap7 TC) | asap7 sohbeti | sırada, Hetzner token bekliyor | 2026-11-28 | config eda/asap7/miner_rps2, `CORNER=TC bash eda/asap7/run.sh miner_rps2` (≥16 GB RAM); Hetzner sunucusu açık olan sohbet sırası gelince bunu da çalıştırabilir; sonuç docs/benchmarks/2026-11-28-asap7-miner-rps2.md güncellenir |
