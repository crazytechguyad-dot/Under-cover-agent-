const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const html = fs.readFileSync(process.argv[2], "utf8");
const js = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/gi)].map(x => x[1]).join("\n");

function extractBetween(startMarker, endMarker, label) {
  const start = js.indexOf(startMarker);
  assert.notEqual(start, -1, label + " must exist");
  const end = js.indexOf(endMarker, start + startMarker.length);
  assert.notEqual(end, -1, "end marker for " + label + " must exist");
  const source = js.slice(start, end).trim();
  assert.ok(source.endsWith("}"), label + " must include its closing brace");
  return source;
}

const duration = extractBetween("function formatSessionDuration(", "function recordSessionEvent(", "duration formatter");
const recorder = extractBetween("function recordSessionEvent(", "function saveStats(", "session event recorder");
const saveRuntime = extractBetween("function saveRuntime(", "function bridgeSend(", "runtime persistence");
const start = extractBetween("function startAgent(", "function pauseAgent(", "agent start");
const bridgeHandler = extractBetween("function handleBridgeMessage(", "\nwindow.handleSurveyAgentBridgeMessage", "bridge message handler");
const nativeBridge = { isAccessibilityEnabled: () => true };
let diagRuns = 0;
const ctx = {
  activeSession: { events: [] }, persistSecureState: () => true, Date, Math, String, Number, Object, Array, Set,
  AndroidBridge: nativeBridge, window: { confirm: () => true, AndroidBridge: nativeBridge },
  document: { getElementById: () => ({ textContent: "" }) },
  storageReady: true, storageStatus: "ok", bridgeConnected: true, agentState: "stopped",
  stats: { started: 0 }, secureState: {}, automation: { autoFill: "off" },
  appliedQuestions: new Set(), seenQuestions: new Set(), bridgeConnected: false,
  lastBridgeSnapshot: null, lastBridgeSnapshotAt: 0, lastBrowserPackage: "",
  recordAgentEvent() {}, renderBridgeFeed() {}, processSnapshot() {}, finishSession() {},
  runDiagnostics() { diagRuns++; }, renderAgent() {}, renderStats() {},
  bridgeSend() { return true; }
};
vm.createContext(ctx);
vm.runInContext(recorder + "\n" + duration + "\n" + saveRuntime + "\n" + start + "\n" + bridgeHandler, ctx);

ctx.recordSessionEvent("started", { question: "PRIVATE SURVEY ANSWER", text: "DO NOT STORE" });
assert.equal(ctx.activeSession.events.length, 1);
assert.equal(ctx.activeSession.events[0].type, "started");
assert.ok(!JSON.stringify(ctx.activeSession.events).includes("PRIVATE SURVEY ANSWER"));
for (let i = 0; i < 250; i++) ctx.recordSessionEvent("question", { text: "sensitive" });
assert.equal(ctx.activeSession.events.length, 200, "event history must be capped at 200");
assert.match(ctx.formatSessionDuration("2026-01-01T00:00:00Z", "2026-01-01T00:01:05Z"), /1 min 5 s/);
assert.equal(ctx.formatSessionDuration("invalid", "invalid"), "—");

ctx.activeSession = { events: [] };
ctx.handleBridgeMessage({ source: "undercover-agent-bridge", type: "BRIDGE_READY" });
assert.equal(ctx.bridgeConnected, true, "BRIDGE_READY must confirm the native connection");
assert.equal(diagRuns, 1, "connection diagnostics must refresh after BRIDGE_READY");
ctx.handleBridgeMessage({ source: "undercover-agent-bridge", type: "CONTROL_STATE", running: true, paused: false });
assert.equal(ctx.agentState, "running");
assert.equal(ctx.activeSession.status, "active");
ctx.handleBridgeMessage({ source: "undercover-agent-bridge", type: "CONTROL_STATE", running: false, paused: true });
assert.equal(ctx.agentState, "paused");
assert.equal(ctx.activeSession.status, "paused");
ctx.handleBridgeMessage({ source: "undercover-agent-bridge", type: "CONTROL_STATE", running: false, paused: false });
assert.equal(ctx.agentState, "stopped");
assert.equal(ctx.activeSession.status, "paused");

ctx.activeSession = { events: [] };
ctx.agentState = "running";
ctx.bridgeConnected = true;
ctx.handleBridgeMessage({ source: "undercover-agent-bridge", type: "BRIDGE_LOST" });
assert.equal(ctx.bridgeConnected, false, "BRIDGE_LOST must clear confirmed connection");
assert.equal(ctx.agentState, "paused", "Bridge loss must pause the session");
assert.equal(ctx.activeSession.status, "paused");


ctx.activeSession = null;
ctx.storageReady = false;
ctx.startAgent();
assert.equal(ctx.activeSession, null, "agent must not start when secure storage is unavailable");
ctx.storageReady = true;
ctx.AndroidBridge.isAccessibilityEnabled = () => false;
ctx.startAgent();
assert.equal(ctx.activeSession, null, "agent must not start without Android accessibility");
ctx.AndroidBridge.isAccessibilityEnabled = () => true;
ctx.agentState = "stopped";
ctx.bridgeConnected = false;
const bridgeActions = [];
ctx.bridgeSend = action => { bridgeActions.push(action); return true; };
ctx.startAgent();
assert.equal(ctx.activeSession, null, "agent must not start without a confirmed Bridge connection");
assert.equal(ctx.agentState, "stopped");
assert.deepEqual(bridgeActions, ["HELLO"], "disconnected START may only request a Bridge handshake");
ctx.bridgeConnected = true;
ctx.bridgeSend = () => false;
ctx.startAgent();
assert.equal(ctx.agentState, "paused", "failed Bridge send must not leave the agent running");
assert.equal(ctx.activeSession.status, "paused");
ctx.activeSession = null;
ctx.agentState = "stopped";
ctx.bridgeSend = () => true;
ctx.startAgent();
assert.equal(ctx.agentState, "running", "healthy prerequisites and Bridge send should allow start");
assert.equal(ctx.activeSession.status, "active");
console.log("PASS: session history privacy, event cap, duration formatting and safe START gates");
