#!/usr/bin/env python3
import re, subprocess, sys
from pathlib import Path
html_path = Path(sys.argv[1])
html = html_path.read_text(encoding="utf-8")
scripts = re.findall(r"<script[^>]*>(.*?)</script>", html, re.S | re.I)
if not scripts:
    raise SystemExit("FAIL: no inline script found")
js = "\n".join(scripts)
run = subprocess.run(["node", "--check"], input=js, text=True, capture_output=True)
if run.returncode:
    print(run.stderr)
    raise SystemExit("FAIL: JavaScript syntax")
ids = set(re.findall(r'\bid=["\']([^"\']+)', html))
refs = set(re.findall(r'getElementById\(["\']([^"\']+)["\']\)', js))
missing = sorted(refs - ids)
if missing:
    raise SystemExit("FAIL: missing static DOM IDs: " + ", ".join(missing))
declared_functions = set(re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)\s*\(', js))
inline_handlers = set(re.findall(r"\bon(?:click|change|input|submit)=[\"']\s*([A-Za-z_$][\w$]*)\s*\(", html))
missing_handlers = sorted(inline_handlers - declared_functions)
if missing_handlers:
    raise SystemExit("FAIL: undefined inline handlers: " + ", ".join(missing_handlers))
for forbidden in ("autoNext", "unknownMode", "learnCorrections", "learnAccepted", "confidence"):
    if forbidden in html:
        raise SystemExit("FAIL: non-implemented setting still exposed: " + forbidden)
checks = {
    "auto-fill defaults off": 'defaultAutomation={autoFill:"off"}' in js,
    "no pairing token persistence": 'surveyAgentBridgeToken' not in js,
    "no token input in UI": 'id="bridgeToken"' not in html,
    "question recognition requires question mark": 'texts.find(t=>t.includes("?")&&t.length<500)||""' in js,
    "session completion sends STOP": 'function finishSession(){if(!activeSession)return;bridgeSend("STOP")' in js,
    "unknown questions enter manual review queue": 'if(!match){queueForReview(question,msg.domain||"");}' in js,
    "review answers require user-entered content": 'if(!item||!answer){alert("Wpisz prawdziwą odpowiedź przed zatwierdzeniem.");return}' in js,
    "review queue persists locally": 'surveyAgentReviewQueue' in js,
    "storage corruption blocks legacy migration": 'if(!storageReady)return {}' in js and 'if(!storageReady)return ""' in js,
    "storage write failures are visible": 'save-error' in js and 'storageNotice' in html,
    "legacy keys are removed only after successful native write": 'if(ok){storageStatus="ok";[' in js,
    "session event recorder is defined": "function recordSessionEvent(" in js,
    "session event history is bounded": "activeSession.events.length>200" in js,
    "history labels are defined": "const HISTORY_EVENT_LABELS=Object.freeze(" in js,
    "session duration formatter is defined": "function formatSessionDuration(" in js,
    "diagnostics expose native app status": 'id="diagNative"' in html and 'put("diagNative"' in js,
    "diagnostics distinguish local matcher from cloud AI": 'id="diagEngine"' in html and "bez zewnętrznego modelu AI" in js,
    "diagnostics track actual browser snapshot": "lastBridgeSnapshotAt=Date.now()" in js and 'lastBrowserPackage=String(msg.packageName||"")' in js,
    "diagnostics require Bridge ready acknowledgement": "const connected=bridgeConnected===true" in js and "BRIDGE_READY" in js,
    "diagnostics report four independent core checks": "passed===4" in js and "4/4 podstawowe kontrole przeszły." in js,
    "agent start requires healthy encrypted storage": 'if(!storageReady||storageStatus!=="ok")' in js,
    "agent start requires Android accessibility": 'if(!window.AndroidBridge||!access)' in js,
    "agent start checks Bridge send result": 'if(!sent){agentState="paused"' in js,
    "runtime save returns secure persistence result": "return persistSecureState()" in js[js.index("function saveRuntime("):js.index("function bridgeSend(")],
    "session events store metadata only": 'activeSession.events.push({type:safeType,at:new Date().toISOString()})' in js,
    "native CONTROL_STATE acknowledgements are handled": 'if(type==="CONTROL_STATE")' in js,
    "START button requires bridge, accessibility and storage": 'if(startButton)startButton.disabled=!connected||!access||!storageOk' in js,
    "bridge start and stop states are labelled": 'bridge_running:"Bridge potwierdził START"' in js and 'bridge_stopped:"Bridge potwierdził STOP"' in js,
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit(1)
print("PASS: JavaScript syntax and static DOM references")
