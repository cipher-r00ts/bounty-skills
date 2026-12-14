# Chain catalog

A finding aid, not a checklist. Each row is a **candidate** chain pattern; the
family skill supplies the test sequence and the evidence bar. A pattern only
becomes a hypothesis when the starting gadget is proven on the target and the
terminal impact is plausible.

## Account takeover

| ID | Pattern | Starting gadget | Pivot | Minimum terminal evidence | Trap |
|---|---|---|---|---|---|
| ATO-1 | XSS → session/token theft | Stored or reflected XSS on an authenticated origin | Read a non-HttpOnly session, bearer token, or CSRF token; replay as the victim | Victim account state change or one victim-session action | HttpOnly cookie, CSP, token binding, self-XSS |
| ATO-2 | XSS → credential change | XSS plus a same-origin email/password change form | Read the CSRF token or call the action directly; victim state change | Login as the victim or confirmed password/email change | Re-auth prompt, MFA, HttpOnly |
| ATO-3 | CSRF → credential change | State-changing email/password action without a working CSRF defence | Victim session performs the change; attacker completes login/reset | Victim account state change | SameSite, token, Origin check, logout-only action |
| ATO-4 | Open redirect → OAuth token theft | Open redirect or `redirect_uri` bypass on an OAuth client | Code/token lands at attacker; exchange or replay it | Token at attacker plus a working login | Exact redirect matching, PKCE, client binding |
| ATO-5 | IDOR → reset/email token | IDOR read of a reset token, email token, or invite | Consume the token for the victim account | Victim password changed or session obtained | Token bound to session/email; victim ID acquisition |
| ATO-6 | Auth-flow bypass | Unbound reset token, OTP step-order flaw, SSO identity confusion | Complete the flow as the victim | Victim session or account state change | MFA, compensating control, intended behaviour |
| ATO-7 | Leaked session/JWT/account credential | Information disclosure of a live credential that can change account state | One authenticated request proves liveness; use once if needed for takeover | One successful victim-session action | Expired/decoy token; third-party owner |
| ATO-8 | JSONP/CORS authenticated read | Authenticated JSONP endpoint or CORS read | Read token/session material or a sensitive profile | Browser-console read with the victim session | SameSite, bearer-only, ORB |
| ATO-9 | Subdomain takeover → cookie theft | Claimable host under the parent cookie domain | Serve JS or set a cookie from the claimable origin | Victim session/token captured | Host-only cookie, no script include, no traffic |
| ATO-10 | Clickjacking/SOME → credential change | Frameable credential action or JSONP method call | Victim performs the one-click change or OAuth consent | Victim account state change | Re-auth, typed confirmation, no actionable element |

## Privilege escalation

| ID | Pattern | Starting gadget | Pivot | Minimum terminal evidence | Trap |
|---|---|---|---|---|---|
| PRIV-1 | IDOR write → role/tenant change | Writable role, tenant, owner, or permission field | Change the field; read back as the higher role/tenant | Privileged action performed | Field ignored server-side; role already owned |
| PRIV-2 | Hidden admin route | Missing server-side role check on an admin endpoint | Call the route directly with the low-priv session | Admin-only action or data | UI-only hiding; API enforces role |
| PRIV-3 | CSRF → admin action | Admin state-changing action without CSRF defence | Victim admin session performs the action | Admin state change | SameSite, token, re-auth, trivial action |
| PRIV-4 | XSS in admin panel | Execution in an admin-viewed page | Read admin CSRF token or call the admin action | Admin action or admin token theft | Self-only admin page; CSP |
| PRIV-5 | Business-logic role upgrade | Invite, seat, plan, or approval-flow flaw | Upgrade the role/tenant through the flow | Role/entitlement in use | Intended self-service; compensating control |
| PRIV-6 | Info leak → admin token | Admin token, API key, or internal panel URL | One authenticated admin request | Admin data or action | Token expired; panel out of scope |
| PRIV-7 | SSRF → internal admin | SSRF full-read to an internal admin service | Perform one admin action through the fetcher | Internal admin state change | Blind SSRF; read-only fetcher |
| PRIV-8 | Exposed management endpoint | Actuator, debug, metrics, or internal API | Read env/docs/credentials; reach the control plane | Sensitive content or admin action | `/health` only; version banner |

## Data exfiltration

