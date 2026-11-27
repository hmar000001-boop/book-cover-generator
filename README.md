# Reliable AI Agents — KDP Cover Generator

This project generates the full KDP cover spread for:

**Reliable AI Agents: Architecture and Implementation**

Subtitle:

**Memory, Planning, and Recovery for Production Systems Using Java, LangChain4j, and LangGraph4j**

The existing cover layout, typography hierarchy, colors, circuit treatment, spine structure, and back-cover zones are retained. The requested content changes are:

- `VOLUME X` is removed.
- The volume badge is replaced with the series name: `From LLMs to Agent Ecosystems`.
- The title and subtitle are updated for this book.
- The KDP template dimensions are updated to the supplied measurements.

## Template dimensions

- Full spread: 18.698" × 11.250"
- Book trim: 8.5" × 11"
- Spine: 1.448"
- Outer bleed: 0.125"
- Render resolution: 600 DPI
- PNG output: 11219 × 6750 px

## Local run

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Install the Poppins font family and make it available to Pillow, then run:

```bash
python cover_generator.py
```

Generated files are written to `output/`.

## GitHub Actions

The workflow is:

`.github/workflows/generate-covers.yml`

It runs on `workflow_dispatch` and whenever the cover generator, requirements, or workflow changes. The workflow downloads the Poppins family from the Google Fonts repository at build time, installs Python dependencies, generates the PNG/PDF, validates the PNG dimensions, and uploads both files as a GitHub Actions artifact named `reliable-ai-agents-cover`. The font binaries are intentionally not included in this ZIP.
