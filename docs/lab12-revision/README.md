# Lab 12 after the final Lab 11 calculator revision

The calculator in `lab12/` uses the same `js/widget.js` as the final Lab 11 version. The separate submission copy in `Lab_12/Website` has been synchronized with it. The local Tailwind build was rerun so `sm:grid-cols-3`, used by the new calculator fields, is present in the generated CSS.

## Lighthouse, mobile navigation audit

All three reports use Lighthouse CLI 13.7.0, Navigation mode, mobile emulation (412 × 823 px, device scale 1.75), simulated throttling, and the Performance, Accessibility, Best Practices and SEO categories. The audit target is the locally served Lab 12 homepage at `http://127.0.0.1:8765/`. Lighthouse scores are estimates and can vary across runs.

| Stage | Performance | Accessibility | Best Practices | SEO | FCP | LCP | TBT | CLS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial audit, 2026-12-03 | 47 | 97 | 100 | 100 | 2.7 s | 8.4 s | 1,180 ms | 0.007 |
| After initial optimization, 2026-12-03 | 96 | 100 | 100 | 100 | 1.7 s | 2.2 s | 160 ms | 0.008 |
| After final calculator update, 2026-12-10 | 96 | 100 | 100 | 100 | 2.0 s | 2.2 s | 80 ms | 0 |

The original JSON and HTML reports for the first two stages remain in `Lab_12/Evidence/`; the third-stage full reports are `lighthouse_revised.report.json` and `.html` there. [The current Lighthouse screenshot](lighthouse_revised_summary.png) shows the third-stage scores and metrics.

## Verification

- 43/43 automated browser scenarios passed on the synchronized Lab 12 submission copy, including totals of 2,200 UAH and 44,080 UAH, invalid hidden overnight fields, individual lodging places, and the two-day equipment rental minimum. [Browser results](qa_revised_lab12_results.json).
- 12/12 source and asset checks passed: calculator code equality, local Tailwind CSS, WebP, `srcset` and `sizes`, SVG, ARIA markup, responsive viewport and QR target. [Asset results](revised_assets_results.json).
- The existing carousel, gallery and mobile menu browser regression passed without JavaScript page errors.
- The QR code decodes to the current GitHub Pages Lab 12 path: `https://sashakuchiv-cloud.github.io/Carpathian_Trails/lab12/`.

The Word report with the full evidence and screenshots is saved locally as `Lab_12/Report/Lab_12_Report_Revised.docx`. Physical smartphone, Safari and Samsung Internet tests were not performed.
