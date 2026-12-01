# STOXRA Design Engine — v0.1.0

An original finance-first, dependency-free website design starter library. Combines a task-oriented design theory with reusable HTML/CSS/JS, a searchable static gallery, and a proposed integration route for STOXRA Intelligence OS.

**Open `index.html`** after extracting the complete repository, or serve locally with `python -m http.server 8000` and visit `http://localhost:8000`. Browse 10 complete demo page layouts, 12 section components, 15 motion effects, 4 calculators and 3 chart types (44 catalog entries). All examples use fictional data and text-only branding. No actual product claims or live trading.

## Page design steps
Follow the [step-by-step page design workflow](docs/PAGE-DESIGN-WORKFLOW.md), including the review checklist and reusable prompt. It covers brief, references, resource selection, research, imagery, calculators, assembly, CMS adaptation, quality checks, preview approval and verified publication.

## Sources and workflow
- [Reference study](docs/REFERENCE-BRIEF.md): Groww, Upstox, TradingView, FundedNext, Dhan.
- [Design theory and implementation](docs/DESIGN-THEORY.md): visual hierarchy, typography, color, motion, UX, storytelling, SEO and technical safeguards.
- [Skill integration](docs/INTEGRATION.md): proposed mapping to all 33 existing skills.
- [Catalog](catalog.json): stable IDs, file paths, dependencies and skill roles.
- `design-system/`: token and CSS sources; `financial/math.js`: pure math; `animations/effects.js`: original finite effects; `tools/runtime.js`: interactions.
- `tools/build.py`: source of demo markup/recipes; `components/`, `financial/*.html`, `templates/`, `dist/` and `index.html`: generated artifacts. Edit generator definitions to persist changes.

## Rebuild and test
`python tools/build.py` then `node --test tests/math.test.js` and `python tests/catalog_test.py`. Browser tests require Python Playwright and Chromium; run `python tests/browser_test.py` (set CHROMIUM_PATH if needed). No external libraries are loaded by the demo pages. See test report for exact results and limitations.

## Reuse and publish
These are a starter library, not a comprehensive implementation of every website category. License proposed: MIT for original repository code and documentation, subject to owner's review. No third-party assets, company secrets or existing proprietary skill archives are included. Brand names remain the property of their owners. The extracted source is available in this public repository. Review the LICENSE and asset rights before reuse. Do not push to unrelated repositories.

## Roadmap
Expand after real production pilots: visual gallery thumbnails, verified photographic asset pipeline, more section variations, actual scroll-driven effects and interactive chart controls, template assembler, accessibility and performance testing, CMS-specific adapter and revision-bound production evidence. No performance or conversion guarantees.
