# Local test report

27 arithmetic cases, 7 catalogue checks, 43 Chromium tests passed. One separate portable gallery smoke test passed. Browser tests used in-memory rendering, external requests blocked in primary suite. CI workflow supplied but not run on GitHub.

Not tested: full WCAG conformance, actual CMS runtime, photo rights, performance budgets, actual audience behavior, deployed GitHub Pages and native skill interoperability.

## Arithmetic
  ...
1..27
# tests 27
# suites 0
# pass 27
# fail 0
# cancelled 0
# skipped 0
# todo 0
# duration_ms 78.217786

## Catalogue
test_category_counts (__main__.Catalog.test_category_counts) ... ok
test_count (__main__.Catalog.test_count) ... ok
test_no_external_scripts (__main__.Catalog.test_no_external_scripts) ... ok
test_no_private_packages (__main__.Catalog.test_no_private_packages) ... ok
test_paths (__main__.Catalog.test_paths) ... ok
test_recipes (__main__.Catalog.test_recipes) ... ok
test_unique (__main__.Catalog.test_unique) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.004s

OK

## Browser
test_all_effects (__main__.Browser.test_all_effects) ... ok
test_compound (__main__.Browser.test_compound) ... ok
test_cost (__main__.Browser.test_cost) ... ok
test_faq_keyboard (__main__.Browser.test_faq_keyboard) ... ok
test_gallery_filter (__main__.Browser.test_gallery_filter) ... ok
test_keyboard_focus (__main__.Browser.test_keyboard_focus) ... ok
test_layout_calculator_hub_1440 (__main__.Browser.test_layout_calculator_hub_1440) ... ok
test_layout_calculator_hub_320 (__main__.Browser.test_layout_calculator_hub_320) ... ok
test_layout_calculator_hub_768 (__main__.Browser.test_layout_calculator_hub_768) ... ok
test_layout_learning_guide_1440 (__main__.Browser.test_layout_learning_guide_1440) ... ok
test_layout_learning_guide_320 (__main__.Browser.test_layout_learning_guide_320) ... ok
test_layout_learning_guide_768 (__main__.Browser.test_layout_learning_guide_768) ... ok
test_layout_market_workspace_1440 (__main__.Browser.test_layout_market_workspace_1440) ... ok
test_layout_market_workspace_320 (__main__.Browser.test_layout_market_workspace_320) ... ok
test_layout_market_workspace_768 (__main__.Browser.test_layout_market_workspace_768) ... ok
test_layout_onboarding_1440 (__main__.Browser.test_layout_onboarding_1440) ... ok
test_layout_onboarding_320 (__main__.Browser.test_layout_onboarding_320) ... ok
test_layout_onboarding_768 (__main__.Browser.test_layout_onboarding_768) ... ok
test_layout_pricing_comparison_1440 (__main__.Browser.test_layout_pricing_comparison_1440) ... ok
test_layout_pricing_comparison_320 (__main__.Browser.test_layout_pricing_comparison_320) ... ok
test_layout_pricing_comparison_768 (__main__.Browser.test_layout_pricing_comparison_768) ... ok
test_layout_product_landing_1440 (__main__.Browser.test_layout_product_landing_1440) ... ok
test_layout_product_landing_320 (__main__.Browser.test_layout_product_landing_320) ... ok
test_layout_product_landing_768 (__main__.Browser.test_layout_product_landing_768) ... ok
test_layout_program_overview_1440 (__main__.Browser.test_layout_program_overview_1440) ... ok
test_layout_program_overview_320 (__main__.Browser.test_layout_program_overview_320) ... ok
test_layout_program_overview_768 (__main__.Browser.test_layout_program_overview_768) ... ok
test_layout_risk_workshop_1440 (__main__.Browser.test_layout_risk_workshop_1440) ... ok
test_layout_risk_workshop_320 (__main__.Browser.test_layout_risk_workshop_320) ... ok
test_layout_risk_workshop_768 (__main__.Browser.test_layout_risk_workshop_768) ... ok
test_layout_scrollytelling_1440 (__main__.Browser.test_layout_scrollytelling_1440) ... ok
test_layout_scrollytelling_320 (__main__.Browser.test_layout_scrollytelling_320) ... ok
test_layout_scrollytelling_768 (__main__.Browser.test_layout_scrollytelling_768) ... ok
test_layout_strategy_studio_1440 (__main__.Browser.test_layout_strategy_studio_1440) ... ok
test_layout_strategy_studio_320 (__main__.Browser.test_layout_strategy_studio_320) ... ok
test_layout_strategy_studio_768 (__main__.Browser.test_layout_strategy_studio_768) ... ok
test_no_js_risk (__main__.Browser.test_no_js_risk) ... ok
test_payoff (__main__.Browser.test_payoff) ... ok
test_reduced_motion (__main__.Browser.test_reduced_motion) ... ok
test_replay (__main__.Browser.test_replay) ... ok
test_risk (__main__.Browser.test_risk) ... ok
test_stop (__main__.Browser.test_stop) ... ok
test_theme (__main__.Browser.test_theme) ... ok

----------------------------------------------------------------------
Ran 43 tests in 7.274s

OK
