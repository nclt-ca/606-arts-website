# Budget model page

`static/budget/index.html` is the 606 Arts Space budget model, published at `/budget/`. It is a single page encrypted with [StaticCrypt](https://github.com/robinmoisson/staticrypt), so it opens only after the shared password is typed. The password is not stored in this repository; ask the NCLT working group for it.

The page is built from the "606 Budget Model" artifact on claude.ai. It is a static copy: changes made to the artifact don't appear here until the page is rebuilt.

## Rebuilding

1. Save the artifact's `index.html` as `src/index.html` in a scratch folder.
2. Point its three `@font-face` URLs at the site's fonts (`fonts/Area-…otf` becomes `../fonts/Area-…otf`) and add `<meta name="robots" content="noindex, nofollow">` to its `<head>`.
3. Encrypt it, entering the shared password when asked:

   ```sh
   npx staticrypt@3 src/index.html -d out --short --remember 30 -c false \
     --template-title "606 Arts Space budget" \
     --template-instructions "This budget model is shared with the 606 Arts Space working group. Enter the password you were given." \
     --template-button "Open the budget" \
     --template-error "That password didn't work. Check it and try again." \
     --template-remember "Remember me on this device for 30 days" \
     --template-color-primary "#6d1627" --template-color-secondary "#f4eef0"
   ```

4. Add `<meta name="robots" content="noindex, nofollow">` to the `<head>` of `out/index.html`, then copy it over `static/budget/index.html`.

`scripts/check_site.py` skips the site-template checks for this page but still requires the robots guard.

## Limits

- Anyone can download the encrypted file from this public repository and try passwords offline, so a short password only keeps out casual visitors. Use a long passphrase if the figures become sensitive.
- Edits people make in the page are saved only in their own browser.
- Links to source documents point to the NCLT shared drive and open only for people with access to it.