| ID | Pattern | Starting gadget | Pivot | Minimum terminal evidence | Trap |
|---|---|---|---|---|---|
| DATA-1 | IDOR read → identifier acquisition | Object-level authorization failure | Acquire the victim/tenant identifier from a list, search, GraphQL, JS, email, or public profile | Other-tenant data at volume, owner proven | UUID with no acquisition path; one low-sensitivity object |
| DATA-2 | Export/download gap | Export includes objects the caller cannot open | Export the bulk set; pair with a direct-access denial | Export contents plus denial for the same object | Export existence only; public data |
| DATA-3 | SQLi extraction | Injectable parameter | Extract table/column/row or credentials | Redacted rows, DBMS/version, volume | Timing-only; WAF block; one delayed response |
| DATA-4 | SSRF full-read | Server-side fetcher returns the response | Point at an internal data API or metadata | Internal response body or identity/token | Blind callback; client-side fetch |
| DATA-5 | Path traversal read | File read outside the intended root | Read config, secrets, backups, or tenant storage | File content outside root | Reflected path; 404 body |
| DATA-6 | Info disclosure → storage/API | Public bucket, backup, source map, export, or internal API | Read the sensitive object set; prove owner and boundary | Sensitive content plus owner proof | Public data; path/version; third-party |
| DATA-7 | CORS/JSONP read | ACAO + ACAC, or JSONP callback with authenticated data | Browser read from an attacker origin | Parsed sensitive response in the attacker console | Reflected ACAO without ACAC; SameSite; ORB |
| DATA-8 | GraphQL node ID | Query-root authorization without resolver authorization | Enumerate node IDs; read private objects | Private object data plus owner | Introspection off; IDs unguessable |
| DATA-9 | Misconfig exposed service | Internal docs, Confluence, analytics, or API | Read sensitive docs/data; reach the next service | Internal content or credentials | Reachability only; no sensitive content |

## Code execution

| ID | Pattern | Starting gadget | Pivot | Minimum terminal evidence | Trap |
|---|---|---|---|---|---|
| RCE-1 | SSRF → internal RCE | SSRF to an internal service with command injection or upload | Reach the vulnerable internal endpoint; trigger execution | Command output or callback | Blind SSRF; internal service only reads |
| RCE-2 | SQLi → file write/UDF | Database-level file write, stacked query, or UDF | Write a file or execute a database command | File written or command output | Read-only DB user; WAF |
| RCE-3 | SQLi → credentials → admin | Extraction of admin credentials or tokens | Log in to the admin/control plane; find an execution feature | Admin session plus execution | Credential not live; no execution feature |
| RCE-4 | Traversal read → secrets → admin | Config, key, or credential read | Use the secret against an admin or CI/CD service | Authenticated admin action or execution | Secret expired; out-of-scope service |
| RCE-5 | Traversal write/archive import | Archive entry or path write outside root | Write a webshell, cron entry, template, or config | Execution of the written artifact | Write primitive only; no execution path |
| RCE-6 | Upload → execution | File upload with extension, parser, or path weakness | Reach the uploaded file through an interpreter | Command output or callback | Stored but never executed; image parser safe |
| RCE-7 | Deserialization | User-controlled serialized object | Use a gadget chain to reach a command sink | Command output or callback | "Possible" without a gadget |
| RCE-8 | SSTI | Server-side template injection | Reach an engine primitive that executes a command | Command output or callback | Client-side template injection; sandbox |
| RCE-9 | Dependency/registry | Internal package name resolvable publicly, or vulnerable library with a sink | Publish/resolve the package; trigger install/execution | Resolver request plus execution | Name unclaimed only; no call path |
| RCE-10 | Exposed orchestration | Kubernetes, Docker, CI runner, or job API | Submit a job or exec into a workload | Command output or callback | Read-only API; admin-only by design |

## Infrastructure

| ID | Pattern | Starting gadget | Pivot | Minimum terminal evidence | Trap |
|---|---|---|---|---|---|
| INFRA-1 | SSRF → cloud metadata | URL fetcher reaches the metadata endpoint | Request one identity/token document; stop | Identity/token response | Using the credential; blind callback |
| INFRA-2 | Leaked cloud/CI key | Info disclosure of a live cloud, CI, or registry credential | One authenticated request; stop | One successful use | Enumerating the account; expired key |
| INFRA-3 | Exposed management service | Actuator, Confluence, debug, metrics, internal API | Read env/docs/secrets; reach the control plane | Sensitive content or admin action | `/health` only; banner |
| INFRA-4 | Open redirect → SSRF allowlist | Redirect on an allow-listed host | Redirect the fetcher to metadata/internal | Internal response at attacker side | Redirect not followed; allowlist re-check |
| INFRA-5 | Traversal → internal config | File read of config or credentials | Use the config to reach an internal service | Internal response or authenticated action | Non-sensitive file; no reach |
| INFRA-6 | Smuggling → internal request | Parser differential between front end and back end | Desync a request to an internal/admin route | Second-party effect | Theory without a victim; self-poisoning |
| INFRA-7 | Default credentials → admin | Appliance or internal admin login | Log in; read/act once | Admin data or action | Duplicate; rate limit; no sensitive data |
| INFRA-8 | Subdomain takeover → internal origin | Claimable host used by an internal/admin origin | Serve content or steal a cookie | Internal session or admin action | No cookie scope; no traffic |

