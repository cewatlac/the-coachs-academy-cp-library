# The Coach’s ACademy — Competitive Programming Library

The platform identity was corrected to **The Coach’s ACademy**, as explicitly clarified by the requester, using the logo package supplied in `files121.zip`.

- [Live website](https://cewatlac.github.io/the-coachs-academy-cp-library/)
- [Public repository](https://github.com/cewatlac/the-coachs-academy-cp-library)
- GitHub account: `cewatlac`; default branch: `main`.
- Original and final lesson counts: **96 lessons in eight categories**, with all original paths and sequence numbers retained.

## Identity changes

The homepage, document titles, metadata, favicon, shared lesson navigation, lesson identity labels and logo containers, social sharing card, README, sitemap, robots file, 404 recovery paths, repository name, description and homepage URL use the approved identity.

The monogram and sharing image are unmodified copies of the supplied `YOUTUBE-profile-picture-800x800.png` and `YOUTUBE-banner-accent-ac-2560x1440.png`. The previous custom icon and sharing artwork were removed. The platform name and destination URLs are configured in `data/site.json`.

The repository was renamed in place, preserving all Git history. No replacement repository or force push was used.

## Educational content and source attribution

All 96 lessons were compared with the original import at `47c86b0`. The exact same presentation transformation applied to each original produces its current content after removing the generated navigation block. Original educational prose, code, examples, mathematical material, inline scripts, styles, authorship and copyright statements remain intact. Legacy organisation names survive only where needed in source attribution, historical teaching references or untouched source code comments, rather than acting as platform branding.

`data/original-lessons.json` retains the original source hashes. `data/lesson-branding.json` locks the reviewed presentation hashes. The historical source logo and repair record remain in `data/` for provenance and are excluded from the Pages artifact.

The initial deployment report and its evidence are preserved under `docs/history/initial-deployment/`; their names and URLs describe the earlier identity.

## Verification

The local homepage passed functional tests for search, filters, theme persistence, system theme, mobile navigation, category cards, expandable groups, Home/previous/next links and the JavaScript-disabled catalogue. Both themes were checked at 360, 390, 768, 1024, 1440 and 1920px without horizontal overflow. Four axe WCAG A/AA scans reported zero violations.

All 96 local lesson pages opened with the approved document-title prefix and without JavaScript exceptions, console errors, failed requests or broken images. All original inline scripts, styles and rights statements were checked separately and matched the original source. The supplied logo files matched the archive exactly.

Local evidence is in `docs/branding-validation.json`. The live deployment also passed: all 96 lessons returned HTTP 200 with the approved identity and zero runtime or image errors. All 108 published files match local bytes. The live homepage passed the same six widths, functional tests and four accessibility scans. The custom 404 recovery path and brand were verified. Evidence is in `docs/live-verification.json`. The [deployment workflow succeeded](https://github.com/cewatlac/the-coachs-academy-cp-library/actions/runs/49305971879).

## Future updates

Add a uniquely numbered HTML lesson beneath its category, then run:

```sh
python3 scripts/generate.py
python3 scripts/validate.py
```

Commit the resulting files and push to `main`; the existing Actions workflow validates and deploys GitHub Pages. Edit `scripts/templates/index.html` and assets for homepage changes. Do not reset source or reviewed branding hashes to bypass integrity checks.

Representative interactions and page loads were tested; this is not an exhaustive mathematical audit of every educational algorithm or animation state. Source attribution has intentionally been preserved.
