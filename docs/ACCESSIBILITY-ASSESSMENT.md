# WCAG 2.2 AA accessibility assessment

Assessment date: 2026-11-28. Status: **developer self-assessment only; not independent certification or a conformance claim**. WCAG 2.2 is the applicable W3C Recommendation: <https://www.w3.org/TR/WCAG22/>.

## Checks performed

- Source review found semantic headings, form labels/legends, status roles, alternative text on many instructional images, `lang`/responsive viewport declarations, visible `:focus-visible` styling, and keyboard-reachable native controls.
- Existing automated tests confirmed critical pages and local assets render without an internet connection.
- Manual browser/assistive-technology testing, formal contrast measurement, zoom/reflow testing, and testing with disabled motion were not completed in this environment.

## Findings

| WCAG area | Assessment | Notes |
| --- | --- | --- |
| 1.1 Text alternatives | Partial | Many images have text alternatives; decorative assets are often hidden. A page-by-page review of every SVG/illustration remains needed. |
| 1.2 Time-based media | Partial | Some bundled videos have captions; coverage, transcript quality, and audio description have not been independently verified. |
| 1.3 Structure and relationships | Partial | Native forms, fieldsets, headings, and lists are present. Complex dynamic lesson stages need screen-reader testing. |
| 1.4 Contrast, reflow, text spacing | Unverified | Visual inspection is insufficient; measure all foreground/background and UI-component combinations at AA thresholds and test 320 CSS px/reflow. |
| 2.1 Keyboard | Partial | Native interactive controls are keyboard reachable by source review. Custom activities, modal/panel behavior, and iframe simulations need manual keyboard testing. |
| 2.4 Navigation/focus | Partial | Titles and focus styling exist. Verify skip links, focus order, focus not obscured, and current-page state on every route. |
| 2.5 Pointer/target size | Unverified | Review all small icon and activity targets against WCAG 2.2 target-size criteria. |
| 3.2/3.3 Understandable/forms | Partial | Labels, required inputs, feedback/status messages, and CSRF failure messages exist. Validate error identification and recovery with real keyboard/screen-reader users. |
| 4.1 Robustness | Partial | Templates use native elements and ARIA roles. Validate with NVDA/Firefox, VoiceOver/Safari, and a browser accessibility tree. |

## Required next tests before any AA statement

1. Run automated checks such as axe-core or Pa11y against authenticated and guest routes.
2. Test keyboard-only flows: entry, onboarding, login, teacher assignment, student submission, search, all interactive lessons, and Ask Edge.
3. Test screen-reader announcements and focus management using at least two browser/assistive-technology combinations.
4. Measure contrast and non-text contrast from computed styles.
5. Test 200%/400% zoom, 320 CSS-pixel reflow, touch targets, and reduced-motion behavior.
6. Test captions/transcripts and Arabic/English language metadata on supplied media.

No defects were changed as part of this documentation-only assessment because a verified reproduction was not available.
