[app]
title = AURELORA AI
package.name = aureloraai
package.domain = org.aurelora
source.dir = .
source.include_exts = py,json,txt,md,png,jpg,svg,kv
source.exclude_dirs = tests,logs,.git,.github,__pycache__,storage/conversations
source.include_patterns = datasets/*/*.json,datasets/*/*.txt,models/*/*.json,documentation/*.md
version = 2.2.0
requirements = python3,kivy==2.3.0
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,ACCESS_NETWORK_STATE,RECORD_AUDIO,CALL_PHONE,SEND_SMS,READ_SMS,READ_CONTACTS,CAMERA,VIBRATE,SYSTEM_ALERT_WINDOW,FOREGROUND_SERVICE,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.api = 34
android.build_tools_version = 34.0.0
android.accept_sdk_license = True
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a
android.allow_backup = True
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
