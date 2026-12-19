# Editing with Pages CMS

[Pages CMS](https://pagescms.org/) edits the existing Markdown files through forms. The site still builds with Hugo and deploys through GitHub Pages. No editor code or `/admin/` route is added to the website. The hosted Pages CMS **Free** plan is sufficient for this workflow.

## Edit and publish

1. Follow **Edit this site** in the website footer to [open this site in Pages CMS](https://app.pagescms.org/github/nclt-ca/606-arts-website/main). Sign in if prompted.
2. Check that **`main`** is selected in the branch menu. If you previously used `experiment/pages-cms`, switch to `main` before editing.
3. Choose **Homepage**, **About**, **Organisations**, **Find us**, **Spaces overview**, or an entry in **Space directory**.
4. Edit the fields, check your wording and links, and choose **Save**.
5. Wait for the automatic build and deployment to finish, then check the page at [606arts.ca](https://606arts.ca/). Refresh if you still see the old version.

**Every save on `main` is a publication request.** It creates a Git commit and starts the existing GitHub Actions build. Successful builds publish automatically; there is no approval step. The previous version stays live if the build or site checks fail. A manager can inspect deployment progress in [GitHub Actions](https://github.com/nclt-ca/606-arts-website/actions/workflows/gh-pages.yaml).

No draft branch, preview website, or paid branch restrictions are configured. Saving to another branch will not automatically update the live site. This is a working convention, not an enforced branch restriction on the free plan.

## What the forms edit

The repository's `.pages.yml` exposes the existing pages and room directory:

- **Homepage:** browser title, description, welcome banner, introduction, and page cards. Cards can be reordered; their titles and descriptions come from the linked pages.
- **About** and **Find us:** title, short introduction, and page text.
- **Organisations:** title, short introduction, introductory text, an editable organisation list, and closing text.
- **Spaces overview:** title, description and introductory text.
- **Space directory:** each room's name, description, features, rental status, rental type, photos and draft-details note. Room numbers and floors are read-only because they must stay aligned with map geometry and page addresses.

### Edit the organisation list

Open **Organisations** on `main`. Expand an item to edit its **Organisation name**, **Website**, and optional **Description**. Descriptions are plain text shown after the website link. Website addresses must start with `https://` or `http://`.

Use the list controls to add organisations, remove them, or change their order. The order in the editor is the order on the website. Edit the **Introduction text** and **Closing text** separately from the list. Choose **Save** to publish all of the page's changes together.

The directory includes organisations, artists and practitioners who have opted in to a public listing. Adding and removing list items is allowed; deleting the page itself is still disabled.

### Link an organisation to its rooms

Under **Organisations**, expand an entry and edit **Rooms rented**. Add only confirmed room numbers, such as `221` and `222`, as separate list items. Saving updates both the room links on the organisation entry and the renter names on room pages and directory cards. Leave the list empty when the room is unknown or should not be named publicly; this does not remove the organisation's own listing.

Keep **Permanent link name** unchanged when editing a name or reordering entries. It keeps existing links to that entry working. New entries may leave it blank; a maintainer can supply a permanent name later.

A room must exist and be marked **Rented** before it can be assigned. When a tenant leaves, remove the room from **Rooms rented** first, then mark it **Available** in Space directory. Shared rooms can be listed for more than one opted-in entry. Private tenant records are not imported automatically.

Page text uses Pages CMS's built-in formatted-text editor and is saved as Markdown. It does **not** show the page with the website's layout and styling. Its **Source** mode shows the Markdown directly. Remaining source comments should be left in place unless deliberately removing them.

Creating, renaming, and deleting pages are disabled in these forms. Image uploads remain disabled inside page text. A **Space photos** media library uploads to `assets/images/spaces/`; assign confirmed room photographs through the room's **Room photos** list, with an image description and optional caption and photographer credit. Do not assign the shared-building photographs to a particular room without confirming the match. The existing feasibility-study PDF link can still be edited as a link, but document uploads are not configured.

### Change a room's rental details

Open **Space directory**, select a room, and edit **Rental status** (Available or Rented) and **Rental type** (Short-term or Long-term) separately. Saving updates the directory card, map colour/label, and room page together. Short-term availability is by enquiry, not a promise that every date is free. All enquiries go to `hello@nclt.ca`. There are no price or booking fields yet.

Enter **Room size (sq ft)** as a whole number without units or commas. Leave it blank if the inventory gives no individual size for that room.

Keep **Details still being reviewed** enabled until the name, description and features have been checked. Photo placeholders disappear when valid room photos are assigned. A site maintainer must resolve disputed numbering, change floor-plan geometry, or add new rooms; see [the space directory guide](spaces.md).

Menu labels and order, templates, styling, deployment, and site settings are not exposed. `settings.content.merge: true` preserves front matter not described by the forms, including the existing `menus` values. This is a simpler editing interface, not a restriction on people who already have GitHub write access.

## Connect the hosted service

The repository has already been connected for the initial trial. If setting it up again:

1. Sign in to [app.pagescms.org](https://app.pagescms.org) with GitHub.
2. Install the Pages CMS GitHub App for the `nclt-ca` organisation, granting it access to **only `606-arts-website`**. An organisation owner may need to approve this.
3. Open the repository, select **`main`**, and check that the page forms and space directory load their current values before saving.

## Invite editors

A manager with GitHub write access can invite editors by email through **Collaborators**. Invited editors do not need GitHub accounts. Ask them to select **`main`** and explain that **Save publishes**, after the build completes.

The initial manager trial successfully saved About and Find us on `experiment/pages-cms`. Menu settings survived, and Matt confirmed that the source-comment removals were intentional. The email-invited editor experience still needs to be checked; use Matt's second address before inviting the wider team.

## Correct a mistake

For a wording mistake, edit the page again on `main` and save. A manager can also restore an earlier version of the file from GitHub history and commit that restoration to `main`; it will deploy in the same way. Do not rewrite repository history to undo a published edit.

For local checks after bringing saved changes into the checkout without overwriting local work:

```sh
hugo --minify
python3 scripts/check_site.py
python3 scripts/test_organisations.py
python3 scripts/test_organisation_rooms.py
python3 scripts/test_spaces.py
```

Use `hugo server --bind 127.0.0.1` to inspect pages locally. Local previews do not change the publication workflow for editors.

## Disconnect Pages CMS

Removing collaborator access and the Pages CMS GitHub App installation stops hosted editing. Existing content and Git commits remain. The Markdown files continue to work without Pages CMS.

## References

- [Quick start](https://pagescms.org/docs/quick-start/)
- [Content merging](https://pagescms.org/docs/configuration/settings/#content-merging)
- [Rich-text editor](https://pagescms.org/docs/configuration/fields/rich-text/)
- [Collaborator invitations](https://pagescms.org/docs/guides/collaborators/)
- [Hosted plans](https://pagescms.org/docs/billing/)
