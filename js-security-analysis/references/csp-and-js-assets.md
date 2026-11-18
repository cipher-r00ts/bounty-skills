# CSP and JavaScript asset discovery

CSP headers and JavaScript bundles are two independent inventories of the
target's asset graph. Passive DNS, certificate transparency, and wordlists miss
hosts that the application itself names: CDN and asset domains, staging APIs,
region-specific hosts, legacy endpoints, and third-party integrations.

Use both sources, then classify every host before sending any traffic.

## What to collect

- `Content-Security-Policy` and `Content-Security-Policy-Report-Only` response
  headers from the landing page and the authenticated app shell.
- `<meta http-equiv="Content-Security-Policy">` in captured HTML.
- External, inline, lazy-loaded, and source-mapped JavaScript from `js-acquire`.
- `headers.txt` from `recon-single-host` or an equivalent HTTP capture.

## Directives worth parsing

`default-src`, `script-src`, `script-src-elem`, `connect-src`, `img-src`,
`frame-src`, `font-src`, `style-src`, `media-src`, `worker-src`,
`manifest-src`, `form-action`, and the reporting endpoints in `report-uri` /
`report-to`.

Ignore `'self'`, `'none'`, `data:`, `blob:`, `filesystem:`, `about:`,
`'unsafe-inline'`, `'unsafe-eval'`, `'strict-dynamic'`, nonces, and hashes.
Keep wildcard sources such as `*.example.com` as scope hints, not as hostnames.

## Normalize and classify

1. Strip the scheme, path, port, query, and userinfo.
2. Lowercase and strip a leading `*.` for the host list; record the wildcard
   separately.
3. Deduplicate by host and keep the directives that named it.
4. Classify against the recorded scope, not just the apex: in-scope,
   third-party, or IP.

The classifier is deliberately conservative. A host that merely ends with the
same words is not in scope unless it matches the recorded host or wildcard.

## Commands

From a JavaScript analysis run root:

```bash
python3 .opencode/skills/js-security-analysis/scripts/extract_csp_hosts.py \
  --root targets/<target>/artifacts/recon/js \
  --headers targets/<target>/artifacts/recon/hosts/<host>/headers.txt \
  --domain example.com
```

The script writes `findings/csp-hosts.jsonl`, `findings/csp-hosts.txt`,
`findings/csp-hosts-scope.txt`, `findings/csp-hosts-thirdparty.txt`, and
`logs/csp.log`. It accepts `--headers` more than once and can read HTML files or
directories with `--html`.

The existing JS extractor remains the source for bundle-derived hosts:

```bash
python3 .opencode/skills/js-security-analysis/scripts/extract_hosts.py \
  --root targets/<target>/artifacts/recon/js --domain example.com
```

## As a wildcard subdomain source

For wildcard recon, do not extract CSP host-by-host by hand. The wildcard skill
has a pass that turns CSP into a normal enumeration source:

```bash
.opencode/skills/recon-wildcard/scripts/csp-expand.sh \
  --target <target> --domain <root>

# or as part of enumeration, before triage:
.opencode/skills/recon-wildcard/scripts/enum.sh \
  --target <target> --domain <root> --csp --triage
```

`csp-expand.sh` reads the live httpx list, fetches response headers with a
bounded timeout and thread count, extracts in-scope CSP hosts, diffs them
against `state/<root>/seen.txt`, writes a `csp` batch, updates the merged
passive list, and pushes only the new names into httpx with tag `csp`. The new
hosts then flow into triage and the browser pass. Third-party CSP hosts go to
`passive/<root>/csp-thirdparty.txt` and are not tested.

## High-value follow-up

For every new **in-scope** host:

- Resolve it, run `httpx`, inspect TLS/SAN and the title.
- Hand it to `recon-single-host` rather than testing it ad hoc.
- Check the technology-specific paths: Spring Actuator, Swagger/OpenAPI,
  GraphQL, admin panels, Jenkins, Grafana, storage, `.git`, `.env`.
- If Actuator is exposed, enumerate the links from `/actuator` and
  `/actuator/mappings`. Do not automatically download
  `/actuator/heapdump`: it is large and can contain credentials, tokens, and
  session material. Treat it as a sensitive check that needs explicit
  authorization, a bounded download, private storage, and redaction.

For **third-party or out-of-scope** hosts:

- Do not send traffic.
- Record the dependency or takeover lead.
- Report only when the impact is demonstrated on an in-scope target asset and
  the program's rules allow it.

## Real-world example

A public tip from researcher `@4osp3l` describes JavaScript on `tesla.com`
referencing `zone-cdn.tesla.net`. That asset host exposed Spring Boot Actuator
endpoints, including `/actuator/heapdump`, which leaked sensitive material such
as AWS credentials.

Use it as a pattern, not a target instruction:

```text
CSP / JS bundle
  -> overlooked asset host
  -> default management or actuator surface
  -> credential or configuration material
```

The reportable issue is the impact on an in-scope asset, not the existence of
the third-party hostname.

## Evidence to capture

- The exact CSP header value and the URL that returned it.
- The JavaScript file hash, path, and line where the host appears.
- The scope source and the in-scope/third-party classification.
- Request/response pairs for any in-scope check.
- Redacted evidence only; never store heapdump contents, credentials, cookies,
  or tokens in an artifact, skill, or chat.

## Reporting rule

Discovery is not authorization. A hostname in CSP or JavaScript is a lead. A
third-party asset is not a finding. Report only when you can demonstrate impact
on an in-scope target asset under the program's policy.
