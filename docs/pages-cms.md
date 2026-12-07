# Pages CMS trial

[Pages CMS](https://pagescms.org/) edits the existing Markdown files through forms. The site still builds with Hugo and deploys through GitHub Pages. No editor code or `/admin/` route is added to the website.

## Scope

The repository's `.pages.yml` exposes four existing pages:

- **Homepage:** browser title, description, welcome banner, introduction, and page cards. Cards can be reordered; their titles and descriptions come from the linked pages.
- **About**, **Organisations**, and **Find us:** title, short introduction, and page text.

Page text uses Pages CMS's built-in visual editor and is saved as Markdown. Its **Source** mode shows the Markdown directly. Existing source comments should remain in place; the Pages CMS documentation says comments are preserved as source blocks.

Creating, renaming, and deleting pages are disabled in these forms. Image uploads are disabled for page text, and no media library is exposed. The existing feasibility-study PDF link can still be edited as a link, but this trial does not provide document uploads.

Menu labels and order, templates, styling, deployment, and site settings are not exposed. `settings.content.merge: true` preserves front matter not described by the forms, including the existing `menus` values. This is a simpler editing interface, not a restriction on people who already have GitHub write access.

## Connect the hosted service

1. Review and commit `.pages.yml` on `experiment/pages-cms`, then push that branch to GitHub.
2. Sign in to [app.pagescms.org](https://app.pagescms.org) with GitHub.
3. Install the Pages CMS GitHub App for the `nclt-ca` organisation. Grant it access to **only `606-arts-website`** for this trial. An organisation owner may need to approve this.
4. Open `nclt-ca/606-arts-website` and select **`experiment/pages-cms`**, not `main`.
5. Check that all four forms load their current values before saving anything.

Saves become commits on the selected branch. **Saving on `main` publishes the live site** through the existing deployment workflow. Pushes to `experiment/pages-cms` do not automatically deploy; there is no hosted branch preview configured. Do not manually run the deployment workflow on the test branch.

The free hosted plan supports email-invited collaborators. Branch restrictions require Pro, so selecting a test branch is a precaution, not enforced isolation. Do not invite other editors until the manager test below passes and the publishing workflow is agreed.

## First save together

1. Confirm the selected branch is `experiment/pages-cms`.
2. Open **About**. Check the title, introduction, headings, links, and source comment.
3. Make a small, clearly identifiable wording change and choose **Save**.
4. Inspect the resulting commit in GitHub. Check that:
   - only `content/about.md` changed;
   - `menus.main.name` and `menus.main.weight` remain unchanged;
   - the source comment, headings, and feasibility-study PDF link remain intact;
   - `body` was not added as a front matter key.
5. Undo the wording change through the editor and save again. Review any Markdown reformatting separately from changes to the words.
6. Try **Homepage**. Check the nested banner fields and page-card order. After a save, confirm `featured_pages` is still an ordered list of `/about`, `/organisations`, and `/visit` paths, not page labels.
7. Bring the saved branch changes into the local checkout without overwriting local work, then build and check:

   ```sh
   hugo --minify
   python3 scripts/check_site.py
   ```

   Use `hugo server --bind 127.0.0.1` to inspect the edited pages locally.

The first save still needs to be tested in the hosted app; a successful local Hugo build cannot verify the editor's save behavior.

## Test the non-GitHub experience

Once manager saves look right, invite Matt at a second email address through **Collaborators**. Sign in using that address and repeat a small edit on the test branch. Confirm the forms are understandable without seeing GitHub or editing Markdown, and check the branch before each save.

Before broader use, decide whether saves should publish immediately or wait for review. The existing workflow only deploys `main`; this configuration does not add draft approval or previews.

## Remove the trial

Until the experiment is merged, `main` and the live site are unchanged. Removing the Pages CMS GitHub App installation and collaborator access stops hosted editing; existing Git commits remain. The Markdown files continue to work without Pages CMS.

## References

- [Quick start](https://pagescms.org/docs/quick-start/)
- [Content merging](https://pagescms.org/docs/configuration/settings/#content-merging)
- [Rich-text editor](https://pagescms.org/docs/configuration/fields/rich-text/)
- [Collaborator invitations](https://pagescms.org/docs/guides/collaborators/)
- [Hosted plans](https://pagescms.org/docs/billing/)
