# ADR-001: Browser-first product architecture

Status: PROPOSED — requires implementation and device validation
Date: 2026-12-27

## Decision in brief
Make an in-app browser the primary experience. The page gets the full usable viewport. AI is a contextual bottom sheet that starts collapsed, can be expanded, and never permanently consumes half the screen. Keep external-browser Accessibility mode as an explicitly optional compatibility path until the in-app engine proves reliable.

## Why this is the product differentiator
The user should never have to mentally join two separate apps or guess what the agent sees. The page, detected question, answer provenance, confidence, and action status belong to one coherent experience. The agent should feel like a quiet co-pilot, not a control console.

## UX contract
- Browser canvas occupies the available screen; browser chrome is compact and unobtrusive.
- Collapsed AI bar shows one-line state: Ready / Reading / Needs approval / Paused / Stopped / Error.
- Expanded sheet shows the exact detected question, detected controls, answer source, confidence/reason, and one clear next action.
- A tap on a detected question highlights its corresponding page element; stale highlights disappear when the page changes.
- START, PAUSE and STOP are always reachable; STOP is never hidden behind a modal or a scroll.
- No raw DOM, stack traces, socket details, or pairing tokens in normal UX.
- No automatic survey submission. No silent navigation. Autofill remains opt-in and each proposed write is reviewable.
- Unknown or ambiguous answers go to a review queue; never invent a response.

## Architecture comparison
| Option | UX | Strengths | Risks / limits | Decision |
|---|---|---|---|---|
| External browser + Accessibility/Bridge | Split context; user leaves app | Broad browser choice | Accessibility tree varies; background/service lifecycle; local socket complexity; pairing failure modes | Keep as optional fallback |
| In-app WebView + typed native bridge | One coherent screen | DOM visibility in owned WebView; direct UI integration; compact contextual assistant | Cookies/login compatibility, file uploads, downloads, popup handling, anti-bot policies, CAPTCHA, origin isolation, WebView version variance | Primary path; validate before replacing fallback |
| Hybrid | Seamless default with escape hatch | Better coverage and user choice | More code paths and QA | Target architecture |

## Safe AI contract
AI does not receive arbitrary JavaScript execution. It can return a typed proposal such as:
- ObserveQuestion
- ObserveOptions
- ProposeAnswer
- RequestUserApproval
- FillApprovedField
The native Action Validator verifies origin allowlist, current page/session nonce, element identity, field type, freshness, user approval, and session state. The browser adapter alone performs the narrow action. No credentials/password values are extracted. Never submit the form.

## Learning that is honest and reversible
Store only user-confirmed corrections with question context, normalized answer, source, timestamp, and version. Require explicit consent before syncing. Let the user inspect, edit, export, and delete each learned item. Treat repeated corrections as ranking signals, not automatic model training. Never learn from unapproved AI guesses.

## Performance targets (targets, not measured results)
- Local question detection should feel immediate; show a stable state while parsing.
- Prefer deterministic local answer-bank/profile matching before any network model call.
- Call cloud reasoning only for ambiguous interpretation or no confident local match.
- Cancel stale model requests when navigation or page mutation invalidates their context.
- Cache only non-sensitive, versioned derived data; avoid retaining full page contents by default.
- Instrument p50/p95 detection-to-suggestion latency, correct question detection, false-positive rate, and approval/rejection rate. Publish no metric until measured on representative fixtures and devices.

## Required validation before changing default
1. Compare WebView and Accessibility using the same offline fixtures.
2. Test login/cookies, redirects, dynamic DOM, SPA navigation, keyboard, viewport resize, file upload/download, popup links, offline/error pages and process death.
3. Security test origin spoofing, hostile iframe, stale element IDs, navigation races, prompt injection in page text, and unauthorized write attempts.
4. Test STOP during parsing, model request, field fill, rotation, backgrounding and renderer crash.
5. Usability test: can a first-time user explain what the agent sees, why an answer was proposed, and how to stop it without coaching?
6. Do not remove the existing Accessibility path until device QA shows the new path is safer and more reliable for the supported scope.

## Current evidence
The existing CI has validated the legacy unified debug build and static/runtime regression harnesses. It has not validated this proposed in-app browser implementation or physical-device behavior. This ADR and the accompanying HTML are design artifacts, not shipped application features.
