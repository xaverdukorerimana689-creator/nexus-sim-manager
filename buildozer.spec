[app]
title = NEXUS SIM Manager
package.name = nexussimmanager
package.domain = org.nexus.demo
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt
version = 1.2.0
requirements = python3==3.13.9,hostpython3==3.13.9,kivy==2.3.1
orientation = portrait
fullscreen = 0
android.api = 33
android.minapi = 24
android.ndk = 25b
android.ndk_api = 24
android.archs = arm64-v8a
android.allow_backup = True
android.accept_sdk_license = True
android.permissions = WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
presplash.color = #0A1F44
icon.filename = %(source.dir)s/assets/icon.png
android.logcat_filters = *:S python:D
[buildozer]
log_level = 2
warn_on_root = 1
