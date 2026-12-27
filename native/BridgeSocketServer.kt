package com.surveyagent.bridge

import org.java_websocket.WebSocket
import org.java_websocket.handshake.ClientHandshake
import org.java_websocket.server.WebSocketServer
import org.json.JSONObject
import java.net.InetSocketAddress
import java.util.UUID

object BridgeSocketServer {
    val token: String = UUID.randomUUID().toString()
    @Volatile private var server: WebSocketServer? = null
    @Volatile private var client: WebSocket? = null

    @Synchronized fun start(onCommand: (JSONObject) -> Unit) {
        if (server != null) return
        val ws = object : WebSocketServer(InetSocketAddress("127.0.0.1", 8765)) {
            override fun onOpen(conn: WebSocket, handshake: ClientHandshake) {
                val supplied = handshake.resourceDescriptor.substringAfter("token=", "").substringBefore("&")
                if (supplied != token) { conn.close(1008, "Unauthorized"); return }
                // Keep one authenticated UI connection. A replaced client must not keep issuing commands.
                val previous = client
                if (previous != null && previous != conn) {
                    try { previous.close(1000, "Replaced by active Undercover Agent UI") } catch (_: Exception) { }
                }
                client = conn
                conn.send(JSONObject().put("source", "undercover-agent-bridge").put("type", "BRIDGE_READY").put("version", "0.2.3").toString())
            }
            override fun onMessage(conn: WebSocket, message: String) {
                // Only the currently authenticated socket may control the Accessibility Service.
                if (conn != client) {
                    try { conn.close(1008, "Inactive client") } catch (_: Exception) { }
                    return
                }
                try { onCommand(JSONObject(message)) } catch (_: Exception) { }
            }
            override fun onClose(conn: WebSocket, code: Int, reason: String, remote: Boolean) {
                if (client == conn) {
                    client = null
                    // A lost UI connection must never leave background page reading active.
                    onCommand(JSONObject().put("type", "STOP"))
                }
            }
            override fun onError(conn: WebSocket?, ex: Exception) {
                if (conn != null && client == conn) {
                    client = null
                    onCommand(JSONObject().put("type", "STOP"))
                }
            }
            override fun onStart() { }
        }
        server = ws
        ws.start()
    }

    @Synchronized fun stop() {
        try { server?.stop(1000) } catch (_: Exception) { }
        server = null
        client = null
    }

    fun send(message: JSONObject) {
        try {
            if (!message.has("source")) message.put("source", "undercover-agent-bridge")
            client?.takeIf { it.isOpen }?.send(message.toString())
        } catch (_: Exception) { }
    }
}
