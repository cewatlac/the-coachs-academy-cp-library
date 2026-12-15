# The Coach’s ACademy — Competitive Programming Library

**[Explore the live library →](https://cewatlac.github.io/the-coachs-academy-cp-library/)**

Algorithms, Data Structures & Problem-Solving Resources. A static educational library with detailed explanations, C++ examples, mathematical derivations, and interactive visualizations. Original lessons retain their educational content, design, controls, animations, and source attribution. Their presentation uses the approved The Coach’s ACademy identity.

## The collection

These counts are generated from actual HTML lessons, including nested `done` directories.

<!-- counts:start -->
| Category | Lessons |
|---|---:|
| Graphs | 17 |
| Paradigms | 7 |
| Data Structures | 31 |
| Geometry | 12 |
| Flow | 7 |
| Number Theory | 13 |
| Combinatorics | 4 |
| Math Miscellaneous | 7 |
| **Total** | **98** |
<!-- counts:end -->

## Platform features

- Search actual lesson titles, categories, and topic headings; filter by category.
- Naturally ordered, collapsible lesson groups with direct links to every lesson.
- Responsive, keyboard accessible homepage with system-aware, saved light and dark themes.
- Compact lesson navigation for Home, Category, Previous, and Next. Open **Library** at the bottom right of a lesson. It can be hidden for the session and is hidden in fullscreen and print.
- 56 public video explanations, each connected to its exact topic page. Expand **Watch lesson** for the responsive, privacy-enhanced YouTube player, or use **Watch on YouTube**. The library also includes dedicated Image Overlap and Rectangle Overlap walkthrough pages.
- All lessons are listed without JavaScript. Search and theme switching progressively enhance the page.
- No runtime dependencies, frontend framework, backend, analytics, or external fonts.
- Generated catalogue, sitemap, metadata, social card, favicon, and helpful 404 page.

Public video mappings live in `data/videos.json`: each video ID is attached to a unique lesson number. Regeneration adds the player and video availability badge, and validation checks the matching embed and YouTube fallback. The generated player and navigation blocks are removed before comparing the original lesson hashes, so adding a video does not reset content integrity baselines. University recordings remain unlisted and are not included in this public catalogue.

## Structure

```text
.
├── index.html                 # Generated homepage
├── 404.html
├── README.md
├── .nojekyll
├── robots.txt
├── sitemap.xml                # Generated deployment URLs
├── assets/                    # Homepage styles, scripts, SVG assets, lesson navigation
├── data/
│   ├── lessons.json           # Generated single source for lesson navigation
│   ├── original-lessons.json  # SHA-256 baseline for the 96 source lessons
│   ├── verified-fixes.json    # Historical source asset repair
│   ├── lesson-branding.json   # Reviewed presentation hashes
│   ├── site.json              # Approved platform identity and URLs
│   └── source-logo.png        # Preserved original attribution asset
├── scripts/
│   ├── generate.py            # Discover, index, and check content preservation
│   ├── validate.py            # Links, resources, metadata, and security checks
│   ├── branding.py            # Presentation-only identity transformation
│   └── templates/index.html   # Edit the homepage here
├── Graphs/done/
├── Paradigms/done/
├── Data Structures/           # Includes done/ and the original splay-tree lesson
├── Geometry/
├── Flow/
├── Number Theory/
├── Combinatorics/
├── Math Miscellaneous/
├── docs/                      # Delivery and validation records
└── .github/workflows/         # Validate and deploy GitHub Pages
```

## Run locally

Python 3.10 or later is sufficient. From this folder:

```sh
python3 scripts/generate.py
python3 scripts/validate.py
python3 -m http.server 8000
```

Open <http://localhost:8000/>. No installation or build tool is needed. Serve over HTTP for shared lesson navigation, which fetches the generated manifest. Original lesson controls remain self-contained.

## Add a lesson

1. Add the HTML file beneath its existing category, retaining any nested `done` folder. Begin the filename with a unique sequence number, for example `97-new-topic.html`.
2. Give it a meaningful `<h1>` or document `<title>`. The index extracts the first H1 (falling back to the document title) and H2/H3 topic keywords. Do not maintain a second lesson list.
3. Run `python3 scripts/generate.py`. This discovers the lesson, updates counts, metadata, homepage, sitemap, and shared navigation. Existing filenames and lesson content stay intact.
4. Run `python3 scripts/validate.py`, preview the lesson and homepage, then commit all changes and push to `main`.

To edit the homepage, change `scripts/templates/index.html` and the assets, then regenerate. `python3 scripts/generate.py --check` detects stale generated files. Unknown category directories, duplicate sequence numbers, duplicate content, missing original files, and changed source lesson content fail validation. The generator naturally sorts numerical filenames, including lessons 2, 10, and 11.

The 96 original lesson hashes and the original Git import remain intact. The approved identity is **The Coach’s ACademy**, using the supplied A-inside-C monogram and navy banner. Lesson document titles, identity labels, contact headings, and logo containers were updated; educational prose, examples, math, scripts, styles, original authorship and copyright statements were preserved. `data/lesson-branding.json` locks the reviewed presentation hashes. Each updated lesson was independently compared with the same deterministic transformation applied to its original imported file. Historical repair details and the original logo remain preserved for provenance. Do not reset integrity hashes merely to bypass a validation failure.

## Deployment

GitHub Pages is deployed by `.github/workflows/pages.yml` on pushes to `main` and manual dispatch. The workflow regenerates the index, validates the collection, uploads only the public site files, and deploys using GitHub's Pages actions. Pull requests run validation without publishing. Enable **Settings → Pages → Source: GitHub Actions** when first configuring the repository.

The deployed base URL is `https://cewatlac.github.io/the-coachs-academy-cp-library/`. All site and lesson links use relative paths; 404 recovery links explicitly include this repository subpath. Future pushes regenerate and publish automatically. No credentials are stored in the project.

## Attribution and publishing

The platform identity is The Coach’s ACademy, not the historical Coach Academy label. Existing authorship and copyright notices remain in the lessons verbatim. The source collection includes Coach Academy attribution and reserved-rights notices; these are preserved rather than extended to new ownership claims. Public hosting does not grant a reuse license. No additional license is applied. The collection was supplied for this project, and its public publication was explicitly authorized by the requester.

Some original lessons contain historical contact addresses; these are preserved as part of the source. The homepage and repository use the approved contacts below.

## Contact Us

For questions, suggestions, feedback, or educational inquiries, feel free to contact us.

- **The Coach** — [wahab@writeme.com](mailto:wahab@writeme.com)
- **Ahmed Ashraf** — [a.ahmed.aa.ashraf@gmail.com](mailto:a.ahmed.aa.ashraf@gmail.com)
