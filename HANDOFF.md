# SAVRAN VIRTUAL CHIP — DEVAM DOSYASI (HANDOFF)

> Bu dosya, çalışma başka bir Claude hesabından veya yeni bir oturumdan devam ettiğinde
> kaldığı yeri bulmak içindir. Her çalışma oturumunun sonunda güncellenir.
> Yeni oturum: önce bu dosyayı, sonra `CLAUDE.md` dosyasını oku, sonra "SIRADAKİ ADIM" bölümünden devam et.

Kural güncellemesi (2026-12-22): `CLAUDE.md` içindeki uzun protokol kısaltıldı, iş kapsamı ve test kuralları eklendi; koda dokunulmadı.

Son güncelleme: 2026-12-23 akşam (motor v2 kuruldu, GitHub'da günlük koşu; sunucu açılmadı, açık sunucu yok).

## MOTOR v2: KENDİ MİMARİSİNİ ÜRETEN ARAMA (2026-12-23) — önce bunu oku
- Kurucu: "Yeni mimarileri kendisi üretsin, sürekli kendi araştırsın; başarı ölçütü piyasayla yarış olsun." Yarış
  alanını kurucu söylemedi; Claude ML-KEM ileri NTT'yi seçti (ADR-010'daki sıradaki hedef) ve kurucuya söyledi.
- Karar kaydı: `docs/decisions/ADR-012-engine-v2-market-race.md`. Denetim: `docs/audits/2026-12-23-ENGINE-V2.md`
  (değişikliklerle onay; 4 zorunlu düzeltme yapıldı). Kod: `chip-design-engine/v2/` (README orada).
- Döngüde dil modeli YOK (kurucunun şartı: Claude kullanımı harcanmayacak). Motor genomu üretir, statik denetler,
  Verilog üretir, Icarus ile FIPS 203'e karşı dener, Yosys ile maliyetler, piyasa tablosuyla karşılaştırır, öğrenir.
- **Sürekli koşu (kurucu kararı, karar kartı 2026-12-23):** `.github/workflows/engine-search.yml`, her gün 01:17 UTC,
  5 saat. Elle başlatma: GitHub > Actions > engine-v2-search > Run workflow. Hafıza `engine-memory` dalında
  (`chip-design-engine/v2/memory/REPORT.md` canlı sonuç; her koşunun özet sayfası da raporu gösterir). `main`'deki
  `memory/` yalnız ilk yerel koşunun tohumu. CLAUDE.md'de tek onaylı ağır GitHub işi budur. Ücretli sunucu yok.
- Sınırlar: GitHub, açık depoda 60 gün etkinlik olmazsa zamanlı iş akışını kapatır (Actions sekmesinden tek dokunuşla
  açılır). Hafıza ~100.000 kayıtta sıkıştırma ister. pmc.ncbi.nlm.nih.gov bu ortamdan erişilemiyor: piyasa satırları
  birincil makalelerle yeniden karşılaştırılmadı.
- İlk sonuç (yerel koşu, 158 kayıt): en iyi tasarım LUT×çevrimde piyasa liderinin (Itabashi 2022) **1,284 katı**,
  3 DSP'ye karşı 1. M1 kapısı geçilmedi. SIM + SYNTH:xc7-yosys, aynı koşul değil, sınıf C.
