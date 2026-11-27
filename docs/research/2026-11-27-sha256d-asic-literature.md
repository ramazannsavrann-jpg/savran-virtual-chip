# SHA-256d mining ASIC literature: techniques for the SAVRAN Miner Core (2026-11-27)

Author: hardware-researcher (Claude). Scope: published, citable sources on energy- and area-efficient
SHA-256d (Bitcoin) mining hardware, matched against `sha256-virtual-asic/rtl/sha256d_miner.sv` (Miner Core v1,
60.7 M hashes/s/mm2 `SYNTH:sky130`, 220.7 MHz, 3.64 mm2). No RTL was edited.

Evidence types used below:
- **silicon (peer-reviewed)**: measured chip, published in ISSCC/CICC/JSSC.
- **silicon (vendor)**: measured hardware, but number only from a company spec sheet or press release = vendor claim.
- **patent claim**: number stated in a patent; method of measurement not given; treat as unverified simulation.
- **analytical**: derived from a cost model in a paper, not measured.
- **unverified**: I could not open a primary source for it.

Idea class (CLAUDE.md research rules): existing product / experimental / theoretical / SAVRAN hypothesis.

Every link below was opened by me on 2026-11-27 unless marked "not opened".

---

## 0. Prerequisite before any energy claim: we have no power number

All current SAVRAN results are throughput/area. The goal is J/TH, and the one energy datapoint (EXP-0008) said the pc
round costs +8.6% energy per cycle. Before ranking energy techniques by measurement we need a repeatable power flow:
OpenROAD/OpenSTA `report_power` with a switching-activity file (VCD/SAIF from the Verilator miner test, random jobs),
at `tt_025C_1v80`. Report: pJ/hash = P / f (one hash per clock), split into sequential + clock-tree vs combinational.
This split decides whether technique #3 (latches) or #2 (round logic) is worth more. Effort: ~1 day on the PNR slice.

Important PDK limit (verified): the sky130_fd_sc_hd timing directory has 16 corners, the lowest voltage being
`ss_n40C_1v28`; the only typical-process corners are 1.80 V
([liberty listing](https://foss-eda-tools.googlesource.com/skywater-pdk/libs/sky130_fd_sc_hd/+/28c101fc5db17bb6cadefa4c2a146693c685f1dc/timing)).
So **near-threshold operation (the main energy lever in Intel BZM1 and TICA) cannot be evaluated with the stock
libraries**; it needs custom cell characterization at 0.4-0.9 V with ngspice (theoretical for us until done).

---

## 1. Ranked top 5 techniques to try next

| Rank | Technique | Source evidence | Expected gain for us | Effort |
| --- | --- | --- | --- | --- |
| 1 | Share the hash-1 message schedule across N version-rolled midstates (overt AsicBoost, BIP 310/320) | analytical (Hanke 2016): ~12.5% at N=2, 18.75% N=4, 21.9% N=8 | +10-25% hashes/s/mm2 (estimate, unverified until ablation); also energy | medium (3-5 days) |
| 2 | Intel round re-timing: pre-addition of D + 1/2-cycle deferred A | patent claim (Intel US10755242): E path -18%, A path -31.5%, digest comb. area -15%, comb. power -35% | fmax +10-20% and/or lower comb. power (unverified) | medium (2-4 days) |
| 3 | Latch-based pipeline (3-phase level-sensitive latches instead of flip-flops) | silicon, peer-reviewed (Intel BZM1, ISSCC 2022; TICA CICC 2022 / JSSC 2024): sequential+clock power up to -50% (BZM1) | large energy cut if sequential/clock power is a big share (measure first, sec. 0) | high (1-2 weeks) |
| 4 | Remove remaining job-constant logic in hash-1 rounds 3-5 (Intel US10142098) | patent claim: whole package of such tricks ~15% area and power; most of it we already do | ~1-3% area (estimate) | low (1 day) |
| 5 | Distributed message expansion (spread each W addition over 3 rounds) | patent claim (Intel US10755242): scheduler critical path -37% (3-cycle), ~43-44% (6-cycle) | only pays if scheduler becomes the critical path after #2 | medium (2-3 days) |

Why this order: #1 is the only technique that removes a whole block of work per hash (it is the industry-standard
trick since 2016-2018 and fits our fully pipelined design directly). #2 targets our critical path (the e/a update
chain) with a concrete published recipe. #3 is the biggest proven energy lever in real silicon but is costly in an
open-source flow and must be justified by the power split from section 0. #4 is cheap and certain but small. #5 is
conditional on #2.

