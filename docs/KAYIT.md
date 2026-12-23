# İş kaydı (çakışma önleme)

Birden fazla sohbet/hesap ve gece döngüsü aynı repoda çalışıyor. Bir işe başlamadan ÖNCE buraya tek satır yaz,
bitince durumunu güncelle. Satırı "devam" olan bir işi başka sohbet almaz. (Kurucu kuralı, 2026-11-28.)

Biçim: `kod | sohbet | durum | başlangıç | not`

| Kod | Sohbet | Durum | Başlangıç | Not |
|---|---|---|---|---|
| EXP-JC1b | gece döngüsü / ana çip sohbeti | sırada | 2026-11-28 | HANDOFF 7. bölüm |
| EXP-AB1 PNR = ARGE-M6: AsicBoost N=4 RPS=2 sky130 PNR (9 ns, RPS=2 ile aynı hedef) + izli güç | ana çip sohbeti → 2026-11-30 Hetzner sohbeti | denetimde: PNR:sky130 util 30, izli 6,84 nJ/hash (RPS=2'ye göre −%13,8), hücre alanı yoğunluğu 31,3 MH/s/mm² (+%9,8), çekirdek alanı yoğunluğu −%16 (util 30/40), kapı 1144/1144; 1. deneme util 40 sıkıştı, durduruldu (≈ 2,2 €), 2. deneme ≈ 2,3 € | 2026-11-28 | yalnız eda/pnr/miner_ab_n4_t9, eda/trace-power, eda/exp-ab1-tp, eda/pnr/cloud_pnr_http.sh, eda/cloud/hetzner.py + docs |
| ARGE-M1 ölçüm sözleşmesi (ADR-009) | tartışma-masası sohbeti | bitti | 2026-11-28 | Ar-Ge masası #1 kararı |
| ARGE-M2 izli güç akışı (VCD) SYNTH | tartışma-masası sohbeti | bitti | 2026-11-28 | docs/benchmarks/2026-11-28-arge-m2-traced-power.md |
| ARGE-M3 izli güç PNR (RPS=2 eşit sıkılık) | tartışma-masası sohbeti | bitti | 2026-11-28 | config eda/pnr/miner_rps2_t9 (9,0 ns); cloud_pnr.sh artık 6_final.v/.spef saklıyor; Hetzner token bu sohbette verilmeli |
| ASAP7-1 7 nm sanal düğüm akışı | asap7 sohbeti | tamam (madenci: global route; ayrıntılı route 8 GB bellekte kaldı → Hetzner) | 2026-11-28 | yalnız yeni klasör eda/asap7/ + docs; sky130 dosyalarına ve sıradaki işlere dokunmaz |
| ASAP7-2 madenci ayrıntılı kablolama (GitHub Actions 16 GB) | asap7 sohbeti | bitti, BAŞARISIZ (detailed route bellek 7,46 GB, make 247; iş "success" gösterdi) | 2026-11-28 | sonuç ASAP7-1b ile alındı; dal asap7-route birleştirilmedi |
| EXP-DA1 Intel tur yeniden zamanlama (US10755242) | EXP-DA1 sohbeti | bitti (tutulmadı, sınırda) | 2026-11-28 | yalnız rtl/sha256d_miner_da.sv, eda/exp-da1/, test seçeneği --design da; diğer işlere dokunmaz |
| EXP-DA1b izli güç (DA=0/1/3, RPS=2, SYNTH) | EXP-DA1 sohbeti | bitti (RED: enerji +%7,6/+%10,2) | 2026-11-28 | bulutsuz; ARGE-M2 akışını yalnız kullanır (eda/trace-power dosyalarını değiştirmez), çıktılar eda/exp-da1/trace/ |
| EXP-AB1-TP AsicBoost izli güç (RPS=2 N=4, SYNTH) | EXP-DA1 sohbeti | bitti (N=2 -%10,4 ölçüldü; N=4 türetildi) | 2026-11-28 | bulutsuz; yalnız yeni klasör eda/exp-ab1-tp/; eda/trace-power ve AB1 PNR işine dokunmaz |
| ARGE-M4 RPS=3/4 izli güç (SYNTH) | tartışma-masası sohbeti | bitti (RPS=3 3,07 / RPS=4 2,73 nJ) | 2026-11-28 | bulutsuz; eda/trace-power/reproduce.sh ile, çıktı docs/benchmarks; enerji hedefi 7,5 nJ yolu |
| ASAP7-1b madenci ayrıntılı kablolama (asap7 TC) | asap7 sohbeti | tamam (Hetzner cpx62, 47 dk, sunucu silindi; route tepe bellek ≈19,7 GiB) | 2026-11-28 | docs/benchmarks/2026-11-28-asap7-miner-rps2.md, eda/asap7/results/miner_rps2_TC_full/ |
| ASAP7-3 asap7 tam PNR: RPS=1 ve AsicBoost RPS=2 N=4 | asap7 sohbeti → 2026-11-30 Hetzner sohbeti | bitti (PR #27, denetim onaylandı): AsicBoost N=4 PNR:asap7 (0 DRC, 0 anten, LEC özdeş; 0,197 nJ/hash akış gücü, 15,22 GH/s/mm²; RPS=2 u20'ye göre enerji −%12,8, yoğunluk +%8,8). Rapor docs/benchmarks/2026-11-28-asap7-rps1-ab.md; Hetzner: cpx62 178409799 ≈8 sa 18 dk ≈1,7 € (1. deneme + boşta), ccx33 178437062 ≈5 sa 50 dk ≈1,3 €; iki sunucu da silindi | 2026-11-28 | yalnız eda/asap7/miner_rps1, eda/asap7/miner_ab_n4 + docs; Hetzner ccx43 + ccx53 (kendi sunucuları, iş bitince silinir); sky130 EXP-AB1 PNR işine dokunmaz |
| EXP-ER1 erken eleme RTL + formal kanıt (ADR-007) | erken-eleme sohbeti | bitti (formal kanıt ONAYLANDI; RTL zaten vardı) | 2026-11-28 | bulutsuz; yalnız formal/er1/ + docs; RTL değişmedi; docs/benchmarks/2026-11-28-exp-er1-early-reject-formal.md |
| CI-DK1 GitHub dakika tasarrufu (ci.yml + CLAUDE.md hesaplama kuralı) | dakika sohbeti | bitti | 2026-11-28 | yalnız .github/workflows/ci.yml, CLAUDE.md, docs/KAYIT.md; ağır işler artık Hetzner'de |
| ARGE-M5 RPS=4 eşit sıkılık PNR (18 ns) + izli güç | tartışma-masası sohbeti → 2026-11-30 Hetzner sohbeti | bitti (izli 5,98 nJ/hash PNR:sky130, yoğunluk 18,2 MH/s/mm²; denetim: düzeltmelerle onay) | 2026-11-28 | docs/benchmarks/2026-12-01-arge-m5-rps4-equal-tightness-pnr.md; Hetzner ccx33 ≈4 sa 50 dk ≈1,1 €, sunucu silindi |
| EXP-JC1b jc'siz hk_fix (HKFIX=0), ABC buffer'sız gecikme kıyası | gece Ar-Ge döngüsü 2026-11-29 | bitti (aday, tutulmadı: gecikme eşit, alan -%1,02) | 2026-11-29 | yalnız rtl/sha256d_miner_jc.sv (HKFIX parametresi, varsayılan 1 = JC1), test seçeneği, eda/exp-jc1b/; bulutsuz |
| EQ-1 Madenci aşamalarının biçimsel eşdeğerliği (175 aşama, FIPS referansı) | 2026-11-30 Hetzner sohbeti | bitti (175/175 ispat, 6 mutant beklendiği gibi, hashlib çapası; denetim onaylı) | 2026-12-01 | yalnız formal/eq1 + docs |
| VDD-1 Voltaj taraması (ss_n40C 1,28–1,76 V, RPS=4 izli + RPS=2) + LATCH-1 kütüphane analizi | 2026-11-30 Hetzner sohbeti | bitti, denetim onaylı (izli: RPS=4 −%52,9, RPS=2 −%54,3; latch beklemede) | 2026-12-01 | yalnız eda/vdd + docs; bulut yok |
| DSE-1 + UTIL-1 Madenci ailesi motor taraması + AsicBoost yoğunluk sınırı | 2026-11-30 Hetzner sohbeti | bitti, denetlendi 2026-12-16 (onay, düzeltmeli): AB N=4 RPS=6 2,09 nJ SYNTH; util 30 temiz / 33 kaydı yok / 36 taşma 2.896 | 2026-12-01 | chip-design-engine + eda/cloud + docs |
| CLOSE-SHA SHA-256d kapanışı (Aşama 0 kapı raporu, ADR-011) | değerlendirme sohbeti 2026-12-23 | bitti (kurucu kararı; yeni ölçüm yok, açık işler ADR-011'de) | 2026-12-23 | yalnız docs/decisions/ADR-011, HANDOFF.md, docs/KAYIT.md |
