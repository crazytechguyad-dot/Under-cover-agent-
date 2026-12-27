# Undercover Agent migration record

Source: https://github.com/crazytechguyad-dot/Survey-Agent
Imported snapshot: browser-first-ux at c9d829f6d0c8b67d03fd1c38c5db3c6e83eb07c9

This repository contains the 24-file browser-first source snapshot, including the UX prototype, ADR, validation scripts, tests, and two source ZIP archives. Text documentation and top-level source files were rebranded to Undercover Agent. The archive filenames and CI artifact name were rebranded; the binary ZIP contents remain unchanged.

## Git history and metadata
This migration is a content snapshot, not a full Git mirror. The source commit graph, all source branch refs, tags, issues, and PR review threads have not been recreated. The source commit IDs and messages are retained below for traceability:
- 20088ffff15d99f077b13e90aa37d63fb5da9214 — Fix CI trigger and strengthen source verification
- 3f3c977c6788c145d5abba2a996aca0e9854c651 — Add files via upload
- 2244f3fb60a5c988c0b2e5343197f79ffd75b058 — ci: fix Android SDK setup for unified build
- 17bfa6f4dd98b289971d46aeef0d70f76fce5171 — ci: build unified Survey Agent from uploaded source archive
- 3ed11c7121f8c87f69f571b79edda49fad09b8d9 — Add files via upload
- c6e27c1e59cfdb98a265244ac9dd1e94b6beb264 — Add files via upload
- 09ed02859f180235df3377f80b21b904604da913 — Initial commit
- c9d829f6d0c8b67d03fd1c38c5db3c6e83eb07c9 — Browser-first UX prototype and architecture decision snapshot

## Remaining technical work
- The ZIP archives still contain legacy Android identifiers, asset paths, and app labels. A fully rebranded APK requires unpacking and editing the Android source, then rebuilding and testing it.
- The current CI workflow deliberately retains the original internal source-folder and asset paths so it can still find the unmodified archive contents. CI must be run to verify this migrated workflow.
- PR #5's prototype and ADR are design/review material, not proof that the in-app browser is implemented in the APK.
- Physical-device tests remain NOT RUN unless separately documented with actual device evidence.