## Financial impact

| ID | Pattern | Starting gadget | Pivot | Minimum terminal evidence | Trap |
|---|---|---|---|---|---|
| FIN-1 | Price/quantity manipulation | Client-trusted price, quantity, currency, or discount | Send the modified value through checkout | Balance/order proves underpayment or overcredit | UI-only; server recalculation |
| FIN-2 | Race condition | Coupon, refund, withdrawal, or credit endpoint | Parallel requests to duplicate or exceed the limit | Two results, timestamps, before/after balance | Single anomalous response; sequential test |
| FIN-3 | CSRF → payment/transfer | State-changing payment action without CSRF defence | Victim session performs the transfer/purchase | Victim balance/order change | SameSite; re-auth; no value |
| FIN-4 | IDOR → payment instrument | Another user's payment method, transaction, or refund | Charge/refund/read through the object | Unauthorized transaction or balance change | Object not sensitive; no state change |
| FIN-5 | Refund/chargeback state machine | Out-of-order or replayed refund step | Duplicate the refund or bypass the cap | Balance/ledger shows duplication | Intended workflow; reconciliation blocks |
| FIN-6 | Entitlement bypass | Plan, seat, trial, or premium check | Obtain the paid capability without payment | Paid capability in use | Cosmetic UI; no value |
| FIN-7 | Identity flow → store takeover | Email/verification/role flow abuse | Take over the store/admin account | Store control or payout change | Low-value account; compensating control |

## Browser takeover

| ID | Pattern | Starting gadget | Pivot | Minimum terminal evidence | Trap |
|---|---|---|---|---|---|
| WEB-1 | Stored XSS in a trusted renderer | Markdown, wiki, chat, diagram, admin, or profile field | Payload reaches other users at a privileged origin | Execution plus second-account reach | Self-XSS; HTML injection; sanitizer |
| WEB-2 | XSS + CSRF token read | Execution on an authenticated page | Read the CSRF token or call the action | Privileged action or token use | HttpOnly; CSP; re-auth |
| WEB-3 | XSS + CSP bypass | Execution blocked by CSP | Find a bypass that still executes | Execution with the failing directive named | CSP report-only; sandbox |
| WEB-4 | JSONP callback | Callback parameter with code/method characters or authenticated data | Execute code, call a method, or read data | Execution or data read in the victim session | `/**/` as a fix; ORB; strict regex |
| WEB-5 | CORS read | ACAO + ACAC on a sensitive endpoint | Fetch with credentials from an attacker origin | Parsed sensitive response | SameSite; bearer-only; wildcard |
| WEB-6 | Clickjacking/SOME | Frameable action or JSONP method call | Victim clicks or method fires in the framed origin | State change in the victim session | No action; re-auth; dedupe vs CSRF |
| WEB-7 | Supply-chain script | Unowned/claimable script origin or vulnerable library with a sink | Serve attacker JS or reach the tainted API | Script execution on authenticated pages | Version banner; domain owned; no call path |
| WEB-8 | Subdomain takeover | Claimable host in a script/cookie scope | Serve JS or steal a cookie | Execution or session capture | Host-only cookie; no include |
| WEB-9 | Cache poisoning → stored XSS | Unkeyed input on a cached high-value page | Poison the cache; second client receives it | Second-client execution | Self-poisoning; cache key includes input |
| WEB-10 | DOM XSS/postMessage | Source → sink in client-side JS | Deliver the source; trigger the sink | Execution in the target origin | Source without sink; sandboxed frame |

## Choosing a pattern

1. Filter by the terminal impact the program actually pays for.
2. Keep patterns whose starting gadget is already proven on this target.
3. Remove patterns that need a new out-of-scope asset or an unauthorized victim.
4. Rank the rest by unresolved links, new prerequisites, and test cost.
5. Write one hypothesis for the best pattern; do not test five patterns at once.

The catalog is derived from the corpus class pages and the technique pages linked
from `bug-chain/SKILL.md`. When a pattern becomes a stable procedure, promote it
into the family skill rather than expanding this table indefinitely.
