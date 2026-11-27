# Infrastructure options for later test layers (checked 2026-11-27)

Sources: answers from ChatGPT and Perplexity, links re-checked by Claude where reachable.

| Layer | Option | Status of check | Notes |
| --- | --- | --- | --- |
| Protocol test (testnet4) | pool.xaxamining.com ports 3335 (diff 1), 3350 (diff 1024), 3370 (diff 500000) | NOT verified: site unreachable for automated check on 2026-11-27 | Must be connection-tested before use |
| CPU/GPU rental for mining | Vast.ai | Terms (per ChatGPT) forbid mining on card-paid services | Not usable |
| CPU/GPU rental for mining | Compute Inc. dedicated | Mining only with prior written permission (per ChatGPT) | Needs written approval first |
| FPGA prototyping | AWS EC2 F2, AMD Virtex UltraScale+ HBM VU47P | Verified: f2.6xlarge $1.98/h, f2.12xlarge $3.96/h, f2.48xlarge $15.84/h (us-east-1 on-demand) | F2 GA since 2024-12-11; up to 8 FPGAs |
| Silicon | Tiny Tapeout | Verified: TTSKY26d/e deadline 2026-11-30, TTGF26c/d 2026-12-07; next TTIHP27a March 2027, TTGF27a April 2027, TTSKY27a May 2027 | Tile price not on the page; see app.tinytapeout.com/prepurchase |

Links: https://tinytapeout.com/chips/ · https://instances.vantage.sh/aws/ec2/f2.6xlarge ·
https://go.runs-on.com/instances/ec2/f2 · https://vast.ai/terms · https://compute.inc/legal/aup · https://www.xaxamining.com/

Perplexity's long report (2026-11-27) agrees with our position: value is in AI-driven SHA-256 architecture
discovery; beating commercial ASICs requires FPGA/silicon; "physical-hardware-free mining" is not possible.
Its cited 2026 papers (delay-balanced pre-computation pipelined SHA-256, AQFP SHA-256 energy, arXiv:2606.28279
autonomous RTL evolution) are leads for the hardware-researcher agent, not yet verified.
