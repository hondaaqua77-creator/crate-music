set -x
A=com.hondaatsushi.crate
adb install -r app/android/app/build/outputs/apk/debug/app-debug.apk
adb logcat -c
adb shell monkey -p $A -c android.intent.category.LAUNCHER 1
for i in $(seq 1 60); do adb shell run-as $A ls files/selftest.json >/dev/null 2>&1 && break; sleep 5; if [ $i = 8 ]; then adb exec-out screencap -p > /tmp/mid.png; fi; done
adb exec-out screencap -p > /tmp/end.png
adb logcat -d | grep SELFTEST | tail -20
adb shell run-as $A cat files/selftest.json | tee /tmp/r.json
grep -q '"ok":true' /tmp/r.json
