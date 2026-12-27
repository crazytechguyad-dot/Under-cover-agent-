# Undercover Agent V1.3 — quality and safety audit

Date: 2026-12-27

## Scope

Reviewed the unified Android source archive V1.2, embedded Undercover Agent V5.3 HTML, Android manifest, MainActivity, AccessibilityService, WebSocket server, and the separately built Browser Bridge 0.2.1 artifact.

## Findings corrected in V1.3

1. **Non-functional settings were presented as if implemented.** Removed automatic navigation, skip behavior, learning toggles and a medium-confidence mode. Only the implemented auto-fill switch remains.
2. **Automatic filling was enabled by default.** Changed the default to OFF. The user must explicitly enable it and accept the per-session consent prompt.
3. **Pairing token was exposed in the WebView UI and persisted in localStorage.** Removed the field and persistence. The token is now obtained only through the native Android bridge when opening the local WebSocket connection.
4. **Question detection used a fallback to the longest visible text.** Removed that fallback. The current conservative detector requires a visible question mark; this can miss valid prompts, but avoids treating arbitrary page text as a question.
5. **Session completion did not stop the native AccessibilityService.** Added a user-controlled “ZAKOŃCZ SESJĘ” action that sends STOP before recording completion.
6. **Unexpected WebSocket disconnection could leave the service running.** The server now sends STOP to the service on client close/error.
7. **Statistics wording implied completed surveys.** Changed labels to sessions and clarified that completion metrics describe user-marked sessions, not submitted surveys.
8. **Privacy wording was incomplete.** The UI now states that profile/answer data are local, not cloud-synced in this version, and do not have additional app-level database encryption.

## Automated checks added

- `scripts/validate_web.py`: extracts inline JavaScript, runs `node --check`, checks static DOM references, and asserts safe defaults and absence of non-functional settings/token persistence.
- `scripts/validate_android.py`: parses Android XML and checks manifest Accessibility binding, version metadata, loopback-only WebSocket binding, STOP-on-disconnect, explicit action approval and stale-snapshot rejection.
- `tests/matcher.test.cjs`: verifies Polish diacritic normalization (including ł), approved answer-memory matching, profile matching and refusal to guess unknown answers.
- GitHub Actions runs both validators before assembling the unified debug APK.

## Results in the local review environment

- WebView JavaScript syntax: PASS.
- Static DOM reference checks: PASS.
- Safe-default and token handling assertions: PASS.
- Android Manifest/resources XML parsing: PASS.
- Android manifest and bridge safety invariants: PASS.
- Answer-matcher tests (approved memory, profile, unknown question refusal): PASS.
- ZIP integrity of source and previous artifacts: PASS.

## Not yet verified

- The unified V1.3 APK has not yet been built by CI in this review.
- No installation or end-to-end test has been performed on a physical Android device.
- The previously available Browser Bridge 0.2.1 APK was produced by a separate bridge-only workflow. It is not the final single-APK Undercover Agent app.
- Accessibility compatibility varies by browser, website and Android version.
- No survey submission, automatic navigation, Supabase sync, cloud backup or multi-device sync is implemented.

## Next validation sequence

1. Build the unified APK using GitHub Actions.
2. Install only that unified APK on the target Android phone.
3. Enable the app's Accessibility Service and verify automatic local pairing without displaying a token.
4. Test START, PAUSE, STOP, finish-session and forced UI disconnect.
5. Use a harmless local demo form with a question mark and known/unknown answers.
6. Verify that auto-fill stays off by default, unknown/ambiguous questions do not cause actions, stale snapshots are rejected, and no submit action is ever sent.
7. Repeat with each browser individually; mark only tested browsers as verified.

## V1.3.2 — manual review queue (27.12.2026)
- Unknown questions now enter a local review queue instead of disappearing after the agent refuses to guess.
- The user must enter a non-empty truthful answer and explicitly approve it before it is added to the approved answer bank.
- Questions can be dismissed without saving; queue count is visible on the home dashboard.
- Review queue is stored locally in WebView storage, consistent with the current local-only architecture.
- No automatic page fill or survey submission is triggered by approving a queue item.
- Application-level encryption is NOT implemented. This remains a security priority and must be designed around Android Keystore/native encrypted storage before making any encryption claim.
