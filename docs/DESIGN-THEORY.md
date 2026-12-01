# Design and implementation playbook

## Purpose and selection
Start with the reader's task: understand, compare, explore, evaluate, or complete a step. Choose one primary page goal and a suitable template, not a competitor imitation. One page may combine a cinematic opening, editorial story, analytical workspace, and educational tool only when that combination serves the task. Preserve explicitly approved headers, footers, URLs and protected elements on revisions.

| Page family | Pattern choice | Implementation | Verification |
|---|---|---|---|
| Educational article / glossary | editorial, early answer, progressive detail | short paragraphs, section links, diagrams, FAQ | factual sources, definitions, readable mobile text |
| Product / feature landing | cinematic or split hero, product journey, bento | verified product screenshots, capability cards, truthful CTA | actual capabilities, asset provenance, links |
| Pricing / competitor comparison | aligned criteria and total costs | comparable table, fixed-period calculator, terms | equal periods, full charges, no fake discount |
| Analytical / market / dashboard | common scales, compact controls | SVG, clear legends, data table, signed values | labels, scale, as-of, source, missing-data handling |
| Trading strategy / calculator | one controlled learning objective | labels, inputs, output, formula, adverse cases | independent expected calculations, boundary cases |
| Tutorial / onboarding | ordered workflow, user-paced progress | native details, checklist, authentic screenshots | prerequisite clarity, keyboard, no unintended enrollment |
| Story-led / cinematic | meaningful photographic hero and supporting images | visual hierarchy, generous space, optional motion, normal scroll | contrast over real photos, no clipped content, reduced motion |
| Program / campaign | rule comparison, journey timeline | clear terms and voluntary next step | verify every claim; no fake social proof, countdowns or guarantees |
| Documentation / support (planned composition) | side index and plain content | use editorial + FAQ + step timeline | searchable headings and links |
| E-commerce, portfolio, news, community, service, event (future templates) | task-first information architecture | adapt sections only after requirements and domain review | checkout/security, privacy, moderation or other domain checks as applicable |

## Visual system
- Purple #6E37EE: primary brand primitive. Orange #FF793D: actions and meaningful highlights; dark text on orange. White and dark ink are grounding surfaces. Colors do not have universal emotional meanings. Use R003 contrast verification for each rendered state and theme. Profit/loss use signs and labels, not color alone; candidate semantic colors are theme-specific.
- Use system typography in these examples, fluid headings via clamp(), readable prose at a moderate line length, logical heading levels and tabular numeric output. Match the actual approved STOXRA font for production; do not infer a font from a screenshot. Typography sizes are defaults, not mandatory psychology findings.
- Use a responsive grid, consistent spacing and nearby grouping. Distinct sections may alternate split, full-width and modular layouts. Keep a full-width title when a section's image sits alongside text. Use object-fit:contain when full screenshots or diagrams matter; test crop and aspect ratio for photos.
- Prefer unique, topic-relevant hero photography plus separate supporting images. Image assets in this public release are original SVG data illustrations only. Production requires verified generated or licensed photos, appropriate alt text and actual media availability. Do not invent official logos or copy competitor screenshots.
- Animation should explain a state change or guide focus. Use finite effects, no autoplay, no hidden essential content, no deliberate flashing. Support reduced motion; mobile/keyboard users must have equal access. Do not animate prices in a way that suggests real-time data. A single visual effect may be enough; test on slower devices.
- Interaction: label every input; show assumptions and invalid states; announce outputs; use a visible reset and keyboard focus. For charts provide exact values or a table. No real trades, submissions or external network requests in examples.

## Content and psychology
R001: audience goals and cognitive load; R002: visual grouping and chart perception; R003: accessible color roles; R004: attention and motion; R005: verified brand assets; R006: answer-first narrative and claims; R007: fair decisions. Apply only relevant skills and record actual access. No claimed psychological diagnoses or guaranteed attention/conversion increases. Measure task completion, comprehension and voluntary next steps with consented research.

## Engineering and delivery
Use HTML semantics, scoped CSS under .sde, vanilla JS in a closure, unique IDs when assembling repeated sections, and no network dependency. Repository templates are JSON recipes and fragments; build.py generates standalone demos. The output is a local prototype, not directly approved CMS code. Extract body markup, CSS and JS separately for Blog Manager, remove local gallery links, replace dummy content with verified sources/assets, wrap only one .sde root, scope CSS, remove the global :root token selector, and adapt to current component catalogue and limits. Re-test exact saved revision in an actual rendered environment. Inert previews do not execute JavaScript. Upload public media only when authorized; verify actual URLs and rights; do not embed private assets. Publication requires separate authorization and manager approval.

## SEO and quality
Produce a unique descriptive title, useful main answer, structured headings, accurate metadata, relevant verified links, responsive content and sources/date for financial facts. No fabricated reviews or unsupported schema markup, no duplicate pages or mass-generated search spam. Demo pages deliberately use noindex; remove only for approved production. Internal target 90/100 with zero critical defects, but tests in this release are narrower than full compliance. Check keyboard, contrast, mobile reflow, reduced motion, calculations, claims, images, link targets and scope preservation. Use S006/S019/S022 for independent review and regressions. Never report a preview as published.
