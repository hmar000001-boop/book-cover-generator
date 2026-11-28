# Reliable AI Agents — Cover Proposal Generator

Generates three text-focused KDP full-cover proposals in one GitHub Actions run.

## Book

**Series:** PRODUCTION AI ENGINEERING  
**Title:** Reliable AI Agents: Architecture and Implementation  
**Subtitle:** Memory, Planning, and Recovery for Production Systems Using Java, LangChain4j, and LangGraph4j

The previous `From LLMs to Agent Ecosystems` series line and all `VOLUME X` labels have been removed.

## KDP dimensions

- Full spread: **18.698 x 11.250 in**
- Trim: **8.5 x 11 in**
- Spine: **1.448 in**
- Bleed: **0.125 in**
- Output: **11219 x 6750 px @ 600 DPI**
- Barcode reservation: **2.000 x 1.200 in**

## Design requirements implemented

- Original generous margins/padding retained.
- No graphs, circuit boards, dashboards, or runtime illustrations.
- Title and subtitle are given substantially more visual weight.
- Three different color/style treatments are generated:
  1. Graphite + mint
  2. Deep blue + cyan
  3. Charcoal + coral
- Back cover geometry follows the original submitted layout. `ABOUT_BOOK` is intentionally empty until the final description is provided.
- Java/Duke and LangGraph branding are placed as restrained technology identifiers rather than as decorative graphics.

## Branding note

The workflow downloads the official LangGraph OSS lockup from LangChain's official brand-assets source. LangChain's brand guidance says to preserve the supplied lockup and clear space.

For Java, the workflow uses Duke, the open-source Java mascot, instead of the Java Coffee Cup logo. Oracle's current Java branding guidance states that the Coffee Cup requires a written commercial trademark license and recommends Duke for representing the Java ecosystem when that license is not available.

If you have authorization to use the Java Coffee Cup logo, replace `assets/duke.png` and the Java asset configuration with your authorized artwork without modifying the supplied logo.

## Run locally

```bash
pip install -r requirements.txt
python cover_generator.py
```

The CI workflow downloads the required Poppins fonts and official assets automatically.

## GitHub Actions output

One workflow run produces:

- `reliable_ai_agents_proposal_1.png`
- `reliable_ai_agents_proposal_1.pdf`
- `reliable_ai_agents_proposal_2.png`
- `reliable_ai_agents_proposal_2.pdf`
- `reliable_ai_agents_proposal_3.png`
- `reliable_ai_agents_proposal_3.pdf`
