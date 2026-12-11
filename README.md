# 606 Art Space website

Hugo website for `606arts.ca`, using 606's brand colours, a large centred hero, minimal top navigation, and shared page layout. The draft logo is deliberately not used; the site name remains plain text.

The homepage introduces the space and links to Spaces, About, Organisations, and Find us. Copy is adapted from the existing public NCLT source at `../website/content/606.md`; its claims have not been independently reverified. No opening hours, contact addresses, additional tenants, or programmes have been invented.

**Hosting:** GitHub Pages, matching NCLT. Pages CMS is configured in `.pages.yml` for the existing content files, using its free hosted editor and built-in formatted-text editing. Editors can be invited by email without GitHub accounts. Editors work on **`main`**; each save triggers the build and publishes automatically if checks pass. See [the editing and publishing guide](docs/pages-cms.md). No draft approval or hosted preview is configured.

Internal briefs and planning notes are kept locally and excluded from this public repository.

The password-protected budget model at `/budget/` is a standalone page; see [the budget page guide](docs/budget.md).

## Preview and build

Requires **Hugo Extended 0.152.2**, with LibSass support, matching the pinned CI version:

```sh
hugo server --bind 127.0.0.1
```

Open <http://localhost:1313/>. To build:

```sh
hugo --minify
```

Local output goes to `public/`. Pushes to `main` deploy automatically via GitHub Actions, as described below.

```sh
npm ci
npm run format:check
python3 scripts/check_site.py
python3 scripts/test_homepage.py
python3 scripts/test_organisations.py
python3 scripts/test_organisation_rooms.py
python3 scripts/test_spaces.py
node --test scripts/test_space_filters.cjs
```

Run the content checks after building. `npm run dev` and `npm run build` also wrap Hugo, but need the correct `hugo` binary on your PATH. There is no `justfile`.

## Editing content

All page copy lives in Markdown, not templates:

| File                       | Editable content                                                                                                                                  |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| `content/_index.md`        | Hero title, subtitle and location; building photo, description and credit; introduction heading and body; featured section heading and page order |
| `content/about.md`         | About 606 and NCLT’s role                                                                                                                         |
| `content/organisations.md` | Introduction, ordered organisation list (names, websites, descriptions), and closing text                                                         |
| `content/visit.md`         | Location and visitor information                                                                                                                  |

Each inner page has a `title`, `description`, and Markdown body. The description appears beneath its page title and in its homepage card. `menus.main.name` controls its top-menu label; `menus.main.weight` controls order. Hugo marks the current page in the navigation.

On the Organisations page, the Markdown body is the introduction. The `organisations` front matter list stores each organisation's permanent `id`, `name`, `website`, optional plain-text `description`, and confirmed `rooms` list; `closing_text` stores the Markdown below the list. Pages CMS lets editors add, remove, and reorder these entries without editing Markdown sections. `type: organisations` selects the dedicated list template and is preserved by the CMS's merge setting. Site checks validate the list structure rather than requiring particular tenants or URLs, so editorial changes do not break publication.

To add a page, create `content/your-page.md` with this front matter and a Markdown body:

```yaml
---
title: "Your page title"
description: "A short introduction to the page."
menus:
  main:
    name: "Menu label"
    weight: 35
---
```

Add `/your-page` to `featured_pages` in `content/_index.md` if it should have a homepage card. Cards use the linked page's title and description, so editors only update them once. Remove the page's `menus` field if it should not appear in the top menu.

`hugo.toml` contains the site name, fallback metadata, external NCLT menu link, footer steward link, and `params.noindex` guard. The footer reuses the homepage's location. Pages CMS exposes the four content files as editing forms; menu settings and `hugo.toml` stay outside the forms. No `/admin/` route or CMS scripts are added to the website. Use **`main`** in Pages CMS: saves publish automatically after a successful build.

## Templates and styling

- `layouts/baseof.html`: shared navigation, skip link, main landmark, and footer.
- `layouts/home.html`: hero, responsive building photo, introduction, and featured page cards.
- `layouts/_default/single.html`: shared inner-page title, summary, and body.
- `layouts/organisations/single.html`: organisation list between editable introductory and closing text.
- `layouts/_partials/footer.html`: site name, location, and steward link.
- `assets/scss/main.scss`: 606 palette, typography, spacing, and responsive layout.
- `assets/scss/spaces.scss`: rental directory, map, and room-page styles.
- `layouts/spaces/`: floor-plan directory and individual space pages.
- `content/spaces/`: editable room descriptions, rental statuses, rental types, features, and photo assignments.
- `data/floors.json`: floor-plan geometry, separate from editorial room details.
- `assets/js/spaces.js`: optional floor switching and directory filters; all maps and room links remain usable without JavaScript.

The small-screen menu wraps and stays visible. It needs no JavaScript. Stylesheets, fonts, images and the directory's small enhancement script are served locally, with no third-party runtime requests, booking forms, or CMS scripts.

### Homepage building photo

The homepage places one uncropped exterior photograph below the pink welcome banner and above the introduction. Edit its image, alt text and photographer credit through **Homepage → Building photo** in Pages CMS. Upload building photographs to the separate **Building photos** media library; these are not room-photo assignments.

