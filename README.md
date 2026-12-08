# 606 Art Space website

Hugo website for `606arts.ca`, using 606's brand colours, a large centred hero, minimal top navigation, and shared page layout. The draft logo is deliberately not used; the site name remains plain text.

The homepage introduces the space and links to three editable pages: About, Organisations, and Find us. Copy is adapted from the existing public NCLT source at `../website/content/606.md`; its claims have not been independently reverified. No opening hours, contact addresses, additional tenants, or programmes have been invented.

**Hosting:** GitHub Pages, matching NCLT. Pages CMS is configured in `.pages.yml` for the existing content files, using its free hosted editor and built-in formatted-text editing. Editors can be invited by email without GitHub accounts. Editors work on **`main`**; each save triggers the build and publishes automatically if checks pass. See [the editing and publishing guide](docs/pages-cms.md). No draft approval or hosted preview is configured.

Internal briefs and planning notes are kept locally and excluded from this public repository.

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
python3 scripts/test_organisations.py
```

Run the content checks after building. `npm run dev` and `npm run build` also wrap Hugo, but need the correct `hugo` binary on your PATH. There is no `justfile`.

## Editing content

All page copy lives in Markdown, not templates:

| File                       | Editable content                                                                                          |
| -------------------------- | --------------------------------------------------------------------------------------------------------- |
| `content/_index.md`        | Hero title, subtitle and location; introduction heading and body; featured section heading and page order |
| `content/about.md`         | About 606 and NCLT’s role                                                                                 |
| `content/organisations.md` | Introduction, ordered organisation list (names, websites, descriptions), and closing text                 |
| `content/visit.md`         | Location and visitor information                                                                          |

Each inner page has a `title`, `description`, and Markdown body. The description appears beneath its page title and in its homepage card. `menus.main.name` controls its top-menu label; `menus.main.weight` controls order. Hugo marks the current page in the navigation.

On the Organisations page, the Markdown body is the introduction. The `organisations` front matter list stores each organisation's `name`, `website`, and optional plain-text `description`; `closing_text` stores the Markdown below the list. Pages CMS lets editors add, remove, and reorder these entries without editing Markdown sections. `type: organisations` selects the dedicated list template and is preserved by the CMS's merge setting. Site checks validate the list structure rather than requiring particular tenants or URLs, so editorial changes do not break publication.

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
- `layouts/home.html`: hero, introduction, and featured page cards.
- `layouts/_default/single.html`: shared inner-page title, summary, and body.
- `layouts/organisations/single.html`: organisation list between editable introductory and closing text.
- `layouts/_partials/footer.html`: site name, location, and steward link.
- `assets/scss/main.scss`: 606 palette, typography, spacing, and responsive layout.

The small-screen menu wraps and stays visible. It needs no JavaScript. Stylesheets and fonts are served locally, with no third-party runtime requests, photos, forms, or CMS scripts.

### Brand implementation

The 606 brand guidelines specify burgundy `#6d1627`, pink `#e797c1`, lavender `#b7b8dd`, orange `#ef4523`, and yellow-green `#dfe459`. Burgundy is the text colour on white and the lighter brand backgrounds; orange is decorative only. These text/background pairs exceed WCAG AA's 4.5:1 minimum for normal text.

The specified typeface is **Area Normal Semibold**, with **+75 tracking** in the sample identity text (mapped to `0.075em` for the plain-text site name and prominent labels). The site uses the normal-width **Area** family: Semibold (600) for headings and prominent labels, Regular (400) for body text, and Regular Italic for emphasis. The guidelines do not define body typography; Regular is the site's companion choice.

Kelsy supplied the original OTF files in **606 Arts Space → 606 Branding → Area Font Family** on Google Drive. Matt confirmed permission to embed them on 8 December 2026. The three files are served directly from `static/fonts/` using `@font-face` with `font-display: swap` and Arial as a fallback. No fonts were extracted from brand documents. Retain the files for this site's use; the repository's MIT licence does not apply to these third-party fonts.

Per Matt's direction, do not use the work-in-progress logo, outlined wordmark, or geometric artwork. Original branding documents remain outside this public repository.

The Donate button is intentionally hidden until a working donation destination is confirmed. Its brand styles remain available for reintroducing it later.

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
