#!/usr/bin/env python3
import re, sys
from pathlib import Path
import xml.etree.ElementTree as ET
root = Path(__file__).resolve().parents[1]
manifest = ET.parse(root / 'app/src/main/AndroidManifest.xml').getroot()
android = '{http://schemas.android.com/apk/res/android}'
services = [x for x in manifest.findall('application/service') if x.get(android+'name') == '.SurveyAccessibilityService']
assert services, 'Accessibility service missing from manifest'
assert services[0].get(android+'permission') == 'android.permission.BIND_ACCESSIBILITY_SERVICE'
assert services[0].get(android+'exported') == 'true'
ET.parse(root / 'app/src/main/res/xml/accessibility_service_config.xml')
gradle = (root / 'app/build.gradle.kts').read_text()
assert 'versionCode = 7' in gradle and 'versionName = "1.0.6"' in gradle
activity = (root / 'app/src/main/java/com/surveyagent/bridge/MainActivity.kt').read_text()
assert 'AndroidKeyStore' in activity and 'AES/GCM/NoPadding' in activity
assert 'getSecureDataResult()' in activity and 'setSecureData(json: String)' in activity
assert 'KEY_MISSING' in activity and 'DECRYPT_FAILED' in activity
assert 'Never generate a replacement key while reading' in activity
assert 'getOrCreateEncryptionKey()' not in activity[activity.index('private fun readEncryptedDataResult'):activity.index('private fun writeEncryptedData')]
assert 'getAppVersion(): String = "1.0.6"' in activity
bridge = (root / 'app/src/main/java/com/surveyagent/bridge/BridgeSocketServer.kt').read_text()
service = (root / 'app/src/main/java/com/surveyagent/bridge/SurveyAccessibilityService.kt').read_text()
assert 'InetSocketAddress("127.0.0.1", 8765)' in bridge
assert 'onCommand(JSONObject().put("type", "STOP"))' in bridge
assert 'if (conn != client)' in bridge
assert 'close(1008, "Inactive client")' in bridge
assert 'Replaced by active Undercover Agent UI' in bridge
assert '0.2.3' in bridge
assert 'command.optBoolean("approved", false).not()' in service
assert 'requestedSnapshot != lastSnapshotId' in service
assert 'node.isPassword' in service
html = (root / 'app/src/main/assets/undercover_agent.html').read_text()
assert 'AndroidBridge.getSecureDataResult()' in html and 'AndroidBridge.setSecureData' in html
assert 'storageStatus==="error"' not in html or 'status:"error"' in html
assert 'if(!storageReady)return {}' in html and 'if(!storageReady)return ""' in html
assert 'save-error' in html and 'storageNotice' in html
assert 'dodatkowego szyfrowania aplikacyjnego' not in html
print('PASS: Android manifest, Accessibility config, Keystore AES-GCM storage, app version and safety invariants')