`assets/images/building/exterior.webp` is a metadata-free, 2400px-wide derivative of **DSC_8390RheaganMcLadePhoto.jpg**, photo **#132** in the supplied 606 Arts Space collection. It was prepared from the 6048 × 4024 original, not a Drive preview. Credit: **Rheagan McLade**. The original remains outside the repository; the photograph is not covered by the repository's MIT licence. Hugo generates 640px, 1280px and 2400px WebP versions, with explicit dimensions and no third-party image requests. The image keeps its natural proportions on mobile and needs no JavaScript.

### Brand implementation

The 606 brand guidelines specify burgundy `#6d1627`, pink `#e797c1`, lavender `#b7b8dd`, orange `#ef4523`, and yellow-green `#dfe459`. Burgundy is the text colour on white and the lighter brand backgrounds; orange is decorative only. These text/background pairs exceed WCAG AA's 4.5:1 minimum for normal text.

The specified typeface is **Area Normal Semibold**, with **+75 tracking** in the sample identity text (mapped to `0.075em` for the plain-text site name and prominent labels). The site uses the normal-width **Area** family: Semibold (600) for headings and prominent labels, Regular (400) for body text, and Regular Italic for emphasis. The guidelines do not define body typography; Regular is the site's companion choice.

Kelsy supplied the original OTF files in **606 Arts Space → 606 Branding → Area Font Family** on Google Drive. Matt confirmed permission to embed them on 8 December 2026. The three files are served directly from `static/fonts/` using `@font-face` with `font-display: swap` and Arial as a fallback. No fonts were extracted from brand documents. Retain the files for this site's use; the repository's MIT licence does not apply to these third-party fonts.

Per Matt's direction, do not use the work-in-progress logo, outlined wordmark, or geometric artwork. Original branding documents remain outside this public repository.

The Donate button is intentionally hidden until a working donation destination is confirmed. Its brand styles remain available for reintroducing it later.

## Space directory

`/spaces/` combines three clickable floor plans with a filterable list. Filters read and update the `floor`, `status`, and `term` query parameters, so filtered lists can be bookmarked or shared (for example, `/spaces/?status=available&term=long-term#directory`). Reset clears those parameters; Back and Forward restore previous filters. Each listed room has an address such as `/spaces/311/`, an enquiry link to `hello@nclt.ca`, and a location highlighted on its floor plan. Status and rental type are separate fields, shared by the map, cards and room pages; do not edit copies of the same information in templates.

The directory has 31 mapped rooms. Matt confirmed 106, 107, 108 and 110 as available long-term; 114, 300 and 311 as short-term, with dates by enquiry; and the other rentable rooms as rented long-term. Future status changes are normal editorial changes and are not blocked by tests. No prices, booking calendar, or private contact details are published. Confirmed room assignments for opted-in organisations are shown in both directions: linked room numbers on the Organisations page and renter links on room pages and directory cards. Assignments live only in `content/organisations.md`; room files do not duplicate renter names. Rachel's room remains unlisted until confirmed.

Names and descriptions are draft adaptations of the physical space inventory. Precise areas and access/electrical specifications are deliberately omitted where sources conflict or have not been checked. Service/circulation areas are not listings. The jewellery studio is confirmed as 304B by the proposals and numbered floor plan, and shown as rented per Matt's instruction. The separate 304A IT room remains unlisted; other unmapped areas can be added after review.

Room photos are not guessed: `photos: []` displays a clearly labelled placeholder until a match is confirmed. Each photo entry has `image` (under `assets/`, e.g. `images/spaces/room-311.webp`), `alt`, optional `caption` and `credit`. JPEG, PNG and WebP are accepted and resized locally by Hugo. Source and map preparation details are in [the space directory guide](docs/spaces.md).

## Deployment

Repository: <https://github.com/nclt-ca/606-arts-website>

Pushes to `main` trigger `.github/workflows/gh-pages.yaml`: build with Hugo Extended 0.152.2, check the generated pages, upload a Pages artifact, and deploy through GitHub Actions. Manual workflow runs are also supported. This follows the NCLT website's deployment pattern, with a pinned Hugo version and an updated checkout action.

GitHub Pages uses **GitHub Actions** as its source and **606arts.ca** as its custom domain. Domain registration remains at DNSimple; DNS hosting is on Cloudflare's NCLT account on the Free plan. The nameserver change, propagation status, records, and HTTPS checks are documented in [docs/deployment.md](docs/deployment.md).

## Indexing guard and source boundaries

`params.noindex = true` keeps `noindex, nofollow` in page metadata for the initial public review. This is not access control: anyone can visit the deployed site. Removing this guard later also requires updating the publication-guard assertion in `scripts/check_site.py`.

The sibling NCLT site is a read-only reference. Internal briefs, planning notes, generated output, dependencies, and caches are excluded from the public repository. Only Hugo's generated `public/` directory is deployed.

The copied foundation retains the original MIT licence. Bootstrap 5.3.2 is vendored locally with its licence notice; its SHA-384 matches the source site's integrity value:

```text
T3c6CoIi6uLrA9TneNEoa7RxnatzjcDSCmG1MXxSR1GAsXEV/Dwwykc2MPK8M2HN
```
