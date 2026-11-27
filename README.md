# Reliable AI Agents — 3 KDP Cover Proposals

This GitHub Actions project generates **three different cover layout/color proposals in one CI run** for:

**Reliable AI Agents: Architecture and Implementation**

Subtitle:

**Memory, Planning, and Recovery for Production Systems Using Java, LangChain4j, and LangGraph4j**

## Content changes

- The only series identity is **PRODUCTION AI ENGINEERING**.
- **From LLMs to Agent Ecosystems** has been removed completely.
- The title and subtitle have been re-laid out for stronger visibility and hierarchy.

## Three proposals

1. **Midnight Runtime** — graphite / electric mint / signal orange; execution, failure, and recovery graph.
2. **Blueprint System** — deep blueprint blue / cyan / amber; architectural drawing aesthetic.
3. **Control Room** — black / green / orange; production runtime dashboard aesthetic.

## KDP dimensions

- Full spread: **18.698" × 11.250"**
- Front/back trim: **8.5" × 11"**
- Spine: **1.448"**
- Outer bleed: **0.125"**
- Render resolution: **600 DPI**
- PNG dimensions: **11219 × 6750 px**

## GitHub Actions

Workflow:

`.github/workflows/generate-covers.yml`

Run it manually with **workflow_dispatch**. One workflow run produces:

- `reliable_ai_agents_proposal_1.png` + `.pdf`
- `reliable_ai_agents_proposal_2.png` + `.pdf`
- `reliable_ai_agents_proposal_3.png` + `.pdf`

All six files are uploaded together as the `reliable-ai-agents-cover-proposals` artifact.

Poppins font binaries are downloaded during CI and are not included in this ZIP.
