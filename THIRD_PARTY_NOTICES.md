# Third-party notices and attribution register

This file records known third-party components. It does not relicense them. Every distributed content pack must retain its item-specific notice and full license text when required.

## Runtime software

| Component | Version | License recorded by package metadata |
| --- | ---: | --- |
| Flask | 3.1.2 | BSD-3-Clause |
| Werkzeug | 3.1.3 | BSD-3-Clause |
| Jinja2 | 3.1.6 | BSD-3-Clause |
| MarkupSafe | 3.0.3 | BSD-3-Clause |
| itsdangerous | 2.2.0 | BSD-3-Clause |
| click | 8.1.8 | BSD-3-Clause |
| blinker | 1.9.0 | MIT |
| waitress | 3.0.2 | ZPL-2.1 |
| colorama (Windows only) | 0.4.6 | BSD-style |

Dependencies are installed from `requirements.txt`, not bundled as copied source. The release SBOM is in `sbom/`; downstream distributors must preserve applicable dependency notices and regenerate an SBOM for their built environment.

## Fonts and documentation

- Manrope Variable: SIL Open Font License 1.1; see `static/fonts/OFL.txt`.
- Python tutorial excerpt: Copyright Python Software Foundation; PSF License Version 2 in `content/python-license.txt`; code examples also 0BSD as noted by Python.

## Educational content requiring separate terms

- PhET Interactive Simulations: `fractions-sim.html` declares CC BY 4.0; `ohms-sim.html` and `circuit-sim.html` declare CC BY-NC 4.0. Preserve their embedded notices, required attribution, and any third-party licenses inside each simulation.
- Khan Academy video/caption materials distributed through Kolibri: source records list CC BY-NC-SA. Preserve item-level credits and confirm redistribution status from the originating channel before public distribution.
- OpenStax adaptations/catalog references: CC BY-NC-SA 4.0. Retain attribution, noncommercial and ShareAlike terms.
- Global Digital Library `Add to 5`: catalog metadata record alone does not establish rights for the questions/activity; the material is quarantined from any proposed public package pending verification.

This public clean-core release excludes simulations, video/caption media, source packs, and illustration-library assets whose distribution status is separately licensed, restricted, or unresolved. See `content-packs/registry.json` for checksums, verification state, and distribution decisions.
