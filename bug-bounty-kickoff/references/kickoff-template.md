# Kickoff template

Copy this card into the thread before any target contact. A field you cannot
fill is a blocker, not a reason to widen the search.

## The card

```text
Target:            <one host, application, or asset>
Mode:              HYPOTHESIS | MAP ONLY | VERIFY | REPORT | META
Class skill:       <bug-class-* loaded before this card; second class only with a discriminating test>
Scope + policy:    <scope source + allowed classes + rate + automation + accounts + retention>
Access:            <identity labels, roles, tenants, sessions, owned objects>
Observed behavior: <what the target did, with evidence reference>
Hypothesis:        If <attacker capability>, then <boundary> is violated,
                   observable as <evidence>.
Cheapest test:     <one request or short sequence>
Baseline:          <same request against an object/identity we own>
Negative control:  <non-existent object, other tenant, or wrong role>
Expected evidence: <raw request/response, status, marker, Caido session, op IDs>
Refutation:        <observation that would prove the hypothesis false>
Impact:            <data/action/role/tenant/money/availability consequence>
Done:              demonstrated Medium+ | NO with named control | blocked with named prerequisite
Stop:              <budget, request cap, kill criterion>
Run:               <bug-bounty init/add/claim/attempt commands>
```

## Example 1: the audit prompt, rewritten

**Bad**

```text
Audit this 300-host program. Dive deep into each asset for 48 hours and find
bugs in each one of them. I want a detailed report on every asset.
```

Why it fails: it names a surface and a volume, not a boundary. It will produce a
map and a lead list.

**Good**

```text
Target:            app.example.com (the invoice API)
Mode:              HYPOTHESIS
Class skill:       bug-class-idor
Scope + policy:    *.example.com confirmed in writing; no DoS; 5 rps; self-registration allowed
Access:            two self-registered accounts, tenant A and tenant B; one owned invoice in each
Observed behavior: GET /api/v2/tenants/{tenant}/invoices/{id} returns the caller's invoice; the tenant path is accepted from the URL
Hypothesis:        If the server trusts the tenant path instead of deriving it from the session,
                   then account A can read account B's invoice by changing the tenant and id.
Cheapest test:     GET /api/v2/tenants/B/invoices/<B-id> with A's session
Baseline:          GET /api/v2/tenants/A/invoices/<A-id> with A's session; contains marker ZZ-A
Negative control:  GET /api/v2/tenants/B/invoices/99999999 with A's session
Expected evidence: raw 200/404 bodies; B's protected marker ZZ-B in the test response;
                   A's JWT and exact request in the report; Caido session id
Refutation:        test body is fingerprint-identical to the negative control and both reached the origin
Impact:            cross-tenant read of invoice PII (name, address, amount)
Done:              CONFIRMED cross-tenant read / DISPROVEN with origin check / blocked on account B
Stop:              90 minutes, 40 requests, stop on WAF 403 or account lockout
Run:               bug-bounty init ...; add ...; claim ...; attempt ...; coverage ...
```

## Example 2: the payload-first prompt, rewritten

**Bad**

```text
I have a PDF JavaScript payload. Find a program that accepts PDF uploads and
test every target until one works. Mark the ones that do not as false positives.
```

Why it fails: the target behavior is assumed. Most targets serve PDFs as
attachments or sanitize them; the payload cannot execute.

**Good**

```text
Target:            files.example.com (one program, not a list)
Mode:              HYPOTHESIS
Observed behavior: the share page renders an uploaded PDF inline in the browser preview
Hypothesis:        If the preview renders the PDF with an active JS engine in the
                   trusted origin, then a PDF with an embedded action executes script
                   in that origin and can read the session.
Cheapest test:     upload a PDF with a benign marker action; open the share link in the
                   same browser; check whether the marker executes in the origin
Baseline:          the same PDF served with Content-Disposition: attachment
Negative control:  a PDF without the marker action, on the same route
Expected evidence: console/DOM marker in the trusted origin; response headers; exact share URL
Refutation:        the preview is an image/attachment, the PDF is sandboxed, or the marker
                   does not execute in the target origin
Impact:            script execution in the file-sharing origin -> session/token theft
Done:              CONFIRMED execution / REFUTED by the behavior check
Stop:              one target, 30 minutes, stop after the behavior check fails
```

## Example 3: MAP ONLY, capped

```text
Target:            new-program.example (unfamiliar estate)
Mode:              MAP ONLY
Cap:               20% of the budget or 20 cells, whichever is smaller
Access:            one self-registered account; no admin role
Output:            one hypothesis with its cheapest test, plus explicit not_tested gaps
Stop:              when one high-value cell can be stated as a testable hypothesis,
                   or when the cap is reached
```

The map is not the deliverable. If the cap is reached with no hypothesis, the
kickoff is `blocked` on mapping, not `completed`.

## Example 4: continue, with state

**Bad**

```text
continue
```

**Good**

```text
Resume run targets/example/state/bug-bounty/20261206T... .
Current hypothesis: H-0003, cross-tenant invoice read.
Last evidence: A's session returned 200 for A's invoice; B's id returns 404 with A's session.
Next test: B's invoice with A's session, plus a non-existent id as the negative control.
Stop if the negative control and test are fingerprint-identical at the origin.
```

## Prompt lint

Run the checker before sending a kickoff:

```bash
python3 ~/skills/bug-bounty-kickoff/scripts/kickoff_lint.py --text "<prompt>"
```

A high-severity issue means the prompt will produce a lead, not a finding.
Rewrite it before the agent starts.
