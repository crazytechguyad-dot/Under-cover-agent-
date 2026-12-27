# Undercover Agent Bridge protocol — 0.2.3

## Transport and authentication
- WebSocket listens on device loopback only: `127.0.0.1:8765`.
- Authentication uses the short-lived per-process token supplied by the native Android bridge in the WebSocket query parameter.
- Only one authenticated UI connection is active at a time. A newer connection replaces the previous one; replaced sockets cannot send commands.
- Closing or losing the active UI connection forces native STOP.

## Bridge → client
```json
{"source":"undercover-agent-bridge","type":"BRIDGE_READY","version":"0.2.3"}
{"type":"CONTROL_STATE","running":true,"paused":false}
{"type":"QUESTION_DETECTED","snapshotId":"...","packageName":"com.android.chrome","eventType":2048,"capturedAt":1730000000000,"elements":[{"id":0,"text":"Question text","description":"","className":"android.widget.TextView","clickable":false,"checkable":false,"checked":false,"editable":false,"enabled":true,"viewId":""}]}
{"type":"ACTION_RESULT","ok":true,"id":7,"snapshotId":"..."}
```

## Client → Bridge
```json
{"source":"undercover-agent","type":"START","sessionId":123,"settings":{"autoFill":"off"}}
{"source":"undercover-agent","type":"PAUSE","sessionId":123}
{"source":"undercover-agent","type":"STOP"}
{"source":"undercover-agent","type":"CLICK","id":4,"snapshotId":"...","approved":true}
{"source":"undercover-agent","type":"SET_TEXT","id":7,"snapshotId":"...","approved":true,"text":"user-approved value"}
```

## Safety invariants
- `CLICK` and `SET_TEXT` require `approved=true` and the exact `snapshotId` from the latest snapshot.
- Element IDs are ordinals in the latest snapshot, not persistent Android view IDs. The native service rechecks the node signature immediately before acting.
- Password values and editable field contents are excluded from snapshots.
- The service reads only allowlisted browser packages and only while a user-started session is running.
- The service never submits a survey. Submission remains a user action.
- A disconnected or replaced client cannot continue controlling the service.
