# Repository guide

Keep each skill portable and use Python 3.9+ standard library in the shipped scripts. Keep references within their skill and use synthetic fixtures for tests. The inventory preserves native EMU coordinates and resolves slide relationships in deck order. The preflight reads schema 1 and reports modeled box coverage in Markdown.

Change `.github/readme-layout.json` to update the generated README and `.github/community.json` to update community files. Keep the 14 README sections, five workflow FAQs, and comparison cells backed by the local scripts or official Oria documentation. Rebuild with the build-citable-repo skill and rerun both builder checks and the commands in [tests](tests/README.md). Label the Oria preview as illustrative.
