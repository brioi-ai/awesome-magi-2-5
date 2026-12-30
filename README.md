# Awesome Sand AI MAGI-2.5 (`magi-2.5`)

[![Live 6-Platform Calculator](https://img.shields.io/badge/MAGI--2.5%20Calculator-E1A34A?style=for-the-badge&logoColor=111111)](https://brioi.com/en/tools/magi-2-5-cost-calculator/?from=gh-awesome)
[![Live 1080p Demos](https://img.shields.io/badge/5%20Live%201080p%20Demos-03A10E?style=for-the-badge&logoColor=white)](https://brioi.com/en/models/magi-2-5/?from=gh-awesome)
[![Dataset CC-BY 4.0](https://img.shields.io/badge/Benchmark%20JSON-CC--BY%204.0-111111?style=for-the-badge)](https://brioi.com/pricing/magi-2-5.json)

Curated **director prompt cookbook**, **6-platform API pricing benchmark**, **first-party production latency telemetry**, **Python `asyncio` 70-reference batch uploader**, and **HTTP 400 cheat sheet** for **Sand AI MAGI-2.5** (`1080p`, `25 FPS`, synchronized native audio, `4–30s`, up to **70 multimodal references**).

> Maintained by [Brioi](https://brioi.com/en/models/magi-2-5/?from=gh-awesome). Code is MIT-licensed; benchmark data (`benchmark.json`) is CC-BY 4.0.

---

## Companion Open-Source Repositories

| Repository | What It Does |
| --- | --- |
| [`brioi-ai/magi-2-5-comfyui`](https://github.com/brioi-ai/magi-2-5-comfyui) | MIT ComfyUI custom nodes for MAGI-2.5 (auto-uploads IMAGE tensors & local clips, zero local VRAM required) |
| [`brioi-ai/n8n-nodes-magi-2-5`](https://github.com/brioi-ai/n8n-nodes-magi-2-5) | MIT n8n community node & importable Google Sheets / Airtable batch video workflows |
| [`brioi-ai/brioi-mcp`](https://github.com/brioi-ai/brioi-mcp) | Official MCP server (`npx -y @brioi-ai/mcp@latest`) supporting `magi-2.5` inside Claude, ChatGPT, Codex & Cursor |
| [`brioi-ai/skills`](https://github.com/brioi-ai/skills) | Agent Skill (`magi-2-5/SKILL.md`) for Claude Code, Codex & Cursor |

---

## 1. 6-Platform Live Pricing Benchmark (Verified 2026-12-30)

Text-only rates look close across API providers; the real billing divergence appears when passing a **15–30 second camera-reference video (`@视频1`)** to guide a 5-second output:

| Scenario (1080p Native Audio) | Brioi (`MAGI` group) | PoYo API | EvoLink API | Muapi API | Higgsfield Web Plus |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base rate (no video ref) | **$0.0735/s** (`¥0.49/s`) | $0.080/s* | $0.080/s | $0.100/s | ~$0.786/s |
| 5s clip (text / ≤50 images / ≤10 audio) | **$0.3675** | $0.40 | $0.40 | $0.50 | ~$3.93 (80 cr) |
| **5s clip + 30s reference video** | **$0.588** (flat 1.6×) | $0.40** | **~$1.90** | **~$2.60** | ~$3.93+ |
| 15s clip + 15s reference video | **$1.764** | $1.20** | ~$1.95 | ~$2.55 | ~$11.79 |
| 30s max clip (no video ref) | **$2.205** | $2.40 | $2.40 | $3.00 | ~$23.60 (480 cr) |

- **Why EvoLink & Muapi jump 3×–4×**: EvoLink bills `$0.08/s` output + `$0.05/s` input ref video (`$1.90`). Muapi bills `$0.10/s` output + `$0.07/s` input (`$2.60`).
- **Brioi billing**: Flat `1.6×` on **output seconds only** (`$0.1176/s`) — zero stacked reference-video duration, 0% USDT fee, automatic refunds on failed jobs, and refundable unused balance.
- *\*PoYo starts at `16 cr/s` (`$0.080/s`) and drops to `~$0.0762/s` ($500 top-up) or `~$0.0727/s` ($1,250 top-up). \*\*Verify PoYo's live video-ref rate before batch runs. **Kie.ai** also lists `magi-2.5` in its directory without a single static public $/s schedule.*
- Run custom 60-episode drama budgets (with CSV/Markdown export): **[MAGI-2.5 6-Platform Calculator](https://brioi.com/en/tools/magi-2-5-cost-calculator/?from=gh-awesome)** · Raw JSON: [`benchmark.json`](./benchmark.json) / [`https://brioi.com/pricing/magi-2-5.json`](https://brioi.com/pricing/magi-2-5.json).

---

## 2. First-Party Production Latency Telemetry (2026-12-30)

Measured directly from Brioi's live public feed ([`brioi.com/status/`](https://brioi.com/status/?from=gh-awesome), `MAGI` group early launch sample `n = 6`):

- **Completion rate**: `6/6` (**100.0%**)
- **Observed durations**: `195s`, `258s`, `258s`, `259s`, `260s`, `347s`
- **Median turnaround**: **258.5s (~4.3 min)**, range **3.3–5.8 min** (allow ≥35 min polling ceiling for peak queues)

---

## 3. Director Prompt Cookbook (5 Real 1080p Native-Audio Recipes)

Watch all 5 finished 1080p clips with synchronized audio on **[brioi.com/en/models/magi-2-5/](https://brioi.com/en/models/magi-2-5/?from=gh-awesome)**:

| Preview | Recipe | Duration & Ref Strategy |
| :---: | --- | --- |
| <img src="https://brioi.com/_astro/samples/v1/magi-2-5-cinema.webp" width="180" alt="Backstage Mirror to Curtain"/> | **Backstage Mirror to Crimson Stage Curtain**<br/>Multi-shot character & costume lock via `@图片1` + `@图片2` | `17s` · Images only (base rate, 0× video surcharge) |
| <img src="https://brioi.com/_astro/samples/v1/magi-2-5-studio.webp" width="180" alt="Streetwear Lookbook Cut"/> | **Streetwear Lookbook Commercial Cuts**<br/>Fast editorial cuts guided by `@视频1` rhythm + `@音频1` beat + SKU refs | `10s` · Video + Audio + Image refs (flat 1.6×) |
| <img src="https://brioi.com/_astro/samples/v1/magi-2-5-acting.webp" width="180" alt="Winter Taxi Tear Close-Up"/> | **Winter Taxi Emotional Close-Up**<br/>20s naturalistic tear acting with timed beat at 12s & cabin ambience | `20s` · Character sheet `@图片1` (base rate) |
| <img src="https://brioi.com/_astro/samples/v1/magi-2-5-waterfall.webp" width="180" alt="30s POV Waterfall Drop"/> | **30s Continuous POV Waterfall Plunge**<br/>3 explicit 10s beats `[0-10s]`, `[10-20s]`, `[20-30s]` with roaring acoustics | `30s` · Pure text-to-video (base rate) |
| <img src="https://brioi.com/_astro/samples/v1/magi-2-5-rainbow.webp" width="180" alt="Waterfall Rainbow Pull-Back"/> | **Shot Continuation / API Extend Trick**<br/>Pass final 3–5s of Clip 1 as `@视频1` + `@图片1` to seamlessly extend motion | `5–10s` · Tail-clip continuation via `@视频1` |

---

## 4. 70-Reference Limits & HTTP 400 Cheat Sheet

| Modality | Limit | Accepted Formats & Size | Duration Bounds |
| --- | --- | --- | --- |
| Images | **50** | `JPEG`, `PNG`, `WebP` `< 30 MB` (**NO GIF / HEIC / BMP**) | — |
| Videos | **10** | `MP4`, `MOV` (H.264/H.265) `≤ 200 MB` | `2–30s` each · **`≤ 30s` combined** |
| Audio | **10** | `MP3`, `WAV` `≤ 15 MB` | `2–30s` each · **`≤ 30s` combined** |
| **Total** | **70** | Use literal `@图片1`, `@视频1`, `@音频1` in prompts (even in English) | No `first_frame` / `last_frame` |

**Top 4 pitfalls**:
1. **GIF rejected** on `magi-2.5` (unlike `magi-2`).
2. **Clips shorter than 2s or combined >30s** return HTTP 400 (free—rejected pre-billing).
3. **HTTP 302 redirect URLs** fail ingestion—upload local files through free `POST https://vip.brioi.com/v1/media/upload` (20-hour direct HTTPS links).
4. **Never wrap `POST /v1/videos` in automatic retries**—timeout retries can create duplicate billable renders.

---

## 5. Run the Python `asyncio` 70-Reference Batch Uploader

```bash
pip install httpx
export BRIOI_API_KEY="sk-your-brioi-key"
python3 scripts/magi25_batch_70refs.py --dry-run \
  --prompt "Using @图片1 as lead character in golden-hour rain, crisp footsteps" \
  --image assets/hero.png --duration 5
```

Run unit tests locally (zero network / zero cost):
```bash
python3 -m unittest discover -s scripts -p "test_*.py"
```

---

## License
- Code & scripts: **MIT** ([`LICENSE`](./LICENSE))
- Benchmark dataset (`benchmark.json`): **CC-BY 4.0**
