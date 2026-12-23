---
name: summon-android
description: Download, boot and drive a lightweight Android 11 emulator inside a Linux cloud container, with commands to read the screen, tap, type, screenshot and install APKs. Use when asked to run or test an Android app and no device is available.
---

# Android emulator for agents

Uses Google's AOSP Automated Test Device image (32-bit x86), the smallest official one.

## Check first
- Linux x86_64, about 8 GB free disk and 5 GB free RAM, access to `dl.google.com`.
- Without `/dev/kvm` the CPU is emulated: boot took about 8 minutes, a screen read about 25 seconds.
- Using the SDK means accepting Google's Android SDK license
  (developer.android.com/studio/terms). Tell the user before installing.

## Run
```bash
D=.claude/skills/summon-android/droid.py
python3 $D install
python3 $D start     # waits for boot; give it 10 minutes or run in background
python3 $D ui        # elements as: x y (*=clickable) label
python3 $D tap-text "OK"
python3 $D adb install -t app.apk
python3 $D stop
```

## Agent loop
`ui` to see, `tap` / `type` / `key` to act, then `ui` again to confirm.
Prefer `ui` over screenshots: it is text and needs no drawing.

## Limits
- The image has no launcher, Settings or browser. Install the app under test.
- 32-bit x86 only: apps that ship just arm64 or x86_64 native code will not install.
- Screen drawing is off at boot. Run `screenshot` once, then (re)open the app, then take it again.
- Do not run alongside the Windows VM: together they exceeded 16 GB.
- The KVM branch is untested. The container is temporary.
