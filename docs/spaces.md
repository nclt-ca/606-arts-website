# Space directory

The directory is a draft for review, not an online booking system. It includes available and rented spaces, with rental type shown separately. Short-term dates are confirmed by email at `hello@nclt.ca`.

## Content and maps

Each file in `content/spaces/`, except `_index.md`, is a room page. Its filename defines the address; `311.md` becomes `/spaces/311/`. The front matter stores `room`, `name`, `floor`, `area_sq_ft`, `rental_status`, `rental_term`, `features`, `photos` and `draft_details`. The body is the room description. The overview, map, cards and room page all read the same room records.

- `rental_status`: `available` or `rented`.
- `rental_term`: `short-term` or `long-term`.
- `floor`: `lower`, `main` or `upper`.
- `area_sq_ft`: the room’s area in whole square feet, or `null` if unknown. The available spaces list, directory card and room page omit unknown sizes.
- `photos`: a list of image objects, or `[]` until matches are confirmed.
- `draft_details`: show a review note while room details are provisional.

Room numbers are strings, including suffixes such as `213A`. Hugo lowercases URLs. Do not rename room files or change their numbers without updating geometry and any existing links. Pages CMS exposes editorial fields but keeps room numbers and floors read-only.

`data/floors.json` stores a cropped image, viewBox dimensions, and room polygons/label positions for each floor. Geometry is deliberately separate from names, rental types and availability. Each linked polygon looks up its content page. Removing a page removes the associated map link; adding a page requires matching map geometry. Non-listed areas remain uncoloured and unlinked.

The three floor controls and directory filters are progressive enhancements. Without JavaScript all floor plans and all room links are visible. On narrow screens plans can scroll sideways; the ordinary linked list is an alternative to the map. No room discovery or enquiries require a hover interaction.

## Initial inventory decisions

The directory includes 31 mapped rooms, excluding service/circulation areas. The jewellery studio is confirmed as **304B** by the studio proposals and numbered floor plan: the upper-left room above 304 and immediately left of 305. Matt confirmed it should be shown as rented, not available. It is listed separately from 304 and the small 304A IT room; conditional proposals for neighbouring rooms do not change those rooms' listings. The inventory's conflicting 304A studio label has not been silently corrected. Other unmapped rentable areas can be added after their identities and locations are reviewed.

Room sizes come from **New Sq Ft** on the December 2026 inventory’s **New Rental Area** tab. Matt confirmed the jewellery studio entry labelled 304A belongs to 304B (451 sq ft) and the 98 sq ft entry belongs to 305. Never assign a combined rental area to an individual room.

Descriptions are plain-language adaptations of the supplied inventory's physical-use fields. They are not claims about permitted uses, current equipment condition or accessibility. This draft omits electrical specifications and independent-entry claims. In particular, independent entry is not a wheelchair-accessibility assessment. Only public, opted-in organisation/professional names are associated with confirmed rooms. Private contacts, prices and lease data are not included.

Matt's direct availability and rental-type instructions override contradictory spreadsheet classifications. The current status is ordinary editable content, not hardcoded in a map or locked by tests.

## Organisation and room links

`content/organisations.md` is the only source of renter-to-room assignments. Each organisation's `rooms` list contains room numbers; its optional permanent `id` supplies a stable link such as `/organisations/#organisation-krac`. The Organisations page renders links to those rooms. Room pages and directory cards look up the same records and link back to the organisation entry. Do not copy renter names or organisation IDs into room front matter.

Assignments support multiple organisations sharing a room. Room-number suffix matching is case-insensitive, while links and displayed numbers come from the room page. Entries without assignments remain listed on the Organisations page but are not named on any room. Existing entries have permanent IDs; older/new fixtures without IDs receive distinct positional anchors, so duplicate display names still work.

The initial confirmed assignments include KSAS (200, 201, 204, 208, 213, 213A, 214, 301, 303), Nearside Arts (100, 104, 105), KRAC (221, 222), Sheleigh Peers Fibre Arts (300A), and Zen Art Studio (302). Rachel's room is deliberately unlisted. These are editable assignments, not hardcoded rendering rules.

The build rejects missing room pages, duplicate room numbers within an entry, duplicate/invalid link IDs, and assignments to rooms not marked rented. Remove the assignment before marking a room available. Do not publish an association for an organisation or individual who has not agreed to a public listing.

## Photos

The overview has no building-photo gallery. Room pages deliberately show placeholders until a match is confirmed.

A room's photo entries look like:

```yaml
photos:
  - image: images/spaces/room-311.webp
    alt: A concrete description of the confirmed room photograph.
    caption: Optional visible caption.
    credit: Photographer name
```

Images live under `assets/`, not `static/`. The Pages CMS media library saves paths under `images/spaces/`. Hugo generates local 640px and 1200px WebP versions with explicit dimensions. JPEG, PNG and WebP originals are supported. Alt text and an existing image are required; invalid references fail the build rather than silently hiding a room photograph. Assignments can be added through Pages CMS after room identification using the local contact sheets. Keep photographer credits with assigned images.

The retained sample images are derived from `DSC_…RheaganMcLadePhoto.jpg` files supplied in NCLT's 606 Arts Space photo collection. They are not displayed on the overview. Credit **Rheagan McLade** if they are used after room matching. The source collection remains outside the repository; no full photo archive or private Drive indexes are deployed.

## Floor-plan assets

Floor-plan linework is adapted from the NCLT-supplied **Nelson — Victoria Street Campus (Kootenay School of the Arts)** plans, credited in the source to **MQN Architects / Selkirk College**. The supplied document is also named **606 Arts Space - Numbered Floor Plans.pdf**. Only cropped floor-plan linework is included; original title blocks and obsolete labels are not published with the directory.

`scripts/prepare_floor_plans.py` is a one-time preparation helper, not part of Hugo or CI. With PyMuPDF installed:

```sh
python scripts/prepare_floor_plans.py /path/to/numbered-floor-plans.pdf
```

It removes text while retaining drawn walls/fixtures and exports the three grayscale PNGs under `static/images/floor-plans/`. Crop coordinates correspond to the 2000px-wide review renders. Polygon coordinates in `data/floors.json` are relative to each crop. Check every edited outline against the source plan, at desktop and mobile sizes; do not infer measurements from the diagram.

These third-party photographs and plan linework are not covered by the repository's MIT licence.

## Checks

```sh
hugo --minify
python3 scripts/check_site.py
python3 scripts/test_organisations.py
python3 scripts/test_organisation_rooms.py
python3 scripts/test_spaces.py
npm run format:check
```

The space tests exercise map/page consistency, status and rental-type edits, removal, photo rendering, text escaping and invalid-content rejection. Browser review should also check floor switching, keyboard navigation, combined filters, no-result/reset behaviour, direct floor anchors, image loading, and a JavaScript-disabled visit.
