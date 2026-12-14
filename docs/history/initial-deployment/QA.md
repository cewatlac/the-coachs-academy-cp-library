# Verification record

Tested on 14 December 2026 using installed Google Chrome through Playwright. The temporary QA dependencies and browser profiles were kept outside the repository. Machine-readable results are in [validation-results.json](validation-results.json).

## Content integrity

- Archive: 96 original HTML lessons, eight categories, all expected counts matched.
- All nested `done` paths and filenames retained; the two local `.claude` settings files were not extracted or published.
- The initial Git import preserves all 96 original lessons byte-for-byte.
- The website adds one marked shared-navigation script per lesson. Removing that generated block gives 95 exact original SHA-256 hashes and one hash-locked asset repair.
- In `Graphs/done/11-dsu.html`, only three image `src` attributes changed. Two source values concatenated three complete PNG data URLs; one source value was truncated. The restored logo is byte-identical to the first complete PNG segment and to the logo in the original introduction lesson.
- A binary comparison after masking those three image sources confirmed every other byte of the repaired lesson is unchanged. Existing lesson scripts, styles, prose, examples, math, and attributions are preserved.
- Original SHA-256 inventory and reviewed repair hashes are retained separately. Regeneration never silently resets them.

## Automated and browser results

| Check | Result |
|---|---|
| Original inventory and counts | 96 lessons, 8 categories, no discrepancies |
| Filename sequence | Complete, naturally ordered 1–96; no duplicate numbers or content |
| Every lesson URL | 96/96 HTTP 200 at the repository subpath |
| Lesson runtime scan after repair | No JavaScript exceptions, console errors, failed requests, broken images, or missing local fragment targets |
| Local resource/path validation | 354 references passed |
| Source educational code | Code elements present in 93 lessons; original SVGs in 70, canvas in 1 |
| Responsive homepage | 360, 390, 768, 1024, 1440, 1920px, in both themes; no page or header overflow |
| Homepage accessibility | axe WCAG 2 A/AA and 2.1 AA: zero violations at 360 and 1440px in both themes |
| Search | Title, actual topic headings, category text, empty state, reset and clear |
| Category filters | Counts, dropdown, cards, URL query state and reload restoration |
| Expand/collapse | All groups plus keyboard Enter on native details/summary |
| Theme | System default and live system change, manual switch, local-storage restoration |
| Navigation | Mobile menu, Home, previous/next lesson, category links, encoded nested paths |
| Contacts | Both approved `mailto:` links and repository URL match the request |
| Progressive enhancement | All 96 lesson links and all eight category cards available with JavaScript disabled |
| Shared lesson controls | Escape panel close, fullscreen hide/restore, print hide, session-wide hide preference |
| Script syntax | All three added JavaScript files pass `node --check` |
| Public artifact | Staging excludes Git metadata, source tooling, reports, local settings and ZIP files |
| Secret scan | No GitHub tokens, AWS access keys or private-key blocks detected in publishable source |

## Representative lesson behavior actually tested

- **Graphs:** BFS source selection, stepping, auto playback, pause, and reset; the visualization log updates.
- **Paradigms:** Fibonacci DP step changes state; reset restores the initial state.
- **Data Structures:** recursive segment-tree construction advances and resets.
- **Flow:** augmenting-path visualization reaches maximum flow 2 and resets to 0.
- **Math Miscellaneous:** determinant calculator evaluates `3×4 − 2×1 = 10`.
- **Geometry, Number Theory, Combinatorics:** original theme switches respond to keyboard Enter; code display and expandable examples were checked where present. These representative source pages do not all provide algorithm playback controls.
- Projector-friendly source layouts remain unchanged. Shared navigation was tested in browser fullscreen and print. No new global lesson keyboard shortcuts were introduced.

## Limits of verification

Automated accessibility results do not replace a complete manual audit. Representative interactions were exercised; every algorithm variant, exercise, animation state and keyboard shortcut across 96 substantial lessons was not exhaustively tested. No educational algorithms were rewritten. External exercise sites were not exhaustively visited. All third-party runtime dependencies were absent in the supplied lessons; original graphics are embedded or inline.

The delivery report records actual GitHub and live-host verification separately from these local checks.
