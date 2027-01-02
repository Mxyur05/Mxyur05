<div align="center">

  <img src="./mxyur05-terminal.svg?v=202701021802" alt="Mxyur05 &mdash; Mayur Bipin Mishra" width="100%" />

  <br /><br />

  <h2>Hi, I'm Mayur Bipin Mishra <img src="./assets/wave.svg" width="28" height="28" alt="waving hand" /></h2>

  <a href="https://github.com/Mxyur05">
    <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=500&size=18&pause=1500&color=38BDF8&center=true&vCenter=true&width=680&lines=Software+%26+Applied+AI+Engineer;LLM+Gateways+%C2%B7+Privacy-First+RAG+%C2%B7+Guardrails;Final-Year+B.E.+Computer+Engineering+(%2727);Mumbai%2C+Maharashtra%2C+India" alt="Role Typing Animation" />
  </a>

  <p>
    Building practical backend systems, privacy-first document intelligence tools, deterministic LLM pipelines with automated verification, and standalone PyTorch vision and generative models.
  </p>

  <p><a href="mailto:mishramayur4212@yahoo.com"><img src="./assets/icon-email.svg" width="38" height="38" alt="Email" /></a>&nbsp;&nbsp;<a href="https://www.linkedin.com/in/mishramayur4212"><img src="./assets/icon-linkedin.svg" width="38" height="38" alt="LinkedIn" /></a>&nbsp;&nbsp;<a href="https://github.com/Mxyur05"><img src="./assets/icon-github.svg" width="38" height="38" alt="GitHub" /></a></p>

</div>

---

### Experience

* **Full Stack Engineer Intern — Online Vacations** *(Navi Mumbai · Aug 2026 – Oct 2026)*  
  Built backend workflows and relational database integrations for the **Hotel OTA Intelligence Suite** and an internal **Payroll Management System**.

---

### Selected Engineering Work

