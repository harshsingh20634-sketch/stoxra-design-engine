# Page design workflow

Use this workflow for new pages and redesigns. It is a documented process, not an automatic runner or a bundle of installed skills. Apply the user's current requirements and preserve explicitly protected elements.

## 1. Establish the page brief
Record topic, audience, purpose, page family, intended URL, primary call to action, required facts, asset requirements and delivery destination. Resolve blocking unknowns; use reasonable stated assumptions for reversible choices.

## 2. Read approved references
Read the approved prior page and current header, footer, logos, typography and layouts. For STOXRA Algo Strategies pages, preserve the approved Page #5 approach unless the user requests a change: topic-specific hero, separate section images beside text, substantial plain-language content and relevant interactive tools. Use reference designs for patterns, not copied code or assets.

## 3. Discover and select resources
Read catalog.json and select only the relevant template, section, motion, chart and calculator IDs. Read their dependencies. Record the repository commit. Discover installed S/R/M skills only when needed; report actual access and execution. This repository does not install those skills.

## 4. Research and outline
Use authoritative current sources for claims that need verification. Record source links and dates. Distinguish fictional examples from real observations; never invent prices, market data, results or product capabilities. Outline the main answer, explanation, examples, interactive tool, risks, FAQs and next step.

## 5. Plan the visual story
Choose a topic-specific hero and separate supporting visuals for relevant sections. Write a section-to-image mapping. Use approved logos and authentic product screenshots where required. Keep headings readable, images at their intended aspect ratio and full screenshots uncropped. Use purple, white, black and orange according to the approved brand; communicate profit and loss with labels and signs as well as color.

## 6. Prepare and verify assets
Generate or source each required asset with suitable rights. Follow the user's authorised gallery-first workflow: upload assets to the Blog Manager media gallery, retrieve actual URLs, and verify the saved asset and rendered image load before inserting URLs into the page. Record placement, alt text and asset URL. Do not guess gallery URLs. Avoid base64 images unless explicitly requested and verified compatible with actual CMS limits. If a transfer fails, diagnose it and report the precise blocker.

## 7. Design the interactive tool
Choose a small number of topic-relevant tools; prefer a unified calculator when several controls serve one objective. Specify inputs, units, formulas, assumptions, defaults, validation and expected results before implementation. Check ordinary cases and meaningful boundaries independently, including zero denominators and invalid values. Do not present deterministic forecasts or guaranteed returns.

## 8. Assemble the page
Write substantial topic-specific content in simple language. Compose responsive sections with side-by-side text and separate images where appropriate. Preserve the approved header, footer and URL. Add finite purposeful motion, visible keyboard focus and reduced-motion support. Include accurate metadata, logical headings, useful links and source-backed FAQs. When changing generated repository examples, edit tools/build.py definitions or the relevant source, then rebuild; do not rely only on edits to generated outputs.

## 9. Adapt to the delivery environment
For Blog Manager, inspect its current component and field limits. Scope CSS and JavaScript, avoid duplicate roots and IDs, remove local gallery links, and replace fictional demo text and assets. Verify scripts and controls in an actual rendered environment. A local working page is not proof of CMS compatibility. Never put credentials or proprietary skill packages into a public repository.

## 10. Check the exact saved revision
Check desktop and mobile reflow, readable text and contrast, hero and section images, full image framing, header/footer, navigation, buttons, keyboard use, reduced motion, calculator results and error states, metadata, FAQs and sources. Run repository tests when repository code changes affect them. For page edits, run checks appropriate to the changes. Fix defects and repeat affected checks; record results and limitations without claiming unperformed tests.

## 11. Deliver a working preview
Provide a downloadable HTML preview or a verified accessible preview URL in the chat. Test the exact file or URL delivered. Do not substitute an inaccessible article URL for a preview. Identify material remaining blockers. Obtain the user's design approval before publishing; do not repeatedly request permission for already-authorised preparation or corrections.

## 12. Publish and verify
After explicit publishing authorisation, submit the approved revision through the supported publishing workflow. If Blog Manager requires a separate approval step, report its actual state. Check the public URL, saved images, content, interactions and responsive layout. Report published only after observing public status; distinguish draft, pending approval, preview and live.

## Review checklist

- [ ] Brief and approved reference recorded
- [ ] Relevant catalog IDs, dependencies and commit recorded
- [ ] Claims and financial examples checked
- [ ] Topic-specific hero and separate section images prepared
- [ ] Gallery URLs and actual rendered image loads verified
- [ ] Approved header, footer, branding and URL preserved
- [ ] Topic-relevant interactive tool and boundary checks completed
- [ ] Responsive layout, accessibility and links checked
- [ ] Exact preview delivered and accessible
- [ ] User approved the revision for publication
- [ ] Publishing state and public URL verified

## Reusable prompt

> Use the STOXRA Design Engine repository and docs/PAGE-DESIGN-WORKFLOW.md. Topic: [topic]. Audience: [audience]. Reference page: [approved URL or file]. Destination: [preview / Blog Manager]. Preserve the approved header, footer, logos, brand and protected URL. Select relevant catalog resources and actually available skills. Research claims, create substantial plain-language content, topic-specific hero and separate section images, and a simple relevant interactive tool. Follow the authorised gallery-first image process, verify all saved assets, test the exact page on desktop and mobile, correct defects and provide a working downloadable HTML preview in chat. Wait for my design approval before publishing. Report actual results and blockers.