### Rank 1: shared hash-1 message schedule (overt AsicBoost via version rolling)
- **Class**: existing product technique (published 2016; overt form standardized in BIP 310/320); for our pipeline,
  an experimental implementation.
- **Source**: Timo Hanke, "AsicBoost - A Speedup for Bitcoin Mining", [arXiv:1604.00575](https://arxiv.org/abs/1604.00575)
  ([PDF](https://arxiv.org/pdf/1604.00575)). Abstract: speeds up mining "by a factor of approximately 20%".
  Mechanism in the paper: headers that differ only in chunk 1 share the same chunk-2 "Message", so one Expander-1
  (message schedule of hash 1) serves many midstates; gain model = x(n-1)/n with x = 25% (four similar-cost blocks:
  expander 1, compressor 1, expander 2, compressor 2) -> n=2: 12.5%, n=4: 18.75%, n=8: 21.9%, n=16: 23.4%
  (**analytical**, not measured). The paper also names a "low-toggle" variant that keeps one expander per core but
  only toggles it when Message or nonce changes (energy only).
- **Overt route**: [BIP 310](https://bitcoin.org/bip/310/) stratum `mining.configure` "version-rolling": miner and
  pool negotiate a mask (example in the spec: miner requests `1fffe000`, server answers `18000000`); effective mask =
  server_mask & miner_mask; `min-bit-count` is diagnostic. BIP 320 ("nVersion bits for general purpose use") is the
  related document (only linked from navigation; not opened). Version is in header bytes 0-3 = chunk 1, so varying it
  changes only the midstate; chunk 2 (merkle tail, time, bits, nonce) and therefore W3..W63 of hash 1 stay identical.
- **Applies to our RTL**: yes, directly. In `sha256d_miner.sv` each hash-1 stage carries a 512-bit `w_q` window plus
  the expander adders. With N midstates: one `aw[]`/expander chain, N `ast[]`/`ahk[]` state chains, N hash-2
  pipelines. Note `ahk` (h+K+W) must stay per-midstate because h differs; only W is shared, so the pc round needs
  K+W shared and h added per lane (one extra adder input; check fmax).
- **Experiment EXP-AB1**: add `sha256d_miner_vr #(.N(2|4))` (new file, do not touch v1): inputs `mid[N]`, `st3[N]`
  (host precomputes each version's midstate and rounds 0..2; note W0..W2 of chunk 2 are shared, but st3 differs per
  midstate), shared `w2/w16/w17/nonce`; outputs `found[N]`. FUNCTIONAL: golden model per lane, plus a host-side test
  that the N version values are inside the negotiated mask. **Metric**: hashes/s/mm2 `SYNTH:sky130` at the same
  -D sweep as EXP-0005c, and pJ/hash once section 0 exists. **Decision**: keep if N=4 gives >= +10% hashes/s/mm2
  over 60.7 M (same flow); reject if < +5% or fmax drops by more than the area gain.
- **First ablation (cheap, do first)**: synthesize v1 with the hash-1 W chain cut out (tie to constants) to measure
  the real fraction x of area in expander 1. Hanke assumes 25%; in our pipeline the 512-bit window registers may make
  x larger (unverified). This single number predicts the gain of EXP-AB1 before writing it.
- **Risk**: real pools must grant enough version bits; whether the planned pool supports BIP 310 is **unverified**.

### Rank 2: pre-addition of D and deferred-A round (Intel)
- **Class**: existing product technique (Intel patent, likely used in BZM; usage in BZM is unverified).
- **Source**: Intel, Suresh/Satpathy/Mathew, "Bitcoin mining hardware accelerator with optimized message digest and
  message scheduler datapath", [US10755242](https://patents.google.com/patent/US10755242) (filed 2016-09-23).
  Techniques: (a) "WH-look-ahead": h+K+W precomputed into the H register (= our pc round, already done);
  (b) pre-addition of D for the E path; (c) 1-cycle deferred A: A is computed one cycle later, D subtracted via
  complement + carry-in, removing one CSA from the A path ("15% reduction in the critical path", +0.8% latency in a
  120-round unrolled design, no throughput loss); (d) 2-cycle deferred A ("31.5% improvement in the critical path of
  new 'A'"); reported "18% improvement in the critical path of new 'E'" for (a)/(b) and "15% combinational area and
  35% combinational power improvement in the message digest logic" combined. All **patent claims** (method unstated).
  Baseline in the patent: digest round = four CSAs + one completion adder; scheduler = sigma + two CSAs + one CA.
- **Applies**: yes. Our pc round still computes `e = d + t1` and `a = t1 + t2` in the same stage as `t1`.
  Since d(t) = c(t-1) is known one stage earlier, the stage can carry `dhkw = d + hkw` (an extra 32-bit register,
  like EXP-0005 did for hkw) so that `e_new = dhkw + Sigma1(e) + Ch(e,f,g)` (3 operands instead of 4).
- **Experiment EXP-DA1**: new round module `sha256_rounds_da` with (i) D pre-addition only, (ii) + 1-cycle deferred A.
  FUNCTIONAL vs golden (latency changes; II must stay 1). **Metric**: critical path (ABC delay and slice PNR, same
  4-stage slice as EXP-0008), area per stage, and power per cycle (EXP-0008 showed fmax gains can cost energy).
  **Decision**: keep if hashes/s/mm2 `SYNTH:sky130` >= +5% and PNR slice fmax >= +8% without > +5% energy/cycle.

### Rank 3: latch-based pipeline
- **Class**: existing product technique (Intel BZM1 silicon) + peer-reviewed research (TICA).
- **Sources**:
  - Intel "Bonanza Mine: an Ultra-Low-Voltage Energy-Efficient Bitcoin Mining ASIC", ISSCC 2022,
    [IEEE Xplore 9731547](https://ieeexplore.ieee.org/document/9731547) (page did not render for me; abstract not
    read). Details from [WikiChip Fuse](https://fuse.wikichip.org/?p=6603) reporting the ISSCC talk: 7 nm (foundry not
    named), 14.16 mm2 die, 258 engines (~90% of die), fully unrolled double-SHA-256 engine; flip-flops in the datapath
    replaced by **3-phase level-sensitive latches -> sequential + clocking power down "up to 50%"**; half-frequency
    scheduler with two parallel scheduler datapaths ("10%" efficiency); precompute of static fields, nonce iteration
    and early termination remove 8 rounds and ~8% engine area; controller precompute removes 4 more rounds; engines at
    355 mV (notch 750 mV); 1.35-1.6 GHz; 116-137 GH/s at avg 7.5 W = **54.8 J/TH chip level**; 75 chips per board in a
    25-deep voltage stack ("5%" gain). System: 40 TH/s at 3,600 W (≈ 90 J/TH wall, as
    [Tom's Hardware](https://www.tomshardware.com/news/intel-details-its-bitcoin-mining-bonanza-mine-chips-and-systems)
    points out). Evidence: silicon, peer-reviewed venue, but numbers read via press, not the paper.
  - Li, He, Zhang, He, Jin, Yang, Seok, "TICA: A 0.3V, Variation-Resilient 64-Stage Deeply-Pipelined Bitcoin Mining
    Core with Timing Slack Inference and Clock Frequency Adaption", CICC 2022
    ([NSF PAR full text](https://par.nsf.gov/servlets/purl/10342206)); journal version JSSC vol. 59, pp. 605-615, 2024,
    DOI 10.1109/JSSC.2023.3303424 ([bibtex](https://researchr.org/publication/LiHZHJYS24/bibtex)). 28 nm, fully
    unrolled 64-stage SHA-256 on 3-phase latches (49,152 latches, 288 cycle-borrowing detectors = 0.59%). At 0.3 V vs a
    10%-VDD-drop-margined baseline: ~4.2x clock or 19.3% energy saving (17 dies measured); allowing 1% hash error adds
    35.7% throughput or 10.6% energy; area overhead 1.4%. Evidence: measured silicon, peer-reviewed.
- **Applies**: partly. sky130_fd_sc_hd has latch cells (`dlxtp`), and both commercial (BZM1) and academic (TICA)
  fully-unrolled SHA-256 pipelines use latches, so the structure matches ours. Problems: (1) Yosys/ABC handle latches
  as black-box sequential cells (no retiming across them); (2) OpenROAD/OpenSTA latch time-borrowing support for a
  3-phase scheme is **unverified** for our flow; (3) the big gains in both papers come together with near-threshold
  voltage, which our libraries cannot model (section 0). Area: a latch is smaller than a flip-flop (sky130 cell
  areas not checked by me; read them from the local liberty file before the experiment, unverified).
- **Experiment EXP-LAT1** (after section 0): two-phase (non-overlapping) latch version first, because it is simpler
  than 3-phase: replace each `st_q/w_q/hk_q` flip-flop rank with a latch rank on alternating phases (half a round per
  latch, which is also our planned "half-round pipeline" item (b) from HANDOFF). FUNCTIONAL in Verilator with explicit
  phase clocks. **Metric**: area (`SYNTH:sky130`), pJ/hash at tt 1.8 V from OpenSTA with activity, sequential+clock
  share. **Decision**: keep if pJ/hash drops >= 15% at equal hashes/s, or hashes/s/mm2 rises >= 10%.

### Rank 4: remaining job-constant logic in hash-1 rounds 3-5
- **Class**: existing product technique.
- **Source**: Intel, Suresh/Satpathy/Mathew, "Optimized SHA-256 datapath for energy-efficient high-performance Bitcoin
  mining", [US10142098](https://patents.google.com/patent/US10142098) (filed 2016-06-29). Hardwired padding, IV and K
  (we already do: literals folded); rounds 0-2 computed once (we do it on the host); registers of rounds 3-6 that only
  hold round-2 values are wired instead of stored; round-3 A and E updated incrementally per nonce; round 4-6 states
  derived from round-3 A/E minus constants. Claimed total "about 15%" area and power (**patent claim**, for the whole
  package; most of it is already in v1).
- **Applies**: yes, small residue. In v1, `st3` is a port (job constant only by protocol), so synthesis cannot fold:
  (i) round 3 computes full Sigma1/Ch/Maj/Sigma0 on job constants although `a3 = Ca + W3`, `e3 = Ce + W3` with Ca, Ce
  host-precomputable; (ii) stage outputs of rounds 3, 4, 5 carry 6 + 4 + 2 constant state words (384 flip-flops);
  (iii) `hkw` for round 4 = e1 + K4 + 0x80000000 is a job constant (32 flip-flops).
- **Experiment EXP-JC1**: host precomputes Ca, Ce, hkw4 and Ch/Sigma terms involving only constants; RTL takes them
  as ports and stops carrying constant words through stages 0-2. FUNCTIONAL vs golden and existing job-protocol tests.
  **Metric**: area `SYNTH:sky130`. **Decision**: keep if area -1% or more with no fmax loss (cheap, low risk).

### Rank 5: distributed message expansion
- **Class**: existing product technique (Intel patent).
- **Source**: [US10755242](https://patents.google.com/patent/US10755242): each of the three additions of the W
  expansion is spread over three rounds, critical path = one sigma + one completion adder ("possible 37%
  improvement"); 6-cycle version splits the 32-bit addition into 16-bit halves (~43-44%, the patent text gives both).
  Patent claim.
- **Applies**: yes, but only after the digest path is shortened (#2); today the round's e/a chain is likely longer
  than `wnew = w[t-16] + s0 + w[t-7] + s1` (verify in the timing report). Cost: partial-sum registers per stage.
- **Experiment EXP-DME1**: compute W(t+16) partial sums 3 stages early in the existing window. **Metric**: slice PNR
  critical path and area. **Decision**: keep only if the scheduler is on the critical path after EXP-DA1 and fmax
  rises >= 5% at <= +3% area.

---

## 2. Full table

| # | Technique | Source (opened) | What it is | Reported gain + evidence | Applies at sky130 / our RTL? | Effort | Concrete experiment + deciding metric | Class |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Overt AsicBoost: share hash-1 message schedule over N midstates | [arXiv:1604.00575](https://arxiv.org/abs/1604.00575), [BIP 310](https://bitcoin.org/bip/310/) | Version bits are in chunk 1; chunk-2 schedule identical for all versions | ~20% (abstract); 12.5/18.75/21.9/23.4% for N=2/4/8/16 (analytical, x=25%) | Yes | Medium | EXP-AB1 above; hashes/s/mm2 >= +10% at N=4 | existing product technique |
| 2 | Low-toggle AsicBoost (per-core expander toggles only on job/nonce change) | [arXiv PDF](https://arxiv.org/pdf/1604.00575) | Energy-only variant | No number (qualitative) | Partly: in our pipeline the expander toggles every nonce anyway; little to gain | Low | Not recommended alone | theoretical for us |
| 3 | WH look-ahead (h+K+W precompute) | [US10755242](https://patents.google.com/patent/US10755242) | Store h+K+W in H register | E path -18% (patent claim) | **Already done** (pc round, EXP-0005: +13-24% `SYNTH:sky130`, +21% fmax `PNR:sky130` slice) | done | - | existing |
| 4 | Pre-addition of D | same | d+hkw one stage early | E path -18% (patent claim) | Yes | Medium | EXP-DA1 (i) | existing product technique |
| 5 | 1-/2-cycle deferred A | same | A computed 1-2 cycles later; D subtracted via complement | A path -15% / -31.5%; digest comb. area -15%, comb. power -35% (patent claim) | Yes | Medium | EXP-DA1 (ii) | existing product technique |
| 6 | Distributed message expansion (3- or 6-cycle) | same | Spread W additions over rounds | Scheduler path -37% / ~43-44% (patent claim) | Yes, conditional | Medium | EXP-DME1 | existing product technique |
| 7 | Hardwired padding, IV, K in unrolled pipeline | [US10142098](https://patents.google.com/patent/US10142098) | Constants as wires, no registers | ~15% area+power for whole package (patent claim) | **Already done** (literals folded; auditor estimate: constant folding ~40% of v1's saving vs generic) | done | - | existing |
| 8 | Rounds 0-2 once per job | same; also BZM1 via [WikiChip](https://fuse.wikichip.org/?p=6603) | Nonce enters at W3 | Part of "8 rounds, ~8% area" (BZM1, silicon/press) | **Already done** (host precompute) | done | - | existing |
| 9 | Early termination of hash 2 (H7 check after round 60) | BZM1 via WikiChip; ADR-007 | Drop last rounds | Part of the same 8 rounds | **Already done** (rounds 61-63 dropped) | done | - | existing |
| 10 | Round-3 incremental A/E + wired constant registers rounds 3-6 | [US10142098](https://patents.google.com/patent/US10142098) | a3 = Ca + W3, e3 = Ce + W3; no regs for job constants | In the ~15% package (patent claim) | Yes (residue) | Low | EXP-JC1; area -1% | existing product technique |
| 11 | Controller-side precompute removing 4 more rounds | BZM1 via [WikiChip](https://fuse.wikichip.org/?p=6603) | Host computes intermediate hashes | "removes four compute rounds" (press report of ISSCC) | Unclear which 4 rounds; we already remove rounds 0-2 of hash 1. Mechanism not disclosed -> unverified | - | Read the ISSCC paper first (needs IEEE access) | existing product technique, details unverified |
| 12 | 3-phase latch pipeline | BZM1 (WikiChip), [TICA](https://par.nsf.gov/servlets/purl/10342206) | Latches instead of FFs, time borrowing | Sequential+clock power up to -50% (BZM1, silicon via press) | Yes, flow risk | High | EXP-LAT1; pJ/hash -15% | existing product technique |
| 13 | Half-frequency dual scheduler | BZM1 (WikiChip) | Two scheduler datapaths at half clock | "10%" energy efficiency (silicon via press) | Unclear for 1-nonce/clock pipeline; mechanism not disclosed | - | Needs paper text | existing, details unverified |
| 14 | Ultra-low / near-threshold voltage (355 mV, 0.3 V) | BZM1 (WikiChip, [Tom's HW](https://www.tomshardware.com/news/intel-details-its-bitcoin-mining-bonanza-mine-chips-and-systems)); TICA | Run logic far below nominal VDD | BZM1: 54.8 J/TH chip at 355 mV (7 nm); TICA: see #15 | **Not with stock sky130 libs** (lowest corner ss 1.28 V, [listing](https://foss-eda-tools.googlesource.com/skywater-pdk/libs/sky130_fd_sc_hd/+/28c101fc5db17bb6cadefa4c2a146693c685f1dc/timing)) | Very high (custom characterization) | Characterize ~20 cells used by the netlist at 0.5-1.2 V with ngspice, re-time; metric: pJ/hash vs V | theoretical for us |
| 15 | Timing-slack inference + clock adaption (TICA) | [TICA CICC 2022](https://par.nsf.gov/servlets/purl/10342206); JSSC 2024 DOI 10.1109/JSSC.2023.3303424 | Count cycle-borrowing events, tune clock; optional error budget | 19.3% energy or ~4.2x clock at 0.3 V; +10.6% energy at 1% error; 1.4% area (silicon, peer-reviewed, 28 nm) | Only with latches (#12) and on silicon/FPGA; not measurable in SYNTH | High | Later, at FPGA/silicon stage | experimental (research silicon) |
| 16 | Voltage stacking of chips on a hashboard | BZM1 (WikiChip): 75 chips, 25-deep stack | Series-connect chip supplies | "5%" (silicon via press) | Board level, not RTL | - | Out of scope for RTL | existing product |
| 17 | Carry-save / CSA round arithmetic | Baseline in [US10755242](https://patents.google.com/patent/US10755242) (4 CSA + 1 CA per round) | 3:2 compressors before one carry-propagate adder | Industry baseline (no separate number) | Tried: **EXP-0006 REJECTED** (82.4 M < 88.7 M) - see sec. 4 | Medium | EXP-CSA2 (sec. 4) | existing; our attempt failed |
| 18 | Message-schedule cost model / "1.86" constant | [arXiv:1310.7935](https://arxiv.org/pdf/1310.7935); CSS 2014 [Springer](https://link.springer.com/chapter/10.1007%2F978-3-662-44893-9_12) | Mining as a CISO hashing problem | Amortized cost constant "at most 1.86" (arXiv) vs "at most 1.89" (CSS 2014 abstract) - **the two versions differ; cite the one you mean** | Theory behind items 7-10 | - | Update HANDOFF note (it cites 1.86 only) | theoretical |
| 19 | Pipeline depth / register count vs energy | EXP-0004/0005/0008 (ours) | Fewer FFs per hash vs fmax | ours only | Yes | Low | After sec. 0: pJ/hash at S=61 vs S=31 stages per hash | SAVRAN measurement |

### Reference points (vendor and open-source numbers)

| Item | Number | Evidence | Source |
| --- | --- | --- | --- |
| Intel BZM1 chip | 7 nm, 14.16 mm2, 258 engines, 355 mV, 1.35-1.6 GHz, 116-137 GH/s, 7.5 W, 54.8 J/TH | silicon, ISSCC 2022 via press | [WikiChip](https://fuse.wikichip.org/?p=6603), [Tom's HW](https://www.tomshardware.com/news/intel-details-its-bitcoin-mining-bonanza-mine-chips-and-systems) |
| Intel BZM1 system | 300 chips, 40 TH/s, 3,600 W (≈ 90 J/TH wall) | vendor/press | same |
| Intel Blockscale (BZM2) | up to 580 GH/s, 4.8-22.7 W per chip, "up to 26 J/TH"; process not stated; 580 GH/s at 22.7 W would be ~39 J/TH, so the 26 J/TH point is at an unstated lower power | vendor claim | [TechSpot](https://www.techspot.com/news/94055-intel-launches-second-gen-blockscale-asic-bitcoin-mining.html) |
| Bitmain Antminer S21 XP Hyd | 473 TH/s, 5,676 W, 12.0 J/T at wall (±3% / ±5%); chip, node, voltage not listed | vendor claim | [Bitmain support](https://support.bitmain.com/hc/en-us/articles/34523540504857-S21-XP-Hyd-Specification) |
| Bitmain Antminer S21 XP (air) | 270 TH/s, 3,645 W, 13.5 J/TH | third-party repeat of spec | [Hashrate Index](https://hashrateindex.com/blog/hardware-overview-bitmains-antminer-s21-xp/) |
| MicroBT WhatsMiner M66S | 270-298 TH/s, 18.5 J/TH (manual, Oct 2024); node and chip count not published | vendor claim via reseller | [D-Central](https://d-central.tech/miners/whatsminer-m66s/) |
| Canaan Avalon A1566 | 185 TH/s, 18.5 J/TH, 3,420 W; node not stated | vendor claim | [PR Newswire](https://www.prnewswire.com/ae/news-releases/canaan-debuts-avalon-a15-new-product-series-302140876.html) |
| Auradine Teraflux AH3880 | 600 TH/s, "as low as 14.5 J/TH" (normal mode); node not stated | vendor claim | [Business Wire](https://www.businesswire.com/news/home/20250320337636/en/Auradines-New-Hydro-Cooled-Bitcoin-Miner-Sets-Industry-Standards-with-Maximum-Performance-and-Superior-Cost-of-Ownership) |
| Block Proto | 3 nm mining ASICs (co-designed with ePIC and Core Scientific); no J/TH disclosed | vendor/press | [Cointelegraph](https://cointelegraph.com/news/block-3nm-mining-asics-core-scientific) |
| Bitmain BM-series chips on Bitaxe boards | ESP-Miner self-test expects core voltage 1,000-1,300 mV | open-source firmware docs (secondary) | [DeepWiki ESP-Miner](https://deepwiki.com/bitaxeorg/ESP-Miner) |
| Franck et al. 2024 (MDPI Computers 13(1):9) | sky130, OpenLANE, 104,585 um2 (27,863 GE), 97.9 MHz, 51.9 mW (frequency/activity of the power number not stated), 65 cycles/block; plain SHA-256 core, padding excluded; post-layout LVS/IR/STA passed, but paper does not say explicitly whether f/power are post-layout | peer-reviewed, physical-design estimate (not silicon) | [MDPI](https://mdpi.com/2073-431X/13/1/9) - **numbers in our prior-art file confirmed** |
| CDragon123-code/SHA-256 | sky130A hd, core area 56,437 um2 (18% util., 600x600 um die), 66.7 MHz (15 ns, slack met), 20.3 mW total, DRC 0, LVS pass, post-PnR gate-level sim pass | not peer-reviewed, physical-design estimate | [GitHub](https://github.com/CDragon123-code/SHA-256) - **numbers confirmed** |
| sky130 MPW-001 slot-005 "miner" | SHA3-256 (not SHA-256), hypothetical chain, 8-stage, 300 MHz target, no measurements | not relevant | [README](https://foss-eda-tools.googlesource.com/third_party/shuttle/sky130/mpw-001/slot-005/+show/a3255461946aa211c7c71e5aeeccd2e35d51a1d0/README.md) |

Not comparable: all vendor figures are at the wall, 3-7 nm, silicon. Ours is `SYNTH:sky130`, core only, no power.
No superiority claim is possible or made.

Derived observation (arithmetic only, unverified interpretation): BZM1 137 GH/s / 258 engines ≈ 0.53 GH/s per
engine at 1.35-1.6 GHz, i.e. less than one hash per clock per engine. Either the reported frequency refers to a
phase clock of the 3-phase latch scheme or engines are not one-hash-per-clock. Read the ISSCC paper before using
BZM1 as a "fully pipelined, 1 hash/clock" reference.

---

## 3. SAVRAN hypotheses (new, unproven)

**H1. AsicBoost lane count N chosen by the measured expander fraction, not by Hanke's 25%.**
- Mechanism: in our pc pipeline every stage registers a 512-bit W window (vs 256-bit state), so the hash-1 schedule
  may be a larger share than 25% of area; the gain x(n-1)/n then grows with x.
- Why it could beat existing designs: published model assumes equal-cost blocks; a register-dominated sky130
  pipeline may give more than 20% at N=4.
- Falsification: ablation (cut hash-1 W chain) shows x < 20% -> H1 false; or EXP-AB1 N=4 gain < 0.75·x·(3/4).
- Success metric: hashes/s/mm2 `SYNTH:sky130`, then `PNR:sky130`.

**H2. Shared-W lanes also share the K+W addition (pc round split).**
- Mechanism: with N lanes, K+W is identical across lanes; compute it once and add per-lane h (2-operand) so each
  lane keeps the pc critical path while the shared part is amortized.
- Why: AsicBoost literature shares only the expander; sharing the pc pre-sum is not described in the sources I read
  (novelty not verified - check patents before claiming).
- Falsification: per-lane fmax drops > 5% vs v1, or area per lane is not lower than v1 per hash.
- Metric: hashes/s/mm2 and slice fmax.

**H3. Latch half-round pipeline as the energy route at sky130 nominal voltage.**
- Mechanism: two latch ranks per round at alternating phases give the "0.5 round per stage" structure from HANDOFF
  item (b) with latch area instead of flip-flops, and time borrowing absorbs e/a path imbalance.
- Why: BZM1/TICA gains are reported together with ultra-low voltage; it is open whether latches alone help at 1.8 V.
- Falsification: pJ/hash at tt 1.8 V not at least 10% better than v1 at equal hashes/s.
- Metric: pJ/hash (OpenSTA with activity), hashes/s/mm2.

---

## 4. Failed experiments: why and what to change

**EXP-0006 CSA expression merging (82.4 M < 88.7 M compressions/s/mm², rejected).**
- Likely cause: writing CSAs as XOR/AND bit expressions destroys the `$add`/`$alu` structure that Yosys `alumacc` and
  ABC optimize well; ABC then maps a flat XOR network with poorer delay/area. The Intel patent baseline already is
  "4 CSA + 1 CA", so the idea itself is industry standard; the failure is in the tool flow, not the concept.
- Change: (1) instantiate sky130 full-adder cells for the 3:2 layers explicitly (existence of `sky130_fd_sc_hd__fa_*`
  in the local liberty: verify) with `(* keep *)`, leave the final adder as `+` for ABC; (2) or apply CSA only to the
  e/a paths after the D pre-addition (EXP-DA1), where operand count is lowest; (3) compare at the same -D sweep.
  Record as EXP-CSA2 with parent EXP-0006.

**EXP-0008 pc round: +21% fmax but +8.6% energy per cycle (`PNR:sky130` slice).**
- Cause: the pc round adds one 32-bit register and one adder per stage; at fixed 1.8 V, a faster cycle does not
  reduce energy per operation, it only adds switching. In BZM1/TICA, timing slack is converted into lower voltage,
  which is where energy is saved.
- Change: report energy per hash at iso-throughput, not per cycle at max fmax; and since stock sky130 libs stop at
  1.28 V (ss) / 1.8 V (tt), a fair "slack -> voltage" comparison needs custom low-voltage characterization (item 14).
  Until then, label any pc energy benefit "measured: no".

---

## 5. Open items / could not verify

- Intel ISSCC 2022 paper text (IEEE Xplore did not render; all BZM1 numbers here come from WikiChip/Tom's Hardware
  reports of the talk). The "removes four rounds", "half-frequency scheduler" mechanisms need the paper.
- Bitmain/MicroBT/Canaan/Auradine process nodes, chip voltages, chips per hashboard: not in the official pages I
  opened; any such number seen elsewhere is unverified.
- Whether the planned pool supports BIP 310 version rolling and how many bits it grants: unverified.
- sky130 latch vs flip-flop cell areas and existence of full-adder cells: read from the local liberty file.
- HANDOFF says "1.86" (arXiv 1310.7935); the CSS 2014 version of the same authors states "1.89".
