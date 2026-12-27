# Undercover Agent — unified Android app

Single-APK Android project containing the Undercover Agent WebView UI, conservative answer matching, native AccessibilityService and authenticated loopback WebSocket. See [README_PL.md](README_PL.md) for Polish setup and limitations.

Build with GitHub Actions workflow `Build Undercover Agent APK`. The workflow runs WebView static validation and builds `:app:assembleDebug`. A successful build is not a substitute for testing on a physical Android device.
