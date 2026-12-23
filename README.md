# Claude Android

A Claude Code skill that boots a lightweight Android emulator in a Linux cloud container and lets an agent read the screen, tap, type and install apps.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

```mermaid
flowchart LR
  A[You ask Claude] --> B[summon-android skill] --> C[QEMU in the container] --> D["Android 11 (AOSP Automated Test Device)"]
```

## Why

Cloud sessions have no phone and often no hardware virtualization. This skill uses the smallest official test image and exposes the screen as text, so an agent can drive it cheaply.

## Use it

Ask Claude, for example: "Install this APK on an emulator and tap through the sign-up screen."

Or give it a task directly:

```text
/summon-android do "install app.apk, open it and tap Sign in"
```

Or run it yourself:

```bash
python3 .claude/skills/summon-android/droid.py install
python3 .claude/skills/summon-android/droid.py start
python3 .claude/skills/summon-android/droid.py ui
```

## Install

Copy the skill to your personal skills folder to use it in any project:

```bash
mkdir -p ~/.claude/skills && cp -r .claude/skills/summon-android ~/.claude/skills/
```

The commands in `SKILL.md` assume the skill sits in the project; adjust the path if you copy it.

## Requirements

Linux x86_64, about 8 GB free disk, 5 GB free RAM, Python 3, access to dl.google.com.

Commands and first-time steps: [SKILL.md](.claude/skills/summon-android/SKILL.md).

## Status

Beta. Without hardware virtualization: boot about 8 minutes, a screen read about 25 seconds. 32-bit x86 apps only. The hardware-virtualization path is untested.

Internet: HTTPS through the container's proxy, set up automatically on `start`.

## Licence

This repository is [MIT](LICENSE). The Android SDK and system image are downloaded from Google at install time under the Android SDK license (developer.android.com/studio/terms). They are not part of this repository.