- SIRADAKİ (motorun yeteneği büyütülecek; her biri yeni gen/operatör):
  1. Sabit çarpanları kaydır-topla ile yapan gen (DSP 3 → 1 hedefi; liderin farkı burada).
  2. Paylaşılan adres sayaçları / daha ucuz kontrol (LUT'ların çoğu kontrol ve adreste, indirgeyici ~16 LUT).
  3. Ters NTT üretimi (M2 kapısı: rakipler ileri+ters yapıyor).
  4. Radix-4 / birleşik katmanlar, katmanlar arası tembel indirgeme, akışlı (SDF/MDC) boru hattı mimarileri.
  5. Aynı koşul (M3): rakip açık RTL'si varsa aynı akıştan geçir; FPGA P&R ve fmax.
  6. Önerilen küçük işler: liberty dosyasını sabit commit adresine bağla, testbench'e "done'dan sonra yazma yok"
     kontrolü, BRAM18 eşdeğeri ve DSP'yi sayan ölçüt, Itabashi birincil makalesini yeniden oku.

## SHA-256d KAPANDI (2026-12-23, kurucu kararı) — önce bunu oku
- Kurucu: "256'yı kapat. Yeni mimarileri kendisi üretecek hale getirelim, sürekli kendi araştırsın. Başarı ölçütü bizim
  bulduğumuz şey olmamalı, piyasayla yarış olmalı."
- Kapanış raporu ve açık işler: `docs/decisions/ADR-011-sha256d-closure.md`. Aşama 0 ölçütlerinden 1 ve 4 tamam, 2 ve 5
  kısmen, 3 (sign-off temiz çekirdek) yapılmadı; açık işler orada yazılı, yalnız kurucu kararıyla yeniden açılır.
- Son çekirdek: AsicBoost N=4 RPS=4, 5,27 nJ/hash (PNR:sky130, izli). Kod, testler, ispatlar silinmedi; CI aynen çalışıyor.
- Yeni SHA-256d deneyi, PNR veya sunucu açılmaz. SHA-256d verisi motorun ilk karşılaştırma setidir.
- SIRADAKİ İŞ: kendi kendine mimari üreten keşif motoru (ayrı iş parçacığında yürüyor). Aşağıdaki eski "SIRADAKİ"
  listelerindeki SHA-256d maddeleri bu kararla kapandı.

> **DEPO AÇIK (public) KALACAK — kurucu kararı 2026-12-01.** (2026-11-28'de Actions dakikası için açılmıştı; "1 Aralık'ta gizli yap" notu bu kararla İPTAL.)
> Açık depo olduğu için hiçbir anahtar, token ya da şifre dosyaya, commit'e veya loga ASLA yazılmaz (Hetzner token yalnız ortam değişkeni `HCLOUD_TOKEN`). Deploy key YÖNTEMİ BIRAKILDI (2026-12-01): sunucuya hiçbir kimlik bilgisi
> gitmez; açık repo HTTPS ile klonlanır, sonuçlar sunucudan HTTP (port 80, `/pub`) ile indirilip Claude tarafından commit'lenir.
> `eda/cloud/hetzner.py`, kimlik bilgisi taşıyan (`__DEPLOY_KEY__`) şablonları reddeder.


---


## YENİ HESAP İÇİN BAŞLANGIÇ (2026-12-03) — önce bunu oku
**Durum:** Hiç Hetzner sunucusu açık değil (son silme 2026-12-02 12:46, API'den doğrulandı). Zamanlı kontrol yok.
**Kurucu kararları (2026-12-02):**
- Hetzner ölçümleri DURDURULDU (haftalık Claude kullanım kotası). Kurucu açıkça izin vermeden yeni sunucu açılmaz.
- Kota azken sunucu açık bırakılmaz: kota bitince sunucuyu silecek kimse kalmaz, fatura işler.
- Günlük harcama sınırı 20 € (2026-12-01); bütçe sıfırdan başlar; ücretli donanım/hizmet yalnız kurucu onayıyla (ADR-010).
- Bildirimler ve adım açıklamaları Türkçe.

**Bu sohbette biten işler (hepsi main'de, denetlendi):**
- ARGE-M5, ASAP7-3, EQ-1 (175 aşamanın biçimsel ispatı), VDD-1 (voltaj taraması), CI-AB.
- Teknik denetim + envanter + yol haritası + ADR-010 (motor önce; ML-KEM-768 ilk ticari hedef).
- ARGE-M6: AsicBoost N=4 RPS=2, 6,84 nJ/hash.
- ARGE-M7: AsicBoost N=4 RPS=4, **5,27 nJ/hash** (PNR:sky130, izli, tt 1,80 V'ta en düşük; ARGE-M5 kıyası ADR-009 ±%5 dışı, gösterge).

**PR #37 (dal `dse-util`) 2026-12-16'da denetlenip birleştirildi:** DSE-1 motoru + sonuçları + UTIL-1, rapor
`docs/benchmarks/2026-12-02-dse1-util1-results.md` — denetim: `docs/audits/2026-12-16-DSE-1-UTIL-1.md`.

**Önemli bulgular (sıradaki işlerin girdisi):**
- AsicBoost kazancı RPS arttıkça azalıyor (−%19 → −%12, SYNTH).
- AsicBoost N=4 RPS=6 = 2,09 nJ (SYNTH): en iyi aday.
- Voltaj 1,76→1,28 V (ss_n40C) −%53 enerji ama yoğunluk ÷4,8.
- AsicBoost sky130'da util %30 kayıtla temiz (%36'da kaba yönlendirme taşması 2.896); %33 ölçümünün kaydı yok (denetim 2026-12-16).

**Ortam dersleri:**
- Yerel çalışma ortamı sık yeniden başlıyor; uzun işler yerelde bitmez.
- Arka plan izleyicileri ölür; dockerd ve swap yeniden açılmalı.
- Sunucu şablonları ara sonuçları `/pub/partial.tar.gz` ile yayınlar.
- Yeni bulut imajında `build-essential` gerekir (Verilator için).
- AsicBoost gibi kablo yoğun tasarımda önce `make grt` taşmasına bakılır (UTIL-1).

**SIRADAKİ (öncelik sırası, Hetzner gerektirmeyenler önce):**
1. ✓ DSE-1/UTIL-1 denetlendi, düzeltildi, birleştirildi (2026-12-16, `docs/audits/2026-12-16-DSE-1-UTIL-1.md`).
2. Motor iyileştirmesi (yerel, ücretsiz):
   - `dse_miner.py` design_memory'deki ölçülmüş noktaları yeniden ölçmesin (önbellek);
   - sıkışıklık filtresi (make grt taşması) motora girsin;
   - yol haritası §3 motor ölçütleri (üretim payı, hipervolüm, vekil model hatası) SHA-256d verisiyle hesaplansın.
3. Aralık sonu Aşama 0 kapanışı (yol haritası §4): üretim kontrollerinden temiz "son çekirdek" adayı AsicBoost N=4 + RPS=4
   veya RPS=6, util ≤ %30 (%33 kaydı yok; önce `make grt` ile yeniden ölç). Hetzner gerektirir → kurucu onayı.
4. Ocak: motorun iş yükü sözleşmesi + Keccak üreteci (ML-KEM-768 hazırlığı).

## ANA YÖN (kurucu kararı 2026-12-01, her sohbet/hesap) — önce bunu oku
`docs/decisions/ADR-010-engine-first-pqc.md` + `docs/plans/2026-12-01-master-roadmap.md`:
tasarım keşif motoru projenin ana teknolojisi; SHA-256d (31 Aralık 2026'ya kadar kapanır) ve ML-KEM-768 (ilk ticari
hedef) motorun doğrulama iş yükleri. Başlangıç bütçesi SIFIR: kurucunun açık onayı olmadan ücretli donanım, silikon,
hizmet alınmaz (Hetzner mevcut kalıcı onay + günlük sınırla). Yeni iş yüküne atlama yok; her aşama devam/düzelt/durdur
kararıyla biter. Tarihler hedeftir, garanti değil; rekabet ancak ölçülmüş aynı-koşul karşılaştırma + müşteri
doğrulamasıyla ilan edilir.

## Bulut sunucusu durumu
**Kurucu kuralı (2026-12-01, her sohbet/hesap):** sunucu iş bitmeden ve sonuçlar indirilmeden kapatılmaz; süre sınırı YOK.
Aynı anda en fazla 3 sunucu (`hetzner.py` MAX_SERVERS = 3). Sunucu yalnız (a) iş bitti ve sonuçlar repoda, ya da (b) iş kesin
hata verdi ve yeniden denemenin anlamı yok ise silinir; silme API'den doğrulanır. Toplam harcama günlük ≤ 10 €. Madencilik yasak.
Sunucu açılınca, kapanınca ve iş bitince kurucuya kısa Türkçe durum yazılır.
Hesap kotası (2026-12-01): paylaşımlı çekirdek toplamı 16 (bir cpx62 hepsini kullanır); ayrılmış çekirdek sınırı tek ccx33'e
(8 çekirdek) izin veriyor, ccx43 reddedildi. Fiyatlar (hel1, KDV dahil, saat): cpx62 0,2083 €, ccx33 0,2219 €, cx53 0,0561 €.
Yöntem: `python3 eda/cloud/hetzner.py create --name <ad> --type ccx33 --template eda/pnr/cloud_pnr_http.sh --set REF=<dal>
--set CONFIG=<config> --set SWAP_GB=<n> --set TIMEOUT=0 --set TRACE=<ns|0> --set AB_N=<0|N>` (asap7: `eda/asap7/cloud_asap7.sh`).
İlerleme `http://<ip>/progress.txt`, bitince `DONE` (exit + sha256) ve `results.tar.gz`.

AÇIK SUNUCU YOK (2026-12-02 12:46 UTC'den beri).
Silinenler (2026-12-01/02; `hetzner.py delete` her silmeyi API'den doğruladı):
- 178609579 ccx33 DSE-1/UTIL-1: 05:37 → 09:41, ≈ 0,9 €
- 178640431 ccx33 DSE-1 izli güç (3 nokta): 09:44 → 12:46, ≈ 0,7 €
- 178575475 cpx62 ARGE-M7 2. deneme (util 30): 23:12 → 09:19, ≈ 2,1 €
- 178475080 ccx33 ARGE-M6 1. deneme (util 40, ayrıntılı yönlendirmede ilerlemedi, kurucu kararıyla durduruldu): 09:23 → 19:11, ≈ 2,2 €
- 178476943 cpx62 ARGE-M7 1. deneme (util 40, aynı nedenle durduruldu): 09:38 → 23:13, ≈ 2,8 €
- 178549826 ccx33 ARGE-M6 2. deneme (util 30, bitti, sonuçlar arge-m6 dalında): 19:11 → 05:26, ≈ 2,3 €
Ders: AsicBoost gibi kablo talebi yüksek tasarımlarda tam koşudan önce kaba yönlendirme taşmasına bakılır (UTIL-1);
yerel çalışma ortamı sık yeniden başladığı için uzun işler yerelde değil sunucuda koşturulur.
Silinenler (2026-11-30/12-01, toplam ≈ 4,7 €):
- 178410642 ccx33 ARGE-M5: 22:26 → 03:17, ≈ 4 sa 50 dk ≈ 1,1 €
- 178409799 cpx62 ASAP7-3 1. deneme + boşta bekleme: 22:17 → 06:36, ≈ 8 sa 18 dk ≈ 1,7 €
- 178437062 ccx33 ASAP7-3 2. deneme: 03:17 → 09:07, ≈ 5 sa 50 dk ≈ 1,3 €

## 1. Kurucunun istekleri (değişmez)

- (2026-11-27 21:38) ÖNCELİK: Şimdi madencilik YOK, tamamen çipe odaklan. Hedef: "dünyanın en gelişmiş çipi"
  (ölçüt: aynı süreçte J/TH ve TH/s/mm²'de en iyi). Gerçek ağ madencilik denemesi SONRA: kurucunun Windows 10 32-bit
  (2011) bilgisayarında tek dosya `savran-miner.exe` (kurulumsuz), önce testnet4, sonra Binance Pool. Hetzner'de
  madencilik YASAK (sözleşme), orada asla madencilik yapılmayacak.


- **Ana hedef:** Sanal donanımımızla tasarlanan çip, fiziksel çiplerden daha iyi performanslı bir sistem olsun ve **Bitcoin madenciliği yapsın**.
- **Yaklaşım:** Her zaman çözüm odaklı ve pozitif ol. "Olmaz" deyip durma; nasıl olacağını bul, ara adımları tasarla, dene, ölç.
- **Vizyon:** Proje yalnızca SHA-256 ASIC değil. Henüz tasarlanmamış işlemci mimarilerini keşfeden bir AI donanım araştırma platformu:
  1. SAVRAN Virtual Chip (farklı mimarileri sanalda kur, dene, karşılaştır)
  2. AI Chip Discovery Engine (AI yeni mimari önerir, tasarlar, test eder, geliştirir)
  3. Self-Evolving Hardware (sistem deney sonuçlarından öğrenip kendi mimarisini değiştirir)
- SHA-256d ilk kanıtlanabilir deneydir; nihai ürün değildir.
- Kurucu Android telefondan çalışır, yazılım bilgisi sınırlıdır. Claude işi yürütür, PR'ları kendisi birleştirir.
  Kurucunun yapması gerekenler tek tek, kopyala-yapıştır satırlarla verilir; manuel işler akşama toplanır.
- Uzun işlerde kısa ara bilgi verilir (kurucu takıldı sanmasın).
- Bütçe: başlangıçta 0 $; Claude Pro kullanılıyor, başka AI aboneliği yok.
- Dil: kurucuyla Türkçe konuşulur. Repo dosyaları İngilizce olabilir.

## 2. Mantığımız: "Sanal çip fiziksel çipi nasıl geçer ve madencilik yapar?"

Doğru teknik yol (pozitif ve dürüst):

| Aşama | Ne yapılır | Ne kanıtlar | Etiket |
| --- | --- | --- | --- |
| A | Sanalda en iyi SHA-256d mimarisini AI ile keşfet (RTL + sentez) | Tasarım kalitesi | SIM, SYNTH, PNR |
| B | Aynı SVIR'den yazılım backend'i: optimize C++ miner (SIMD/SHA-NI, sonra GPU) | Gerçek hash üretimi | ölçülen makine adıyla |
| C | Miner'ı yetkili uzak sunucuda Stratum ile pool'a bağla, kabul edilmiş share al | Gerçek madencilik akışı | gerçek ölçüm |
| D | En iyi RTL'yi bulut FPGA'da çalıştır | Fiziksel donanım hızı | FPGA |
| E | AI'nin keşfettiği tasarımı silikona taşı (Tiny Tapeout → MPW → tam ASIC) | **Sanalda tasarlanan çipin fiziksel rakipleri geçmesi** | SILICON |

- "Fiziksel çipleri geçmek" = **sanalda AI ile tasarlanıp üretilen çipin**, mevcut ASIC'lerden daha iyi J/TH ve TH/s vermesi.
  Yazılım simülasyonu kendisini çalıştıran makineden hızlı olamaz; bu yüzden üstünlük tasarımda kazanılır, üretimde kanıtlanır.
- Uzaktan madencilik (aşama C), kullanıcının donanım sahibi olmadığı bir modeldir: hash'i uzak sunucunun fiziksel işlemcisi hesaplar.
  Doğru ifade: "SAVRAN, kullanıcının fiziksel donanım sahibi olmadığı uzaktan hesaplama altyapısında çalışan, sanal çip tasarımından türetilmiş bir Bitcoin madencilik motoru sunar."
  Kullanılmayacak ifadeler: "fiziksel donanımsız madencilik", "sıfır enerji", "sanal işlemci gerçek hash üretiyor".
- Aşama C ekonomik olarak gelir değil, kanıt deneyidir (CPU/GPU, ASIC'ten binlerce–milyonlarca kat yavaş). Kârlılık iddiası yapılmaz.
- **GitHub Actions'ta madencilik YASAK** (kullanım şartları). Google Cloud yazılı onay ister. Önce regtest/testnet.

## 3. Kanıt kuralları

- Sonuç etiketleri: `FUNCTIONAL` (doğruluk) → `SIM` → `SYNTH:<pdk>` → `PNR:<pdk>` → `FPGA` → `SILICON`. Birbirinin yerine kullanılmaz.
- Her RTL önce referans modelle bit bit eşleşmeli.
- İş atlatan her optimizasyon (erken eleme, ön hesap) kanıtlanmalı.
- Hiçbir ajan kendi işini onaylamaz; `independent-auditor` denetler.

## 4. Teknik doğrular (dış AI'ların hatalarına karşı kayıt)

- Nonce: 80 baytlık başlığın 76–79. baytları = **birinci** SHA-256'nın ikinci bloğunun W3 kelimesi.
- Midstate ile nonce başına 2 sıkıştırma. İlk 3 round (W0–W2) önceden hesaplanır → **61 round** yeniden hesaplanır.
  W16 ve W17 de nonce'tan bağımsızdır (mesaj kelimesi tasarrufu; round sayısını 59'a düşürmez).
- Erken eleme: yalnız hedef < 2^224 iken; `e60 + 0x5BE0CD19 != 0` ise reddet; geçenler tam 256-bit `hash <= target` kontrolünden geçer.
  Yalnız son 3 round atlanır (3/128 ≈ %2,3, analitik). Durum: RTL'de var (v1/AB/JC), FORMAL KANITLANDI 2026-11-28 (EXP-ER1, formal/er1/run.sh, yerel; araçlar: yosys 0.33 + sby yosys-0.33 etiketi + z3). Açık: nonce ön hesap terimleri (W16, W17, w18, hkw3) eşdeğerliği; miner_da kapsam dışı. (ADR-007)
- "1,86" sabiti DOĞRULANDI: Courtois/Grajek/Naik arXiv:1310.7935 (özet: maliyet en fazla 1,86 olarak tahmin edilen bir sabite bağlı). Agentic Architect / HORIZON / EvolVE DOĞRULANDI (2026-11-28, Perplexity + Claude arama, arXiv sayfaları): arXiv:2604.25083 (Kypriotis/Blasberg/Moiras/Skarlatos, mimari DSE ajanı), arXiv:2606.28279 (HORIZON, NVIDIA: Yu/Deng/Pinckney/Khailany, RTL'yi git worktree'de evrimleştiren ajan), arXiv:2601.18067 (EvolVE, Hsin ve ark., LLM Verilog evrimsel arama; MCTS doğruluk, Idea-Guided Refinement optimizasyon için güçlü). Bizim motor için öncül çalışma; 'ilk' iddiası yapılmaz. Kaynak listesi: docs/research/2026-11-27-prior-art-and-pnr-infra.md

## 5. Yapılanlar

| Tarih | İş | Sonuç |
| --- | --- | --- |
| 2026-11-28 | EXP-ER1 erken eleme formal kanıtı (ADR-007) | SymbiYosys: valid_share → !rejected, tüm girdiler, FIPS referanslı; 6 mutant yakalandı; denetçi ONAYLADI. RTL zaten vardı, değişmedi |
| 2026-11-27 | Araştırma raporu (Claude Docs: "SAVRAN VIRTUAL CHIP — Ar-Ge Araştırma Raporu ve Mimari Plan") | https://claude.ai/artifact/4rXcqXUg44qFCwhGrp11dY |
| 2026-11-27 | Özel repo `ramazannsavrann-jpg/savran-virtual-chip`, CI (push + workflow_dispatch) | CI yeşil |
| 2026-11-27 | SHA-256/SHA-256d referans modeli (`sha256-virtual-asic/golden/`) | Genesis blok hash'i doğru; 9 test |
| 2026-11-27 | Erken eleme kanıtı (ADR-007), platform yapısı + SVIR + kademe (ADR-008) | Kayıtlı |
| 2026-11-27 | SVIR v0 şeması + araçlar (`svir/`) | Doğrulama + varyant üretimi, 3 test |
| 2026-11-27 | Parametrik SHA-256 RTL çekirdeği (UNROLL 1–64), Verilator + Yosys uyumlu | 5 varyant × 200 vektör: FUNCTIONAL |
| 2026-11-27 | RTL döngü sayıları | UNROLL 1/2/4/8/16 → 65/33/17/9/5 saat (SIM) |
| 2026-11-27 | Yosys generic sentez | 5.986 / 7.976 / 11.691 / 19.513 / 35.239 hücre (SYNTH:generic, yalnız göreli) |
| 2026-11-27 | 9 ajan + 11 skill (`.claude/`) | Kuruldu |
| 2026-11-27 | EXP-0004 pipeline'lı çekirdek (kısmi) | 7 varyant FUNCTIONAL; STAGES=32 → 87,3 M sıkıştırma/s/mm² (SYNTH:sky130), iteratifin 2,2 katı |
| 2026-11-27 | Altyapı araştırması (`docs/research/2026-11-27-infrastructure-options.md`) | AWS F2 $1,98/saat, Tiny Tapeout tarihleri doğrulandı; XaxaMining testnet4 doğrulanamadı |
| 2026-11-27 | EXP-0003 regtest uçtan uca madencilik (`remote-mining/`) | 5 share kabul, Bitcoin Core 5 bloğu zincire ekledi, coinbase bizim adrese ödedi |
| 2026-11-27 | EXP-0002 C++ yazılım backend'i (`software-backend/`) | Scalar + SHA-NI FUNCTIONAL; 2 vCPU Xeon'da 15,96 MH/s (ölçüm) |
| 2026-11-28 | EXP-AB1-TP AsicBoost izli güç | N=2 enerji/hash -%10,4 ölçüldü, N=4 ≈ -%15,6 türetildi (SYNTH:sky130) |
| 2026-11-28 | EXP-DA1 tur yeniden zamanlama (US10755242) | FUNCTIONAL; RPS=2 DA=3 yoğunluk +%8,4 (gürültüyle +%2…+%8) ama izli enerji +%7,6 (SYNTH:sky130) → RED |
| 2026-11-28 | EXP-AB1 adım 2: AsicBoost N-şerit çekirdek | FUNCTIONAL; RPS=2 N=4 +%16,4 yoğunluk (SYNTH:sky130), kabul |
| 2026-11-28 | EXP-AB1 adım 1: W zinciri ablasyonu | Alan payı %22,1 / %18,6; N=4 tahmini +%19,9 / +%16,2 (SYNTH:sky130) |
| 2026-11-28 | EXP-0012 RPS=2 PNR (Hetzner hel1, 1 s 28 dk) | Hash başına enerji -%27, yoğunluk -%23 (PNR:sky130), kabul geçici |
| 2026-11-28 | RPS=4 simülasyon testi + EXP-0012 RPS=2 PNR planı | RPS=4 FUNCTIONAL; plan + config hazır |
| 2026-11-27 | EXP-0001 sky130 sentezi | En iyi alan verimi UNROLL=2: ~40 M sıkıştırma/s/mm² (SYNTH:sky130); pipeline'sız açma verimi düşürüyor |

## 6. Ekip

Ajanlar (`.claude/agents/`): chief-architect, hardware-researcher, chip-microarchitect, rtl-designer,
formal-verification-engineer, eda-physical-engineer, design-space-explorer, compiler-runtime-engineer, independent-auditor.
İleride eklenecek: mining-protocol-engineer, distributed-compute-engineer (Stratum ve uzak sunucu işi başlayınca).

Skill'ler (`.claude/skills/`): chip-architecture, systemverilog-rtl, hardware-verification, sha256-asic-design,
eda-synthesis-flow, design-space-exploration, virtual-hardware-simulation, compiler-llvm-mlir,
native-miner-development, hardware-benchmarking, hardware-security-audit.

## 7. Onaylanan sıra ve SIRADAKİ ADIM

1. ~~9 ajan + birleştirilmiş skill'ler~~ (tamam)
2. ~~sky130 sentezi~~ (tamam, EXP-0001, `docs/benchmarks/2026-11-27-sha256-core-sky130.md`)
3. ~~C++ SHA-256d motoru~~ (tamam, EXP-0002: 2 vCPU SHA-NI ile 15,96 MH/s ölçüldü)
4. ~~Stratum V1 istemcisi + test havuzu, Bitcoin Core regtest~~ (tamam, EXP-0003: 5/5 share kabul, 5 blok zincirde)
5. **EXP-0004: pipeline'lı SHA-256 çekirdeği**  ← DEVAM EDİYOR
   - Yapıldı: `rtl/sha256_pipe.sv` (STAGES 1–64), 7 varyant FUNCTIONAL, CI testi `tests/run_pipe_tests.py`
   - sky130: STAGES=64 → 83,7 M; STAGES=32 → **87,3 M** (en iyi), STAGES=16 → 57,8 M, STAGES=8 → 35,2 M. Sentez tamam.
   - Motor çalıştı: 12 denemede en iyiyi kendisi buldu (pipe STAGES=32, 87,3 M/mm²). SIRADAKİ: ARAMA UZAYINI GENİŞLET (karışık aşama: aşama başına farklı round sayısı, carry-save toplayıcı, sabit-K ön hesap)

   - Sonra: ilk otomatik arama döngüsü `chip-design-engine/` (Optuna; uzay: mimari × UNROLL/STAGES × çekirdek sayısı;
     kademe: analitik model → Verilator FUNCTIONAL → sky130 sentezi; her deneme design memory'ye JSONL)
   - YENİ YAPI (2026-11-27 14:30): `rtl/sha256_pipe_pc.sv` = h+K+W ön hesaplamalı pipeline (kritik yoldan bir toplama çıkar), STAGES 8/16/32/64 FUNCTIONAL (gecikme STAGES+1). sky130 sentezi: `python3 sha256-virtual-asic/synth/run_synth_sky130.py --design pipe_pc --unroll 32` (sonuç runs/synth_sky130_pipe_pc.json). SONUÇ (SYNTH:sky130): pc STAGES=64 → 103,8 M/mm² (+%24 aynı STAGES'e göre, şu an EN İYİ), STAGES=32 → 90,5 M (+%3,7, ABC gürültüsü içinde), STAGES=16 → 58,3 M. Claude elle yazdı (motor üretmedi). DENETİM: değişiklik gerekli (docs/audits/2026-11-27-EXP-0005.md). YAPILDI: pc test + CI, etiketler, ifade, motor uzayına pipe_pc. YAPILDI (EXP-0005b): -D taraması 3000/5000/8000/12000, tek netlist + FF payı 450 ps: S64'te en iyi -D: pc 88,7 M vs pipe 71,5 M. Denetçi (2. inceleme): kazanç ARALIK olarak +%13–24 (SYNTH:sky130); hâlâ değişiklik gerekli. YAPILDI (EXP-0005c): aynı akışta en iyi noktalar pc 88,7 M (S64) vs pipe 71,5 M (S64); S32'de de pc önde (66,2 vs 62,9). Red koşulu oluşmadı; denetçinin 4 maddesi karşılandı. AÇIK: denetçi son onayı, OpenROAD PNR. EXP-0007 SAVRAN Miner Core v1 (`rtl/sha256d_miner.sv`): her saat 1 nonce çift SHA-256, FUNCTIONAL (1.375 çıktı + genesis nonce), 60,7 M hash/s/mm², 220,7 MHz, 3,64 mm² (SYNTH:sky130) = genel pipeline'ın 2 katına göre +%37. DENETİM (docs/audits/2026-11-27-EXP-0007.md): değişiklik gerekli → düzeltildi: B1 ilk nonce atlanması (test: kazanan nonce = nonce_start), B2 iş değiştirme protokolü (yalnız run=0 iken), B3 ADR-007 eki (hedef < 2^224 kısıtı, formal ispat ertelendi), II=1 + nonce taşması testi, ifade/öncül çalışma. Denetçiye son onay için tekrar sunulmadı. EXP-0008 İLK PNR (OpenROAD Docker, 4 aşamalı dilim): pc turu 173,3 MHz vs normal 142,9 MHz (+%21), alan başına +%10,8, ama döngü başına enerji +%8,6 DAHA FAZLA (PNR:sky130; önceki '-%10' hatalı hesaptı, denetçi düzeltti). EXP-0007 denetçi tarafından ONAYLANDI (SYNTH/SIM sonucu olarak); iş protokolü ve run aç/kapa testleri de repo testine eklendi (CI). Docker: `dockerd &` sonra `docker run --rm -v /home/claude/pnr:/work openroad/orfs:latest bash /work/run.sh` (eda/pnr/ içindeki config'ler). EXP-0006 (CSA ifade birleştirme) denendi: 82,4 M < 88,7 M → RED, design memory'ye yazıldı. SIRADAKİ TASARIM İŞİ: (a) açık Sklansky/Kogge-Stone prefix toplayıcı modülü yalnız kritik yoldaki son toplamada, (b) e-yolu ile a-yolunu ayrı kayıtçılara bölen yarım-tur pipeline (aşama başına 0,5 tur), (c) OpenROAD PNR; sonra bir OpenROAD PNR (OpenROAD-flow-scripts Docker veya apt), sonra toplayıcı mutasyonları.
   - LİTERATÜR TARAMASI BİTTİ (2026-11-27 21:55): `docs/research/2026-11-27-sha256d-asic-literature.md`.
     YENİ SIRA (önce güç tabanı, sonra deneyler):
     0. ~~GÜÇ TABANI~~ YAPILDI (EXP-0009, docs/benchmarks/2026-11-27-miner-power-baseline.md, vektörsüz SYNTH:sky130): 0,75–1,18 W @200 MHz = ~3.700–5.900 J/TH; 78.595 flip-flop, gücün %76–92si FF+saat. EN BÜYÜK KALDIRAÇ: FF sayısını azaltmak (az aşama, AsicBoost, latch). Sırada: PNR gücüyle doğrula.
     0a. EXP-0010 TAM MADENCİ PNR BİTTİ (docs/benchmarks/2026-11-27-miner-core-v1-pnr.md, PNR:sky130): 147,4 MHz, 3,848 mm² hücre, 2,20 W, ≈11.000 J/TH, güç FF %42,8 + saat ağacı %28,3 = %71. 31 DRC ihlali kaldı. Sentez sayıları ~2× iyimser.
     0c. EXP-0011 SONUÇ (docs/benchmarks/2026-11-28-miner-rps-sweep.md, SYNTH:sky130): RPS=2 → yoğunluk -%17, hash başına enerji -%40; RPS=3 → -%33 / -%53; RPS=4 (henüz simüle edilmedi) → -%48 / -%60. SIRADAKİ: RPS=2'yi PNR ile doğrula, RPS=4 simülasyon testi.
     0d. (2026-11-28) RPS=4 SİMÜLASYON TESTİ GEÇTİ: FUNCTIONAL (1.830 çıktı, 0 hata, genesis nonce bulundu). RPS=2 ve RPS=4 testleri CI'da.
         RPS=2 PNR PLANI HAZIR: docs/plans/EXP-0012-rps2-pnr-plan.md, config eda/pnr/miner_rps2/ (VERILOG_TOP_PARAMS = RPS 2, saat 10 ns),
         cloud_pnr.sh artık __CONFIG__ / __NICK__ yer tutucularıyla. Maliyet: CPX62 $0,2452/saat → ≈ $0,50 (en kötü 6 saat ≈ $1,47).
     0e. EXP-0012 RPS=2 PNR BİTTİ (docs/benchmarks/2026-11-28-miner-rps2-pnr.md, PNR:sky130): 82,2 MHz, 2,774 mm², 0,803 W @10 ns,
         hash başına enerji 8,03 nJ vs RPS=1 11,0 nJ = -%27 (oran 0,73 ≤ 0,75 → KABUL, GEÇİCİ), yoğunluk 29,6 M vs 38,3 M = -%23.
         Denetçi: saat hedefleri eşit sıkı değil (RPS=1 %74, RPS=2 %82) → kesin kabul için RPS=2'yi ~9,0 ns hedefle yeniden PNR et.
         Sentez -%40 demişti; PNR -%27. Kombinasyonel güç artık en büyük pay (%43). SIRADAKİ: eşit sıkılıkta tekrar (≈$0,42), sonra EXP-AB1/JC1.
     0b. EXP-0011 RPS taraması (aşama başına 2/3/4 tur, FF azaltma) ana oturumda başlatıldı (2026-11-27 23:20). RPS=3/4 sonucu bu dosyada yoksa yeniden çalıştır: `bash sha256-virtual-asic/synth/power/rps_sweep.sh "3 4" 5000` (her RPS ~20 dk, 2 CPU) ve abc_rps*.log'dan fmax al; sonra RPS=2'yi ORFS PNR ile doğrula (sentez ~2× iyimser). Gece döngüsü buna DOKUNMASIN. RPS=2 ilk sonuç: FF 78.595→39.747, alan 2,79→2,03 mm², döngü başına enerji -%39 (SYNTH:sky130, act 0,25).
     GECE DÖNGÜSÜ 2026-11-28: EXP-JC1 yapıldı (rtl/sha256d_miner_jc.sv, docs/benchmarks/2026-11-28-exp-jc1-job-constant-ffs.md,
       eda/exp-jc1/, denetim docs/audits/2026-11-28-EXP-JC1.md). FUNCTIONAL RPS 1–4; RPS=1: FF -%1,95, alan -%1,32 (SYNTH:sky130),
       AMA ABC buffer'sız gecikme +%11,3 (4.850 vs 4.359 ps, SYNTH:sky130 ABC map) → mevcut hali RED (hash/s/mm² ≈ -%9).
     GECE DÖNGÜSÜ 2026-11-29: EXP-JC1b yapıldı (HKFIX=0 parametresi rtl/sha256d_miner_jc.sv, docs/benchmarks/2026-11-29-exp-jc1b-no-hkfix.md,
       eda/exp-jc1b/, denetim docs/audits/2026-11-29-EXP-JC1b.md). FUNCTIONAL (8/8, HKFIX 0/1 × RPS 1–4). SYNTH:sky130 ön-buffer ABC:
       gecikme base ile BİREBİR eşit (4.358,62 ps; hipotez doğrulandı: JC1 yavaşlığı yalnız hk_fix'ten), FF -1.440 (-%1,83), alan -%1,02,
       hash/s/mm² +%1,03 (türetilmiş). Denetçi: marj ABC gürültüsünden küçük → ADAY (tutulmadı). Tutmak için: tamponlu zamanlama (PNR:sky130)
       + SymbiYosys eşdeğerlik. Küçük kazanç; büyük kaldıraçlar RPS / AsicBoost / latch.
     GECE DÖNGÜSÜNÜN SIRADAKİ İŞİ: EXP-LAT1 HAZIRLIK (bulutsuz): madde 3'teki iki ölçütlü kabul sözleşmesini yaz ve 4 aşamalı dilimde
       (eda/pnr dilim config'leri gibi) latch tabanlı pipeline RTL'i + altın model testi; sky130 sentez + ARGE-M2 izli güçle dilim kıyası
       (enerji/hash ve hash/s/mm², etiket SYNTH:sky130). Alternatif kısa iş (LAT1 bir gecede sığmazsa): JC1b için SymbiYosys eşdeğerlik ispatı.
     1. EXP-AB1 AsicBoost (arXiv:1604.00575, BIP 310): hash-1 W zinciri N versiyonla paylaşılır; hesap N=4 → %18,75. Önce ablasyon: W zincirinin alan payını ölç. Kabul: N=4'te ≥ +%10 hash/s/mm².
        ADIM 1 BİTTİ (2026-11-28, docs/benchmarks/2026-11-28-exp-ab1-wchain-ablation.md, SYNTH:sky130, denetlendi):
        W zinciri payı RPS=1 %22,1, RPS=2 %18,6 → tahmini N=4 kazancı +%19,9 / +%16,2 (hesaplanmış). Kabulü geçiyor (gerekli, yeterli değil).
        SIRADAKİ = ADIM 2: rtl/sha256d_miner_ab.sv #(N,RPS): tek paylaşılan hash-1 W zinciri (rtl/ablation/ha_wchain.sv mantığı), N durum şeridi,
        N hash-2; tüm şeritler için altın model testi; sentez N=1 (= miner olmalı), N=2, N=4.
        ADIM 2 BİTTİ (docs/benchmarks/2026-11-28-exp-ab1-asicboost-miner.md, denetlendi): rtl/sha256d_miner_ab.sv FUNCTIONAL (N=1/2/4, RPS=1/2, CI).
        SYNTH:sky130: RPS=2 N=4 hash başına alan 2,035→1,748 mm² (-%14,1), yoğunluk +%16,4 (eşit fmax), fmax düşmedi; N=2 +%10,5;
        RPS=1 N=4 +%20,2 (türetilmiş, fmax ölçülemedi). Ablasyon tahmini %0,3 içinde tuttu. KABUL (sentez düzeyinde).
        SIRADAKİ: RPS=2 N=4 (ya da 2 şeritlik dilim) için PNR + güç (bulut, kurucudan token gerekir). (EXP-DA1 yapıldı, aşağıda madde 2.)
        EXP-AB1-TP İZLİ GÜÇ (2026-11-28, docs/benchmarks/2026-11-28-exp-ab1-tp-asicboost-traced-power.md, SYNTH:sky130): N=2 kapı seviyesi
        572/572 doğru; hash başına enerji 3,74 → 3,35 nJ (-%10,4, ölçüldü); N=4 ≈ -%15,6 (-%15,1…-%16,2; N=1/N=2'den türetildi; N=4 simülasyonu 8 GB'a sığmadı).
        Bu serideki kayıtlı deneyler arasında, sentezde (SYNTH:sky130) ve RPS=2'de iki eksende birden kazanç veren ilk varyant → AB1 PNR'nin önceliği arttı.
        NOT: N=4 sentezi 8 GB RAM'de takas (swap) ister: sudo fallocate -l 16G /swapfile2 && sudo mkswap /swapfile2 && sudo swapon /swapfile2; paralel çalıştırma.
     2. EXP-DA1 Intel tur yeniden zamanlama (patent US10755242): D ön-toplama, A'yı 1–2 saat geç hesapla. Kabul: ≥ +%5 alan başına, ≥ +%8 fmax.
        YAPILDI 2026-11-28 (docs/benchmarks/2026-11-28-exp-da1-round-retiming.md, denetim docs/audits/2026-11-28-EXP-DA1.md):
        rtl/sha256d_miner_da.sv #(RPS,DA) FUNCTIONAL (DA=0 taban, 1 = D ön-toplama + düz toplam, 3 = yalnız düz toplam; CI).
        Dilim RPS=2: gecikme -%24 / -%22, alan×gecikme -%16 / -%14. Tam madenci RPS=2 (SYNTH:sky130, aynı koşu): DA=3 fmax +%19,6,
        alan +%10,4, yoğunluk +%8,4 (ABC gürültüsüyle +%2…+%8), enerji/döngü +%5,6; DA=1 yoğunluk +%5,8, enerji +%7,5.
        SONUÇ: TUTULMADI. EXP-DA1b İZLİ GÜÇ (aynı akış ARGE-M2, SYNTH:sky130, kapı seviyesi 286/286 nonce doğru): enerji/hash DA=3 +%7,6,
        DA=1 +%10,2 (vektörsüz +%5,6/+%7,5 göstermişti) → RED. Canlandırmak için ek toplayıcı ağacı olmadan kısa yol gerekir. RPS=2'de kazancın çoğu T1'i paylaşmamaktan (DA=3), ön-toplamadan değil.
        "Ertelenmiş A" uygulanmadı (patent mekanizması doğrulanamadı, Ar-Ge masası #2). Sonraki seçenekler: Σ1+Ch'yi carry-save paylaşan
        daha az alanlı varyant; tam çipteki gerçek sınırı tamponlu STA / PNR ile bul (birleşim yolu doğrulanmadı, STA tur e-yolunu gösteriyor); PNR yalnız izli güçle (ARGE-M2) birlikte.
     3. EXP-LAT1 latch tabanlı pipeline (Bonanza Mine ISSCC 2022; TICA 17 kalıpta ölçülü %19,3). Kabul: ≥ -%15 pJ/hash. Yüksek emek.
        LATCH KARAR NOTU (2026-11-28, kurucu isteği): Intel patenti US20180004242A1 latch'leri 1,5T'de bir açıyor → verim (throughput) -%33,
        ardışık kapasitans -%50, perf/W yalnız +%33 (= hash başına enerji en iyi ihtimalle ≈ -%25, FF ağırlıklı Intel tasarımında).
        Bizde RPS=2'den sonra PNR'de kombinasyonel güç en büyük pay (%43), FF+saat payı küçüldü → latch kazancı daha az beklenir.
        Bu yüzden LAT1 kabulü İKİ ölçütle: pJ/hash ≥ -%15 VE hash/s/mm² kaybı aynı enerji kazancını veren RPS/AsicBoost seçeneğinden
        kötü olmamalı; verim kaybı (-%33) mm² başına hızdan düşülerek raporlanır. Önce ölçüm sözleşmesi + izli güç (ARGE-M1/M2), sonra LAT1.
     4. EXP-JC1 denendi 2026-11-28: RED (gecikme +%11,3); JC1b 2026-11-29: gecikme eşit, alan -%1,02 → ADAY (tamponlu zamanlama + formal bekliyor). Ca/Ce ön hesap kısmı yapılmadı.
     5. Mesaj çizelgesi toplamasını 3 tura yay (yalnız kritik yol oraya kayarsa).
     Not: sky130 standart kütüphanesi düşük voltajı (<1,28 V) modellemiyor; Intel tarzı düşük voltaj kazancı ölçülemez.
     Not: Bonanza Mine 137 GH/s / 258 motor < 1 hash/saat — makale okunmadan referans alma.
   - Motor v1 kuralları (Perplexity önerisi, kabul edildi):
     * Mutasyon katmanları: yapısal (aşama sayısı, aşama başına round, register yeri), aritmetik (toplayıcı türü:
       ripple / carry-save / carry-lookahead / Sklansky prefix), değerlendirme (yalnız FUNCTIONAL puanlanır).
     * Her kayıtta: id, parent_id, mutation_type, functional_status, sky130_area_um2, critical_path_ns,
       throughput_per_mm2, score, failure_reason.
     * "Keşif" ölçütü: daha önce test edilmemiş bir yapı FUNCTIONAL olup 87,3 M/mm² değerini geçerse keşif sayılır;
       mevcut kayıtları yeniden sıralamak keşif değildir.
     * Not: sabit-K katlama pipe çekirdeğinde zaten var. Sentez→yerleşim alan artışı %0–27,5 olabilir; PNR ile doğrula.
6. testnet4 testi (gerçek ağ protokolü, değersiz coin)
7. Gerçek pool testi — yalnız kurucu onayıyla ve madenciliğe izin veren yetkili sunucuda
8. Sonra: design memory, OpenROAD PNR, Stratum V2, GPU kernel, FPGA

## 7b. Otomatik gece Ar-Ge döngüsü

Zamanlanmış görev "Savran gece Ar-Ge" (id trig_013q8QuZdQp8boirNtGLNupc): her gece 01:45 TR, gecede TEK deney, ~2 saat, bulut/para/madencilik yok, sabah Türkçe özet + push bildirimi. Kurucu onayı 2026-11-27 23:19. Sıradaki işi bu dosyanın 7. bölümünden alır; bu yüzden 7. bölüm her zaman güncel tutulmalı.

## 7c. Aynı süreç rakip tablosu (2026-11-28)
`docs/research/2026-11-28-same-process-baselines.md`: 130 nm referansları (Perplexity, birincil kaynaktan HENÜZ doğrulanmadı).
ASICMiner 130 nm silikon ≈ 7,58 nJ/hash @1,05 V; Michigan sınıf raporu (sentez) 17,95 nJ/hash, ≈ 11,7 MH/s/mm².
Bizim RPS=2 PNR ≈ 8,03 nJ/hash, 29,6 MH/s/mm²; RPS=1 PNR ≈ 11,0 nJ, 38,3 MH/s/mm². Eşdeğer değil (süreç/seviye/voltaj), iddia yok.
Tam ölçülmüş açık sky130 SHA-256d madenci bulunamadı → yayınlanabilir referans fırsatı. Latch (Intel 3 faz): saat gücü ≈ -%50.
DOĞRULAMA YAPILDI (aynı dosyanın sonu): ASICMiner 330 MH/s @1,05 V 2,5 W, saat başına 1 hash (doğru). Michigan = tur başına iteratif, 'GHash' tek sıkıştırma → Bitcoin hash başına ≈ 35,9 nJ, ≈ 5,9 MH/s/mm² (düzeltildi). Intel latch patenti: ardışık mantık kapasitansı -%50, verim -%33, perf/W +%33 (Perplexity'nin 'saat gücü -%50' özeti eksik). TICA %19,3 = uyarlamalı saat, latch kazancı DEĞİL. En adil aynı-PDK kıyas: CDragon sky130 çekirdeği ≈ 9,2 MH/s/mm², ≈ 39 nJ (türetilmiş) vs bizim RPS=1 38,3 M / 11 nJ (PNR:sky130).

## 7d. Ar-Ge tartışma masası (2026-11-28, kurucu kuralı — her sohbet/hesap için)
Takılınca ya da soru olunca, hangi sohbette olunursa olunsun, önce Ar-Ge tartışma masasına sor:
ChatGPT (fikir) → Perplexity (canlı literatür, kaynaklı) → Gemini (denetçi/hakem), 6 tur.
Nasıl: `ai-saasavran` reposu, `tartisma` dalı, `tartisma/konu.md` ilk satır `MOD: arge`, sonra soru + özet ölçümler.
Push edince GitHub Actions çalışır (~3 dk); sonuç aynı dalda `tartisma/sonuc/`. Tartışma başına 0,15 $, günlük 0,50 $ tavan (kodda).
Gizlilik: dış AI'lara RTL/SVIR/kod/ajan talimatı GÖNDERİLMEZ; yalnız özet ve ölçüm rakamları.
Dış AI önerileri doğrulanmadan uygulanmaz (bölüm 4'teki gibi kaynak kontrolü; denetçi onayı).
İŞ KAYDI: işe başlamadan docs/KAYIT.md satırı yaz (çakışma önleme).
Masa #1 (2026-11-28, docs/research/2026-11-28-arge-masasi-1.md): SIRAYA EKLENDİ → (i) ölçüm sözleşmesi ADR'si, (ii) PNR gücünü
varsayılan aktivite yerine simülasyon iziyle (VCD/SAIF) ölç — RPS=2 eşit sıkılık PNR'si bununla yapılsın, (iii) sonra RPS=3/4 PNR,
AsicBoost N=4 PNR. Latch/US10755242 beklemede (kaynak/akış fizibilitesi önce).
ARGE-M1 BİTTİ: docs/decisions/ADR-009-measurement-contract.md (hash, enerji = aynı saatte güç ÷ throughput, köşe 1,80 V, saat sıkılığı ±%5, aktivite kaynağı yazılır; birincil hedef enerji).
ARGE-M2 BİTTİ (docs/benchmarks/2026-11-28-arge-m2-traced-power.md, SYNTH:sky130, denetlendi): kapı düzeyi nonce taraması (Icarus, eda/trace-power/reproduce.sh) →
  netlistler de FUNCTIONAL (226/286 ardışık nonce, genesis bulundu). İzli güç: RPS=1 5,40 nJ, RPS=2 3,75 nJ (-%31); varsayılan 0,25 aktivite
  gücü %19 / %36 DÜŞÜK tahmin ediyor (gerçek ortalama aktivite 0,43). Sonuç: EXP-0011'in RPS=3/4 sentez kazançları iyimser; glitch dahil değil.
ARGE-M3 BİTTİ (docs/benchmarks/2026-11-28-arge-m3-rps2-equal-tightness-pnr.md, PNR:sky130, denetlendi): RPS=2 eşit sıkılıkta (9 ns):
  79,7 MHz, 2,80 mm², akış raporu 8,06 nJ / izli 7,94 nJ per hash (EN İYİ ENERJİ), RPS=1'e göre -%27 enerji (akış yöntemi), -%26 yoğunluk.
  PNR netlisti de kapı düzeyinde FUNCTIONAL (286 nonce). RPS=2 için akışın varsayılan aktivitesi izliye yakın (-%1,6).
  Bulut PNR artık 6_final.v/.spef/.sdc'yi sonuç dalına koyuyor → her PNR sonrası izli güç yapılabilir.
ARGE-M4 BİTTİ (docs/benchmarks/2026-11-28-arge-m4-rps34-traced-power.md, SYNTH:sky130, denetlendi): izli enerji RPS=3 3,07 nJ, RPS=4 2,73 nJ
  (RPS=1'e göre -%43 / -%50; EXP-0011'in -%53/-%60'ı iyimser). Getiri azalıyor (3→4 -%11). trace-power GitHub iş akışı kaldırıldı (hesaplama kuralı).
ARGE-M5 BİTTİ (docs/benchmarks/2026-12-01-arge-m5-rps4-equal-tightness-pnr.md, PNR:sky130, denetlendi, PR #26): RPS=4 18 ns hedef,
  41,71 MHz (sıkılık 0,751), 2,295 mm², izli 5,98 nJ/hash (RPS=2'ye göre -%25), yoğunluk 18,2 MH/s/mm² (-%36). Kapı düzeyi 316/316.
  En iyi sky130 enerjisi; enerji hedefi (<7,5 nJ) tuttu, yoğunluk hedefi (>45) tutmadı. 109 anten ihlali kaldı.
ASAP7-3 BİTTİ (docs/benchmarks/2026-11-28-asap7-rps1-ab.md, PNR:asap7 TC, denetlendi, PR #27): AsicBoost N=4 RPS=2 0,197 nJ/hash,
  15,22 GH/s/mm² — RPS=2 u20'ye göre enerji -%12,8, yoğunluk +%8,8 (akış gücü, izli değil). İki eksende birden iyileşen ilk PNR sonucu.
  N=4 RPS=2 RTL'de FUNCTIONAL (4.044 şerit çıktısı); PNR netlistinin kapı düzeyi simülasyonu yok.
  SIRADAKİ (DEVAM EDİYOR): ARGE-M6 = EXP-AB1 PNR: AsicBoost N=4 RPS=2 sky130 PNR (eda/pnr/miner_ab_n4_t9, 9 ns = RPS=2 ile aynı hedef)
  + izli güç (kapı düzeyi N=4 tarama, `run_trace_ab.py`), Hetzner ccx33 178475080. Bitince rapor + denetim + PR.
  SONRA (öneri sırası): (1) RPS=4 + AsicBoost N=4 birleşimi (en iyi enerji × paylaşılan W zinciri; önce SYNTH, sonra PNR);
  (2) asap7'de izli güç (N=4 ve RPS=2; PNR:asap7 enerjisini vektörsüzden izliye taşı); (3) 109 anten ihlali için anten onarım ayarı;
  (4) latch/saat kapılama fizibilitesi.

## 8. Kurucunun açık soruları / bekleyen konular

- YouTube: kurucu, gizli bilgileri vermeden aşamaları anlatan videolar istiyor (İngilizce Savran AI TV kanalı).
  Gösterilmeyecek: kod, SVIR, ajan talimatları, arama stratejisi, repo adresi. Abartılı "evde madencilik" vaadi yok.
  EXP-0004 bitince ilk bölüm senaryosu önerilecek.

## 9. Ajanlar ve skill'ler başka hesaptan nasıl kullanılır

Ajan ve skill dosyaları REPO'NUN İÇİNDE: `.claude/agents/` (9 ajan) ve `.claude/skills/` (11 skill). Başka bir Claude
hesabı bu repoyu Claude Code oturumunda açtığında (claude.ai/code → repo: ramazannsavrann-jpg/savran-virtual-chip)
CLAUDE.md, ajanlar ve skill'ler OTOMATİK yüklenir; ayrıca kurulum gerekmez. Kurucunun diğer hesaba yazacağı tek cümle:
"savran-virtual-chip reposundaki HANDOFF.md dosyasını oku ve SIRADAKİ adımdan devam et".
Denetim raporları `docs/audits/`, deney sonuçları `docs/benchmarks/`, kararlar `docs/decisions/` altında.

## 10. Ortam notları

- Araçlar: `apt-get install -y verilator iverilog yosys` (Verilator 5.020, Yosys 0.33). Python: `pip install pytest pyyaml jsonschema`.
- Testler: `python3 -m pytest -q sha256-virtual-asic/tests svir software-backend`
- Regtest testi (CI'da DEĞİL): Bitcoin Core 28.1'i bitcoincore.org'dan indir, SHA256SUMS ile doğrula, sonra `python3 remote-mining/run_regtest_demo.py --bitcoind <yol>/bitcoind --shares 5`
- Hız ölçümü (CI'da DEĞİL, yalnız elle): `software-backend/cpp/sha256d_engine bench 5 2 shani`
- RTL: `python3 sha256-virtual-asic/tests/run_rtl_tests.py --unroll 1,2,4,8,16 --n 200`
- Sentez: `python3 sha256-virtual-asic/synth/run_synth.py --unroll 1,2,4,8,16` (generic)
- sky130: `python3 sha256-virtual-asic/synth/run_synth_sky130.py --unroll 1,2,4,8,16` (kütüphane otomatik iner; ABC'de `upsize/dnsize` bellek tüketip öldürülüyor, `buffer` yeterli)
- Yosys 0.33 unpacked localparam dizilerini okumaz; RTL'de `case` fonksiyonu kullan.
- cocotb 2.x, Verilator ≥ 5.036 ister; bu yüzden vektör dosyası + `verilator --binary` akışı kullanılıyor.
- asap7 (7 nm, öngörücü, üretilemez): `docker run --rm -e CORNER=TC -v <repo>:/work/repo:ro -v <iş>:/work openroad/orfs:latest bash /work/repo/eda/asap7/run.sh slice_pc slice_base miner_rps2`
  (CORNER=TC adil kıyas; ORFS varsayılanı BC=FF). Madenci ayrıntılı kablolama ≥16 GB RAM ister (8 GB'de OOM).

## 11. ASAP7-1 (2026-11-28, asap7 sohbeti) — 7 nm sanal düğüm
- Dilimler (PNR:asap7 TC, denetlendi): `docs/benchmarks/2026-11-28-asap7-slices.md`. pc turunun kazancı 7 nm'de sıfırdan ayırt edilemiyor (+%1,5).
- Madenci RPS=2 (PNR:asap7 TC, global route sonrası, denetlendi): `docs/benchmarks/2026-11-28-asap7-miner-rps2.md`.
  496,7 MHz, 0,0354 mm², 0,224 nJ/hash (≈224 J/TH, yalnız çekirdek), sky130'a göre ×457 yoğunluk, ÷35 enerji (aynı aşamada).
- TAM PNR BİTTİ (ASAP7-1b, Hetzner cpx62 47 dk, 0 DRC/0 anten): 498,96 MHz, 0,0354 mm², 0,220 nJ/hash (≈220 J/TH, PNR:asap7 TC).
  Ayrıntılı kablolama ≈19,7 GiB RAM istiyor → GitHub Actions (7,5 GB'de öldü, ASAP7-2) değil Hetzner cpx62 kullan.
- ASAP7-3 BİTTİ (2026-12-01, PR #27): rapor docs/benchmarks/2026-11-28-asap7-rps1-ab.md, denetim docs/audits/2026-12-01-ASAP7-3.md.
  AsicBoost N=4: 484,71 MHz (sıkılık 0,969), 0,1274 mm², 0,394 W @2000 ps → 0,197 nJ/hash, 15,22 GH/s/mm², 0 DRC/0 anten, LEC özdeş.
  1. deneme 3 sa 15 dk sınırına takıldı (yarım sonuçlar `miner_ab_n4_TC_run1_timeout/`), 2. deneme ccx33'te sınırsız 5 sa 47 dk.
- (eski kayıt) ASAP7-3 (2026-11-29, kota yüzünden DURDURULDU). O zaman bitenler (PNR:asap7 TC, 0 DRC):
  RPS=1 845 MHz, 0,0519 mm², 0,273 W @1200 ps (0,328 nJ/hash); RPS=2 util20 502 MHz, 0,0359 mm², 0,113 W @2000 ps (0,226 nJ/hash).
  RPS=1'de sıkışıklık 741 I/O pininin bir kenara yığılmasındandı: `PLACE_PINS_ARGS = -min_distance 10 -min_distance_in_tracks` çözdü.
  (Bu iş bitti; bkz. yukarı.)
- (eski) SIRADAKİ: RPS=1 ve AsicBoost N=4 asap7'de (hipotez: FF/iş azaltan fikirler 7 nm'de değerini korur).
