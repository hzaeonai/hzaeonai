# Profile graphics

1. Audience and viewports: visitors to the GitHub profile; desktop 1440 × 900 and mobile 390 × 844.
2. Hierarchy: name and glass-bridge identity, one unbroken row of technology logos, then one public-activity overview with a 30-day trend. Existing pinned projects stay unchanged.
3. Format: GitHub-compatible README HTML, theme-specific SVGs, responsive picture sources and a native details section; no JavaScript on the public profile.
4. Direction: translucent architectural linework on cool drafting paper, with a lavender reconstruction segment matching the folded-frame Z.
5. Color and typography: ice-white / midnight navy surfaces, navy / off-white type, lavender as the single accent; system sans serif and tabular numbers. Public copy stays English, consistent with the existing profile.
6. Motion and data: hero and activity summary stay still. The contribution snake is optional and collapsed; reduced-motion support is retained. Public-calendar data remains the source of truth, with its date range and refresh timestamp visible.

## Assets and regeneration

- `python3 scripts/profile_design.py` rebuilds the static hero artwork and technology icon row.
- `python3 scripts/profile.py` refreshes public-calendar data and activity artwork.
- `python3 scripts/light_assets.py` maintains the pre-existing light graphics.
- `assets/profile-hero*.svg`, `assets/activity*.svg` and `assets/calendar.svg` are the dark assets; matching light assets live in `assets/light/`.
- The README uses GitHub's theme fragments plus a mobile source at 767px, so GitHub theme selection and viewport size remain independent.
- The optional mobile calendar shows the last 26 weeks at a readable grid size; desktop keeps the full source calendar.
- Activity timestamps describe the last changed data snapshot. Unchanged refreshes reuse that timestamp to avoid empty scheduled commits.
- The tech stack preserves the original Java / Spring Boot / MySQL / Redis / Python / JavaScript identity; TypeScript and Vue 3 are evidenced by `kestrel-sdk/package.json`, and MCP by the public Antigravity plugins. Nine recognizable logos share a transparent, theme-aware 432 × 48 SVG. The whole row scales down on mobile without wrapping; image alt text and a tooltip preserve the technology names. Local icon sources and licenses are documented in `assets/icons/SOURCES.md`.
