# EmpowerEd illustration system

Use this guide for future EmpowerEd graphics. The user explicitly wants this visual identity preserved.

## Source of truth
- templates/workshop_art.html: original card SVGs, viewBox 0 0 320 156.
- static/workshops.css: background colours and card treatment.
- export-illustrations.py: exports standalone coloured and transparent copies.
- static/brand/: original supplied logos, preserved.
- static/fonts/: Manrope font, bundled locally under OFL.

## Drawing language
Simple geometric forms, rounded corners, clear silhouettes, generous empty space, and one recognisable learning action. Use original SVG paths and shapes rather than stock emoji. Avoid ornamental complexity and photorealism. Artwork must remain clear at 250 px wide.

Primary blue #2c8bf6, ink #152744, pale blue #EDF3FF. Supporting palettes: planning purple #7353B6 / #F0EBF8; budgets green #2C896F / #E6F3ED; stories orange #C67B41 / #FCF0E5; coding indigo #5864CB / #EEEFFB. Use white inset shapes and muted connecting lines. Typical strokes 3–7 units, round caps and joins. Default SVG fill="none"; set fills deliberately.

## Composition
Place the drawing in a 320 × 156 coordinate space. Keep about 20 units of breathing room. Show a process or relationship: checked evidence, ascending steps, balanced costs, code becoming a page, a three-part story, or a traced route. Keep most words outside the SVG in accessible page text. Mark purely decorative art aria-hidden; meaningful diagrams need a title/description or a matching explanation. Do not use colour as the only way to communicate a result.

## Motion
Animate a meaningful part: reveal a check, grow the steps, type a line, advance a timeline, trace a route. Use gentle easing and small movement; respect reduced-motion preferences in the app. Never require an animation to understand the content. The separate promo source is in work/promo.js and the downloadable promo pack.

## Outside content
EmpowerEd branding belongs on the containing lesson, navigation, introduction and original supporting illustrations. Preserve provider attribution and item-specific licenses. Do not remove another creator's trademark or imply partnership. A provider simulation remains identifiable as their simulation inside the EmpowerEd lesson.

## Check before shipping
Inspect at phone and desktop sizes, verify labels fit, check stroke visibility, confirm no accidental black fills, and confirm every asset is served locally. New exports do not automatically replace the source SVG in templates.

## Entry and onboarding illustrations
`templates/entry_art.html` holds the original blue teacher dashboard, learning steps, exploration cards and feedback scenes. Use #2c8bf6 with #DBE9FF, #EDF3FF, white inset cards and rounded strokes. Entry pages extend `access_base.html` and use only `access.css` to avoid app shell style collisions. Walkthrough steps are server-rendered links and forms; do not replace them with JavaScript-only controls.
