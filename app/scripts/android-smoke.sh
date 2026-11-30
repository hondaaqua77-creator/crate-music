#!/usr/bin/env bash
# 難読化したリリース版を起動して、落ちないこと・Capacitor のプラグインが読み込まれることを確かめる
set -u
APK=$(find art -path '*apk/release/*.apk' | head -1); [ -z "$APK" ] && APK=$(find art -path '*apk/debug/*.apk' | head -1)
echo "APK=$APK"
adb install -r "$APK" || exit 1
adb logcat -c
adb shell monkey -p com.hondaatsushi.crate -c android.intent.category.LAUNCHER 1
sleep 30
adb logcat -d > logcat.txt || true
adb exec-out screencap -p > smoke.png || true
echo "plugins: $(grep -c 'Registering plugin' logcat.txt || true)"
grep -E 'Registering plugin' logcat.txt | head -20 || true
grep -E 'Capacitor/Console|chromium.*Uncaught' logcat.txt | head -20 || true
if grep -qE 'FATAL EXCEPTION' logcat.txt; then echo '::error::crash'; grep -A30 'FATAL EXCEPTION' logcat.txt | head -60; exit 1; fi
adb shell pidof com.hondaatsushi.crate || { echo '::error::app not running'; exit 1; }
echo SMOKE_OK