| Project | What it does | Stack |
| --- | --- | --- |
| **[tokenguard-gateway](https://github.com/Mxyur05/tokenguard-gateway)** `v0.5.0` | OpenAI-compatible LLM gateway with virtual API keys, reserve-and-refund TPM token buckets, cooldown failover (`Groq` &rarr; `Gemini` &rarr; `Ollama`), and privacy-safe OpenTelemetry GenAI spans (`39/39 pytest` passing) | FastAPI, Pydantic v2, Redis Lua, OTel |
| **[applied-llm-systems](https://github.com/Mxyur05/applied-llm-systems)** `v0.1.0` | Modular Python LLM primitives — eval harness, bounded tool loops, adaptive thinking, BM25 + RRF hybrid RAG, multimodal caching, and sandboxed MCP v2 server (`23/23 pytest` passing offline, CI green) | Python, Anthropic SDK v2, Pydantic v2, MCP v2, `pytest` |
| [denselex-rag-pipeline](https://github.com/Mxyur05/denselex-rag-pipeline) `v0.2.0` | Hybrid search RAG service (Qdrant + BM25 + RRF + FastEmbed/lexical reranking) with verified `[N]` citations, refusal guardrails, Ragas evals, and multi-page PDF benchmarks (`100%` Page Hit@1 with BGE hybrid RRF, `16/16 pytest` passing) | FastAPI, Qdrant, BM25, FastEmbed, Ragas, Docker |
| [AksharBodh AI](https://github.com/Mxyur05/AksharBodh-AI-V1) | Privacy-first multilingual document intelligence workspace (`EN · HI · MR · SA`) with OCR, translation, listen-aloud audio, and Folio-cited Q&A — [Live Demo](https://aksharbodh-ai.vercel.app/?ref=github) · [Watch Demo](#product-spotlight-aksharbodh-ai-v100) *(cold starts possible)* | React, Vite, Tailwind CSS, Python REST API |
| **[Agentic-study-orchestrator](https://github.com/Mxyur05/Agentic-study-orchestrator)** | Deterministic academic workspace featuring schema-validated tools, specialist routing, short-TTL caching, and a per-turn execution trace drawer | Next.js 15, TypeScript, Zod |
| **[Campaign Budget Agent](https://github.com/Mxyur05/campaign-budget-agent)** | Multi-provider AI agent and decoupled verification pipeline enforcing `as_of` / `settles_on` point-in-time gates, secondary metric caps, and deterministic reconciliation | Python, SQLite, `pytest` |

<details open>
<summary><b>More Engineering Projects (5)</b></summary>

| Project | What it does | Stack |
| --- | --- | --- |
| **[VetanStack](https://github.com/Mxyur05/VetanStack)** | Full-stack HR, IST-aware attendance, and automated payroll management platform with desktop-style UI and instant LAN mobile QR access | Python, Flask, MySQL / SQLite |
| **[Hotel OTA Intelligence](https://github.com/Mxyur05/hotel-ota-intelligence-platform-showcase)** | Sanitized showcase for a rate-normalization and coupon-recommendation pipeline across OTA listings | Django, Selenium, Playwright |
| **[AI on Jetson &mdash; Edge Vision](https://github.com/Mxyur05/AI-on-Jetson-Edge-Vision-PyTorch)** | Standalone computer vision pipeline for real-time image classification and 2D keypoint localization regression | PyTorch, ResNet-18, OpenCV |
| **[GenAI Diffusion Models](https://github.com/Mxyur05/GenAI-Diffusion-Models-PyTorch)** | Conditional DDPM built from scratch with a U-Net noise predictor, sinusoidal timestep embeddings, and Classifier-Free Guidance | PyTorch, U-Net, CFG |
| **[Nova: Clothing Store](https://github.com/Mxyur05/Nova-Clothing-Store)** | E-commerce showcase with inline SVG product rendering, atomic stock validation (`4/product` cap), simulated `HTTP 503` COD fallback, and self-service cancellations | Python, Flask, SQLite |

</details>

<details open>
<summary><b>Architecture Spotlight: tokenguard-gateway (v0.5.0)</b></summary>

```mermaid
flowchart LR
    C["OpenAI-Compatible Client"] --> K["Virtual API Key Auth"]
    K --> R["Redis Lua Token Bucket<br/>Reserve & Refund TPM"]
    R --> F{"Cooldown Failover"}
    F -->|Primary| G["Groq"]
    F -->|Fallback 1| M["Gemini"]
    F -->|Local Fallback| O["Ollama"]
    G --> T["OpenTelemetry<br/>Privacy-Safe GenAI Spans"]
    M --> T
    O --> T
```

*39/39 `pytest` checks passing · FastAPI · Pydantic v2 · Redis Lua · OTel*

</details>

<details open>
<summary><b>Architecture Spotlight: denselex-rag-pipeline (v0.2.0)</b></summary>

```mermaid
flowchart LR
    A[TXT / MD / PDF] --> B[Chunker]
    B --> C[Qdrant Dense]
    B --> D[BM25 Lexical]
    C --> E[RRF Fusion]
    D --> E
    E --> F[Reranker]
    F --> G{Score?}
    G -->|Low| R[Refusal]
    G -->|OK| H[Cited Answer]
```

*Demo video & benchmarks: [denselex-rag-pipeline](https://github.com/Mxyur05/denselex-rag-pipeline) · `100%` Page Hit@1 (`10.17 ms`) · `16/16 pytest` · Docker + CI*

</details>

---

### Product Spotlight: AksharBodh AI (v1.0.0)

5-chamber heritage workspace (`Pravesh` · `Granthagriha` · `Pathan Kaksh` · `Vidya Sabha` · `Lipi Shala`) · English, Hindi, Marathi & Sanskrit · OCR, translation, listen-aloud audio, Folio-cited Q&A & `Surya-Mandapa` dual theme

*Showcase: [AksharBodh-AI-V1](https://github.com/Mxyur05/AksharBodh-AI-V1) · [Live Demo](https://aksharbodh-ai.vercel.app/?ref=github) · Click play and unmute (🔊) for the 1080p walkthrough with audio.*

https://github.com/user-attachments/assets/f05eed43-8c21-461d-bb37-5d002462944c

---

### Core Stack

<div align="center">
  <img src="https://skillicons.dev/icons?i=python,ts,js,pytorch,fastapi,flask,django,nextjs,tailwind,html,css,mysql,postgres,git,github,vscode&perline=8&theme=dark" alt="Tech Stack Icons" />
</div>

<br />

| Area | Technologies |
| --- | --- |
| **Languages** | Python, TypeScript, JavaScript, SQL |
| **AI, ML &amp; Vision** | PyTorch, OpenCV, EasyOCR, PyMuPDF, Tesseract, BM25, FastEmbed, Ollama, Zod, Anthropic SDK v2, MCP v2, Hybrid RAG (RRF), LLM Evaluation &amp; Guardrails |
| **Backend &amp; Web** | FastAPI, Pydantic v2, Flask, Django, Next.js 15, Waitress, REST APIs, Tailwind CSS, HTML5 / CSS3 |
| **Data, Infra &amp; Testing** | PostgreSQL, MySQL, SQLite, Redis, Qdrant, Docker, OpenTelemetry, Git, GitHub, GitHub Actions, Ruff, `pytest` |

---


## Achievements

<div align="center">

<!-- GitHub Achievements -->
<a href="https://github.com/Mxyur05"><img src="https://img.shields.io/badge/GitHub-Pull%20Shark-0c4a6e?style=flat-square&amp;labelColor=0d1117&amp;logo=github&amp;logoColor=38bdf8" alt="Pull Shark" /></a>
<a href="https://github.com/Mxyur05"><img src="https://img.shields.io/badge/GitHub-YOLO-0c4a6e?style=flat-square&amp;labelColor=0d1117&amp;logo=github&amp;logoColor=38bdf8" alt="YOLO" /></a>
<a href="https://github.com/Mxyur05"><img src="https://img.shields.io/badge/GitHub-Quickdraw-0c4a6e?style=flat-square&amp;labelColor=0d1117&amp;logo=github&amp;logoColor=38bdf8" alt="Quickdraw" /></a>

<br />

<!-- AI, LLM & Applied AI -->
<a href="https://url8792.mail.anthropic.com/ls/click?upn=u001.rFcAmKXLOm9u6wLRWHIUYb64RDOD-2FvQs7cuOHFX1iGqySrqzPOeKEkY3iaO6sII0XOH-2FlQdX3qQ0DfJyc-2FMaJonEKrfraXa9OLPsneY44vs-3DvS3S_GEJy7B7kqGxu2cEYWjw94VIHVdHTl0rQegtv4-2BAuI846uRFp0CCEX4J4pvJsBuRCjRTtZGFPY6eaynRqxzzCsW-2FJNrffFPa9NLwSzt8Ftc-2F2-2F-2FPVBJ2Zyf6w6QEiHQ-2Bf6xO90EJ7aB7qXzOzM-2BRanB7PuOfbMZiQye7K4WoU66wvFC9xk-2FoiyLD97WqYPcwSwXud8EDtexMI6AJWrFZUCSed-2Bh-2BHUpPjo9RKFdPL22II7j9FB8fRp-2Fe4pB-2FpxPZSBKrZZLSbc1e985PsPa5fOcs5n5EnhLrVSn-2F0TPrNcBEQzzx10H-2F8eB55nPjCcCrasXQpB2KMBJCwXPIdBfsXtFXsQFFmrwFSxPQY5EqDGA2q7gliqVOutwzPasmPe4a5"><img src="https://img.shields.io/badge/Anthropic-Claude%20API-7c2d12?style=flat-square&amp;labelColor=0d1117&amp;logo=anthropic&amp;logoColor=fdba74" alt="Building with the Claude API" /></a>
<a href="https://url8792.mail.anthropic.com/ls/click?upn=u001.rFcAmKXLOm9u6wLRWHIUYb64RDOD-2FvQs7cuOHFX1iGrTwSfegCLDkWfWGB0tfnDJ-2BjL1MJSC6vmYus6kxMXcegIvMC9CjnaHXQum-2BlSTXiM-3D86EL_GEJy7B7kqGxu2cEYWjw94VIHVdHTl0rQegtv4-2BAuI846uRFp0CCEX4J4pvJsBuRCjRTtZGFPY6eaynRqxzzCsW-2FJNrffFPa9NLwSzt8Ftc-2F2-2F-2FPVBJ2Zyf6w6QEiHQ-2BfeKbAVp7uyPtrddIBR5RXYefHCxiC0bJDon9n-2B9Xnthm9XpRazmcnfcHryA95-2FaQCfYAdgh7invYoxQeuKlNAALSy4ZRXyyfU5Qh2Eb4d7jkWV94fxgU-2BV4FzGUrHZGcd9mtLZgaGBx-2F5p6YHvKK6SDZlGrykcx1pL1sEodh5xAuDGCcDPDYdeUPecaPRqVyWWV7zZaxGUlQnsKkO3Ky5cotmxR72wB9nbuTGomSrvdpIJtYd-2BKG5hKiVRtL23JqX"><img src="https://img.shields.io/badge/Anthropic-AI%20Fluency-7c2d12?style=flat-square&amp;labelColor=0d1117&amp;logo=anthropic&amp;logoColor=fdba74" alt="AI Fluency for Builders" /></a>
<img src="https://img.shields.io/badge/NVIDIA%20DLI-Diffusion%20Models-14532d?style=flat-square&amp;labelColor=0d1117&amp;logo=nvidia&amp;logoColor=86efac" alt="NVIDIA DLI - Generative AI with Diffusion Models (ID: TTLgT1FWTCu57Ig0N80uGA)" />
<img src="https://img.shields.io/badge/NVIDIA%20DLI-Jetson%20Nano%20AI-14532d?style=flat-square&amp;labelColor=0d1117&amp;logo=nvidia&amp;logoColor=86efac" alt="NVIDIA DLI - Getting Started with AI on Jetson Nano (ID: iCP1KsekSOe021E-Vx9V5g)" />

<br />

<!-- Google Cloud & AWS -->
<a href="https://media.geeksforgeeks.org/auth-certificates/1795804200/d57c80eb2b8c7b6fa760e94d1ba95a88.png"><img src="https://img.shields.io/badge/Google%20Cloud-Badge%20Rush%202026%20Winner-1e3a8a?style=flat-square&amp;labelColor=0d1117&amp;logo=googlecloud&amp;logoColor=93c5fd" alt="Google Cloud x GeeksforGeeks Badge Rush 2026 Winner" /></a>
<a href="https://www.credly.com/go/9aBCdOHGZDOk0sxsE5m2yQ"><img src="https://img.shields.io/badge/Google%20Cloud-Gemini%20Enterprise%20App-1e3a8a?style=flat-square&amp;labelColor=0d1117&amp;logo=googlecloud&amp;logoColor=93c5fd" alt="Create Your First Gemini Enterprise Application" /></a>
<a href="https://www.credly.com/go/IZqN73gWGsXTmBmu1vfQvg"><img src="https://img.shields.io/badge/Google%20Cloud-Compute%20Basics-1e3a8a?style=flat-square&amp;labelColor=0d1117&amp;logo=googlecloud&amp;logoColor=93c5fd" alt="The Basics of Google Cloud Compute" /></a>
<a href="https://www.credly.com/go/hzfr5w2MyTTjXv2IyTmcLw"><img src="https://img.shields.io/badge/Google%20Cloud-IAM%20%26%20Service%20Accounts-1e3a8a?style=flat-square&amp;labelColor=0d1117&amp;logo=googlecloud&amp;logoColor=93c5fd" alt="Configure Service Accounts and IAM Roles" /></a>
<a href="https://www.credly.com/go/dBbUB5qznIElfp57Ld5SmQ"><img src="https://img.shields.io/badge/Google%20Cloud-Speech%20%26%20Language%20APIs-1e3a8a?style=flat-square&amp;labelColor=0d1117&amp;logo=googlecloud&amp;logoColor=93c5fd" alt="Implement Speech and Language Solutions" /></a>
<a href="https://www.credly.com/go/LOrLVC49eq0GmNbSK8RQ0w"><img src="https://img.shields.io/badge/Google%20Cloud-Cloud%20Vision%20API-1e3a8a?style=flat-square&amp;labelColor=0d1117&amp;logo=googlecloud&amp;logoColor=93c5fd" alt="Analyze Images with the Cloud Vision API" /></a>
<a href="https://certificate.codevipassana.dev/"><img src="https://img.shields.io/badge/Google-Code%20Vipassana%20S16-1e3a8a?style=flat-square&amp;labelColor=0d1117&amp;logo=google&amp;logoColor=93c5fd" alt="Code Vipassana Season 16" /></a>
<a href="https://www.credly.com/go/DKLY3CCr"><img src="https://img.shields.io/badge/AWS%20Academy-Cloud%20Foundations-78350f?style=flat-square&amp;labelColor=0d1117" alt="AWS Academy Graduate - Cloud Foundations" /></a>

<br />

<!-- Hackathons & AI/ML Programs -->
<a href="https://github.com/Mxyur05/campaign-budget-agent"><img src="https://img.shields.io/badge/HackerRank-Orchestrate%20Dec'26-14532d?style=flat-square&amp;labelColor=0d1117&amp;logo=hackerrank&amp;logoColor=4ade80" alt="HackerRank Orchestrate Dec 2026" /></a>
<a href="https://drive.google.com/file/d/1BPCIrrXlI8sl8JSNMguvo5qnPCgB-vxR/view?usp=drivesdk"><img src="https://img.shields.io/badge/Honeywell-Future%20Skills%20AI%20(80h)-7f1d1d?style=flat-square&amp;labelColor=0d1117" alt="Honeywell Future Skills Edge Program - AI" /></a>
<a href="https://aicte-internship.eduskillsfoundation.org/"><img src="https://img.shields.io/badge/AICTE--EduSkills-GenAI%20%7C%20DL%20%7C%20LLMs-0f766e?style=flat-square&amp;labelColor=0d1117" alt="AICTE-EduSkills Virtual Internships (GenAI, DL & LLMs)" /></a>

</div>

<details open>
<summary><b>Credential details, dates & verification IDs</b></summary>

- **Anthropic (Claude Academy):** Building with the Claude API (Dec 2026) · AI Fluency for Builders (Nov 2026)
- **NVIDIA DLI:** Generative AI with Diffusion Models (`TTLgT1FWTCu57Ig0N80uGA`) · Getting Started with AI on Jetson Nano (`iCP1KsekSOe021E-Vx9V5g`)
- **Google Cloud:** [Badge Rush 2026 Winner](https://media.geeksforgeeks.org/auth-certificates/1795804200/d57c80eb2b8c7b6fa760e94d1ba95a88.png) · 5 Verified Skill Badges ([Gemini Enterprise App](https://www.credly.com/go/9aBCdOHGZDOk0sxsE5m2yQ), [Compute Basics](https://www.credly.com/go/IZqN73gWGsXTmBmu1vfQvg), [IAM & Service Accounts](https://www.credly.com/go/hzfr5w2MyTTjXv2IyTmcLw), [Speech & Language APIs](https://www.credly.com/go/dBbUB5qznIElfp57Ld5SmQ), [Cloud Vision API](https://www.credly.com/go/LOrLVC49eq0GmNbSK8RQ0w)) · [Code Vipassana S16](https://certificate.codevipassana.dev/)
- **AWS Academy:** [Cloud Foundations – Training Badge](https://www.credly.com/go/DKLY3CCr) (20 hrs, Mar 2026)
- **Competitions:** HackerRank Orchestrate Dec '26 ([Campaign Budget Allocation Agent](https://github.com/Mxyur05/campaign-budget-agent)) · Gemini for Bharat Challenge (AI Career Saathi)
- **AI/ML Programs:** AICTE–EduSkills Virtual Internships (GenAI, DL & LLMs, Grade O) · Honeywell Future Skills Edge AI (80 hrs)

</details>


---

### GitHub Activity

<div align="center">
  <img height="155" src="https://github-stats-extended.vercel.app/api?username=Mxyur05&show_icons=true&hide_rank=true&hide_border=false&bg_color=050a0e&border_color=1e293b&title_color=38bdf8&icon_color=38bdf8&text_color=cbd5e1&v=202701021802" alt="Mxyur05 GitHub Stats" />
  <img height="155" src="https://github-stats-extended.vercel.app/api/top-langs/?username=Mxyur05&layout=compact&langs_count=6&hide_border=false&bg_color=050a0e&border_color=1e293b&title_color=38bdf8&text_color=cbd5e1&v=202701021802" alt="Mxyur05 Top Languages" />
</div>

<div align="center">
  <img src="https://streak-stats.demolab.com?user=Mxyur05&hide_border=false&background=050A0E&border=1E293B&stroke=1E293B&ring=38BDF8&fire=38BDF8&currStreakNum=F8FAFC&sideNums=F8FAFC&currStreakLabel=38BDF8&sideLabels=94A3B8&dates=64748B&v=202701021802" alt="Mxyur05 GitHub Streak" />
</div>

---

### Contributions

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Mxyur05/Mxyur05/output/github-contribution-grid-snake-dark.svg?v=202701021802" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Mxyur05/Mxyur05/output/github-contribution-grid-snake.svg?v=202701021802" />
    <img alt="GitHub contribution grid snake animation" src="https://raw.githubusercontent.com/Mxyur05/Mxyur05/output/github-contribution-grid-snake.svg?v=202701021802" />
  </picture>
</div>
