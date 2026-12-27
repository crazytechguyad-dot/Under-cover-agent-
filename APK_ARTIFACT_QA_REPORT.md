# Undercover Agent — APK artifact verification report

Date: 2026-12-27
Source branch: `ui/profile-dropdowns-v1`
Latest verified source commit: `46623cfa443db6d689588e7cea8c48a159f1ae1f`
App version declared in source archive: 1.0.6 (versionCode 7)

## Latest artifact
- GitHub Actions push run: 113 — SUCCESS
- GitHub Actions PR run: 114 — SUCCESS
- Workflow artifact: `undercover-agent-unified-debug-apk`
- Artifact ID: `17977714430`
- Artifact ZIP size: 942,467 bytes
- Artifact ZIP SHA-256: `0a75fe76fd0add6653d2b7752f90232928813c037a9592130daa679d9ea7ec5a`
- Extracted APK size: 950,589 bytes
- Extracted APK SHA-256: `ddff5c60e425450c4b8bb39b456114b48482fa5086178eb998a4d1da01847b3e`

## Additional verification performed on the downloaded APK
- ZIP integrity test passed; no corrupt entries.
- Required package entries found: WebView HTML asset, AndroidManifest, classes.dex and Accessibility service XML.
- Confirmed packaged WebView asset contains all four main tabs, Bridge handshake, CONTROL_STATE handling, local WebSocket endpoint, manual approval flow and no-survey-submission disclosure.
- Extracted the packaged JavaScript and passed `node --check`.
- Ran the session runtime regression harness against the HTML extracted from this exact APK: PASS for event privacy, 200-event cap, duration formatting, BRIDGE_READY, CONTROL_STATE, BRIDGE_LOST pause behavior, START blocked without confirmed Bridge, secure-storage START gate, Accessibility START gate and failed Bridge-send behavior.
- DEX inspection of the previous artifact from the same app source confirmed MainActivity, SurveyAccessibilityService and BridgeSocketServer symbols. The latest APK contains the same app code; latest changes are test and test-fixture additions.

## New device-test fixture and CI tests
- Added `test-fixtures/accessibility-demo.html`: a synthetic offline page with radio, checkbox and text controls, no form submission, no network requests and no external assets.
- Added `tests/demo_fixture.test.py` and wired it into CI. The fixture-safety test passed in runs 113 and 114.
- Added runtime regression coverage for BRIDGE_LOST and for blocking START until a confirmed Bridge handshake. Both latest CI runs passed these tests.
- Interim runs 105 and 109–112 failed in the regression harness because the simulated state was not reset after the BRIDGE_LOST case. Corrected the test setup; runs 113 and 114 passed. This was a test-harness state issue, not an observed app failure.

## Not verified
- No Android emulator or physical Android device is attached to this environment; installation and interactive UI tests were NOT RUN.
- APK is a debug build, not a production-signed release.
- No Play Store policy approval, release signing or cross-browser compatibility claim is implied by these checks.

## Next device test
Install this debug APK on a spare/test Android device. Enable Accessibility only after reviewing the in-app disclosure. Open the synthetic demo page from `test-fixtures/accessibility-demo.html`, pair Bridge, verify BRIDGE_READY, confirm the question and controls appear in the snapshot, run a short session, pause, stop, disconnect and confirm the app returns to a safe stopped state. Keep auto-fill OFF and do not use real survey accounts or personal data during initial testing.
