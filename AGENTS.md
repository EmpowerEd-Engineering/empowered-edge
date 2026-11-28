# EmpowerEd Edge project guidance

For any new illustration or visual change, read ILLUSTRATION-STYLE.md and inspect templates/workshop_art.html. Preserve the user's original geometric SVG illustration style, locally bundled Manrope font, and primary blue #2563EB.

Keep learning content and required media usable offline. Preserve provider attribution and item-specific licenses; the EmpowerEd page wrapper is not a claim of ownership of third-party content. New learning paths live in content/learning-paths.json; source records live in content/source-pack.json.

Preserve data/ and teacher credentials. Test migrations and learner isolation with temporary databases before restarting the live server. Do not start a second server on port 8080. Learner assignments and progress belong to this Edge, not a global synchronized service.

## Owner approval and backups
Preserve the current Edge layout. Before UI changes, create and verify a dated backup in Backups with restoration instructions. Broad redesigns require explicit owner approval. Keep website changes separate from Edge.
