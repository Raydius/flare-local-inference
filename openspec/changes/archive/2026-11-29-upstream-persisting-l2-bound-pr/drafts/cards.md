# L2 cache size of NVIDIA Blackwell cards and the persisting L2 cache limit

`cuDeviceGetAttribute` with `CU_DEVICE_ATTRIBUTE_MAX_PERSISTING_L2_CACHE_SIZE` returned 83,886,080 bytes on an RTX PRO 6000 Blackwell and 20,971,520 bytes on a GeForce RTX 5060 Ti; each value is 62.5% of the card's total L2 cache (128 MiB and 32 MiB).
Every other row is derived, not measured: it applies that 62.5% ratio to the L2 size stated by the cited source and compares the result with the 25,165,824-byte persisting L2 cache size recorded on the RTX PRO 6000 Blackwell.

## Cards with a cited L2 size

Status values:

- "observed": the card on which the limit was seen to exceed the maximum.
- "expected": L2 of 32 MB or less, so the derived maximum is below 25,165,824 bytes. Not tested.
- "not needed": L2 of 48 MB or more, so the derived maximum is above 25,165,824 bytes. Not tested.

| Card | Chip | L2 cache | Source URL | Status |
|---|---|---|---|---|
| GeForce RTX 5050 (desktop) | GB207 | 32 MB (PC Gamer); 24 MB (Mezha); sources disagree | https://www.pcgamer.com/hardware/graphics-cards/nvidia-rtx-5050-review-palit-dual-edition and https://mezha.ua/en/articles/geforce-rtx-5050-na-comu-vzagali-mozhna-grati-303167/ | expected |
| GeForce RTX 5060 (desktop) | GB206 | 24 MB (Tom's Hardware); 32 MB (PC Gamer); sources disagree | https://www.tomshardware.com/pc-components/gpus/nvidia-announces-geforce-rtx-5060-ti-and-rtx-5060-starting-at-usd379-and-usd299 and https://www.pcgamer.com/hardware/graphics-cards/nvidia-rtx-5050-review-palit-dual-edition | expected |
| GeForce RTX 5060 Ti, 8 GB and 16 GB (desktop) | GB206 | 32 MB | https://www.tomshardware.com/pc-components/gpus/nvidia-announces-geforce-rtx-5060-ti-and-rtx-5060-starting-at-usd379-and-usd299 | observed |
| GeForce RTX 5070 (desktop) | GB205 | 49,152 KB (48 MiB) | https://images.nvidia.com/aem-dam/Solutions/geforce/blackwell/nvidia-rtx-blackwell-gpu-architecture.pdf (page 56, Table 6) | not needed |
| GeForce RTX 5070 Ti (desktop) | GB203 | 49,152 KB (48 MiB) | https://images.nvidia.com/aem-dam/Solutions/geforce/blackwell/nvidia-rtx-blackwell-gpu-architecture.pdf (page 53, Table 5) | not needed |
| GeForce RTX 5080 (desktop) | GB203 | 65,536 KB (64 MiB) | https://images.nvidia.com/aem-dam/Solutions/geforce/blackwell/nvidia-rtx-blackwell-gpu-architecture.pdf (page 51, Table 4) | not needed |
| GeForce RTX 5090 (desktop) | GB202 | 98,304 KB (96 MiB) | https://images.nvidia.com/aem-dam/Solutions/geforce/blackwell/nvidia-rtx-blackwell-gpu-architecture.pdf (page 48, Table 3) | not needed |
| GeForce RTX 5050 Laptop | GB207 | 32 MiB | https://www.notebookcheck.net/Nvidia-GeForce-RTX-5050-Laptop-Benchmarks-and-Specs.934804.0.html | expected |
| GeForce RTX 5060 Laptop | GB206 | 32 MiB | https://www.notebookcheck.net/Nvidia-GeForce-RTX-5060-Laptop-Benchmarks-and-Specs.934941.0.html | expected |
| GeForce RTX 5070 Laptop | GB206 | 32 MiB | https://www.notebookcheck.net/Nvidia-GeForce-RTX-5070-Laptop-Benchmarks-and-Specs.934942.0.html | expected |
| GeForce RTX 5070 Ti Laptop | GB205 | 48 MiB | https://www.notebookcheck.net/Nvidia-GeForce-RTX-5070-Ti-Laptop-Benchmarks-and-Specs.934945.0.html | not needed |
| GeForce RTX 5080 Laptop | GB203 | 64 MiB | https://www.notebookcheck.net/Nvidia-GeForce-RTX-5080-Laptop-Benchmarks-and-Specs.934946.0.html | not needed |
| GeForce RTX 5090 Laptop | GB203 | 64 MiB | https://www.notebookcheck.net/Nvidia-GeForce-RTX-5090-Laptop-Benchmarks-and-Specs.934947.0.html | not needed |
| RTX PRO 6000 Blackwell (desktop) | GB202 | 131,072 KB (128 MiB) | https://www.nvidia.com/content/dam/en-zz/Solutions/design-visualization/quadro-product-literature/pdf/NVIDIA-RTX-Blackwell-PRO-GPU-Architecture-v1_1.pdf (page 15, Table 1) | not needed, measured maximum 83,886,080 |
| RTX PRO 500 Blackwell Laptop | not stated by the source | 24 MiB | https://www.notebookcheck.net/Nvidia-RTX-PRO-500-Blackwell-Generation-Laptop-Benchmarks-and-Specs.997332.0.html | expected |
| RTX PRO 1000 Blackwell Laptop | not stated by the source | 32 MiB | https://www.notebookcheck.net/Nvidia-RTX-PRO-1000-Blackwell-Generation-Laptop-Benchmarks-and-Specs.997331.0.html | expected |
| RTX PRO 3000 Blackwell Laptop | not stated by the source | 48 MiB | https://www.notebookcheck.net/Nvidia-RTX-PRO-3000-Blackwell-Generation-Laptop-Benchmarks-and-Specs.997328.0.html | not needed |
| RTX PRO 4000 Blackwell Laptop | not stated by the source | 64 MiB | https://www.notebookcheck.net/Nvidia-RTX-PRO-4000-Blackwell-Generation-Laptop-Benchmarks-and-Specs.996484.0.html | not needed |
| RTX PRO 5000 Blackwell Laptop | not stated by the source | 64 MiB | https://www.notebookcheck.net/Nvidia-RTX-PRO-5000-Blackwell-Generation-Laptop-Benchmarks-and-Specs.996483.0.html | not needed |

All sources were read on 2026-11-29.

## Notes on the sources

- **Strength of each source.** The NVIDIA architecture documents are the manufacturer's own figures. Tom's Hardware, PC Gamer, Mezha, and Notebookcheck are press tables that do not say how each value was obtained.
- **Units.** NVIDIA's tables give kilobytes that are multiples of 1,024, so a figure such as 49,152 KB is 48 MiB. The press sources print "MB" for the same quantities.
- **RTX 5060 Ti row.** The Tom's Hardware table gives 32 MB for both the 8 GB and the 16 GB card. The measured card is the 16 GB variant (`nvidia-smi` reports 16,311 MiB).
- **RTX 5090 and RTX PRO 6000 share the GB202 chip but not the L2 size.** NVIDIA states that the full GB202 has 128 MB of L2 and that the RTX 5090 enables 96 MB of it (page 9 of the GeForce document).
- **Chip names for the laptop RTX PRO cards.** The Notebookcheck pages for these cards give the L2 size but do not name the chip.

## Disagreements between sources

Neither disagreement changes a status, because every reported value is 32 MB or less.

- **GeForce RTX 5060 (desktop): 24 MB or 32 MB.**
  - Tom's Hardware lists 24 MB and states that the card has "25% less L2 cache enabled" than the RTX 5060 Ti.
  - PC Gamer's RTX 5050 review table lists 32 MB for the RTX 5060.
- **GeForce RTX 5050 (desktop): 32 MB or 24 MB.**
  - PC Gamer lists 32 MB.
  - PC Games Hardware reports 32 MiB for the GB207 chip, without saying how much the desktop card enables: https://www.pcgameshardware.de/Geforce-RTX-5050-Grafikkarte-281135/News/Fehlende-Specs-Spezialisten-packen-Lupe-aus-1476792/
  - Mezha states 24 MB for the GB207-300 configuration.
  - The Tom's Hardware RTX 5050 review lists "24?" and says "at least 24MB", which marks its own value as uncertain: https://www.tomshardware.com/pc-components/gpus/nvidia-geforce-rtx-5050-review

Notebookcheck's desktop pages round two values differently from NVIDIA: 98 MiB for the RTX 5090 and 65 MiB for the RTX 5080, against NVIDIA's 98,304 KB and 65,536 KB.
These are the same quantities with the kilobyte figure divided by 1,000.

## No source found

No page that could be opened states the L2 cache size of these cards, so they are not in the table.

- RTX PRO 5000 Blackwell (desktop)
- RTX PRO 4500 Blackwell (desktop)
- RTX PRO 4000 Blackwell (desktop)
- RTX PRO 4000 SFF Blackwell (desktop)
- RTX PRO 2000 Blackwell (desktop)
- RTX PRO 2000 Blackwell Laptop

What was checked for them:

- **NVIDIA RTX PRO architecture document.** It gives full specifications for the RTX PRO 6000 Blackwell only.
- **Tom's Hardware RTX PRO Blackwell article.** It lists 96, 64, and 48 MB for the RTX PRO 5000, 4500, and 4000, each followed by a question mark, and says NVIDIA gave "no mention of the L2 cache size" for the RTX PRO 5000. These are the article's guesses: https://www.tomshardware.com/pc-components/gpus/nvidia-blackwell-rtx-pro-with-up-to-96gb-of-vram-even-more-demand-for-the-limited-supply-of-gpus
- **Notebookcheck page for the RTX PRO 2000 Blackwell Laptop.** It has no cache line: https://www.notebookcheck.net/Nvidia-RTX-PRO-2000-Blackwell-Generation-Laptop-Benchmarks-and-Specs.997330.0.html
- **TechPowerUp GPU database.** The site answered scripted and automated-browser requests with a bot check or HTTP 403, and no Internet Archive copy was reachable, so none of its pages were read. Its per-card pages may hold the missing values; an example is https://www.techpowerup.com/gpu-specs/rtx-pro-6000-blackwell.c4272
- **Specification aggregator sites.** Search results show sites such as cputronic.com and topcpu.net listing 96 MB for the desktop RTX PRO 5000 Blackwell. These pages were not opened and do not name where their values come from.
