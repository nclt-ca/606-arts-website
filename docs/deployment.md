# GitHub Pages and Cloudflare DNS

The live website stays on GitHub Pages. Domain registration and renewal stay at DNSimple; DNS hosting is on Cloudflare's **NCLT** account on the **Free** plan.

The nameserver change was accepted by DNSimple on **8 December 2026 (UTC)**. Cloudflare activated the zone at **00:39:41 UTC**. All four `.ca` authoritative nameserver hostnames and both Google (`8.8.8.8`) and Cloudflare (`1.1.1.1`) public resolvers were checked and returned the new delegation. The live apex returned HTTP 200 from GitHub Pages, and `www` redirected to the apex. Other resolvers may retain cached delegation until its TTL expires.

Assigned nameservers:

- `brett.ns.cloudflare.com`
- `jill.ns.cloudflare.com`

Cloudflare account ID: `d1651e901971425c867711b98cb3d066`. Zone ID: `9968b0ec5397104ba2a9a642ee0c3693`. The local CLI profile is `nclt`; use `--profile nclt` explicitly, not the default profile for an unrelated account.

All five existing records were checked against the DNSimple API inventory and both new authoritative nameservers before the switch. They are **DNS only** (not proxied), preserving the existing direct connection to GitHub Pages. DNSSEC was off before migration and remains off; no DNSSEC records were removed.

The old DNSimple zone was not deleted. A private migration backup, including the original delegation and Cloudflare record snapshots, is stored locally under `~/.local/state/606-arts-website/dns-migration-20261208T002246Z/`. It contains no API credentials and is not committed to this public repository.

## GitHub

- Repository: <https://github.com/nclt-ca/606-arts-website>
- Pages settings: <https://github.com/nclt-ca/606-arts-website/settings/pages>
- Source: GitHub Actions
- Production branch: `main`
- Custom domain: `606arts.ca`
- Workflow: `.github/workflows/gh-pages.yaml`

The build/deploy workflow follows `nclt-ca/website`, but pins Hugo Extended to 0.152.2. Configure the custom domain in GitHub before pointing DNS at Pages. An Actions deployment does not require a `CNAME` file; GitHub Pages settings own the custom-domain association.

## DNS records

Manage the **606arts.ca** zone in Cloudflare's **NCLT** account, not the nclt.ca zone or a personal account. These five records were copied from DNSimple (`@` denotes the root/apex); keep them DNS only:

| Type  | Name | Content           | TTL  |
| ----- | ---- | ----------------- | ---- |
| A     | @    | 185.199.108.153   | 3600 |
| A     | @    | 185.199.109.153   | 3600 |
| A     | @    | 185.199.110.153   | 3600 |
| A     | @    | 185.199.111.153   | 3600 |
| CNAME | www  | nclt-ca.github.io | 3600 |

These are the same IPv4 addresses used by nclt.ca. The `www` target is the organisation's GitHub Pages hostname, not `nclt.ca`, a repository URL, or a hostname with a path.

No AAAA, MX, TXT, or CAA records were present in the DNSimple inventory at migration. Do not invent email or verification records. Optional IPv6 records, if desired (not added during migration):

| Type | Name       | Content             | TTL  |
| ---- | ---------- | ------------------- | ---- |
| AAAA | blank/root | 2606:50c0:8000::153 | 3600 |
| AAAA | blank/root | 2606:50c0:8001::153 | 3600 |
| AAAA | blank/root | 2606:50c0:8002::153 | 3600 |
| AAAA | blank/root | 2606:50c0:8003::153 | 3600 |

Inspect the existing zone before saving. Do not add duplicate records or leave conflicting old web-host records. Preserve unrelated MX, TXT, verification, and other service records added later. Do not add wildcard records. Branch previews are deferred: no preview hostname or Worker has been configured. Editors save to `main` in Pages CMS and successful builds publish directly to GitHub Pages.

## HTTPS and checks

1. Confirm the GitHub Actions deployment succeeds.
2. After DNS propagates, check that GitHub Pages reports the domain's DNS as valid.
3. GitHub automatically provisions a TLS certificate. It can take up to 24 hours for **Enforce HTTPS** to become available; enable it once the certificate is ready.
4. Confirm `https://606arts.ca/` serves the homepage and local CSS. Confirm `www.606arts.ca` redirects to the apex and that HTTP redirects to HTTPS after enforcement.

```sh
cf zones list --profile nclt --name 606arts.ca
cf dns records list --profile nclt --zone 606arts.ca --per-page 100
dig +short NS 606arts.ca @1.1.1.1
dig +short NS 606arts.ca @8.8.8.8
dig +short 606arts.ca A
dig +short www.606arts.ca CNAME
curl -I https://606arts.ca/
curl -I http://606arts.ca/
curl -I https://www.606arts.ca/
```

GitHub also recommends domain verification under [organisation Settings → Pages](https://github.com/organizations/nclt-ca/settings/pages). Add `606arts.ca`, copy GitHub's generated TXT challenge into Cloudflare DNS, and verify it. Do not invent the token; retain the TXT record after verification.

## Rollback

If DNS problems appear, compare Cloudflare against the saved inventory first. The original DNSimple delegation was:

- `ns1.dnsimple-edge.com`
- `ns2.dnsimple-edge.net`
- `ns3.dnsimple-edge.io`
- `ns4.dnsimple-edge.org`

Restoring those nameservers at the DNSimple registrar uses the existing retained zone, but is itself subject to propagation delays. Recheck DNSSEC before any future nameserver change.

## References

- [Cloudflare: Primary DNS setup](https://developers.cloudflare.com/dns/zone-setups/full-setup/setup/)
- [DNSimple: Nameserver delegation API](https://developer.dnsimple.com/v2/registrar/delegation/)
- [GitHub: Managing a custom domain](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
- [GitHub: Verifying a custom domain](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-your-github-pages-site)
