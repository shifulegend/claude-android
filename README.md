# Claude Android

A Claude Code skill that boots a lightweight Android emulator in a Linux cloud container and lets an agent read the screen, tap, type and install apps.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Sponsor](https://img.shields.io/github/sponsors/shifulegend?label=Sponsor&logo=github&color=ea4aaa)](https://github.com/sponsors/shifulegend)

```mermaid
flowchart LR
  A[You ask Claude] --> B[summon-android skill] --> C[QEMU in the container] --> D["Android 11 (AOSP Automated Test Device)"]
```

## Why

Cloud sessions have no phone and no hardware virtualization. This skill uses the smallest official test image and exposes the screen as text, so an agent can drive it cheaply.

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

## Things to try

**Smoke-test a build before anyone installs it.**

```text
/summon-android do "install app-debug.apk, open it, go through onboarding and report any crash with its stack trace"
```

**Turn a vague bug report into reproduction steps.**

```text
/summon-android do "follow this bug report, reproduce the crash and save the logcat lines around it"
```

**Catch layouts that break for real users.**

```text
/summon-android do "open each screen with dark mode on and font size at 130%, screenshot them and point out clipped text"
```

**Pull the network out mid-action.**

```text
/summon-android do "start a sync, turn off Wi-Fi and mobile data, and tell me what the app shows"
```

**Check your deep links land where they should.**

```text
/summon-android do "open myapp://invite/123 and confirm the invite screen appears"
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

Boot about 8 minutes the first time, about 3 after that, a screen read about 25 seconds. 32-bit x86 apps only.

Internet: HTTPS through the container's proxy, set up automatically on `start`.

## Support Claude Android

Claude Android is free and MIT-licensed. Sponsorships fund testing on more Android versions and devices, and ongoing maintenance.

- **Individuals:** [Sponsor on GitHub](https://github.com/sponsors/shifulegend) (monthly or one-time)
- **Companies:** logo placement and maintenance sponsorship tiers are available on [GitHub Sponsors](https://github.com/sponsors/shifulegend).

## Licence

This repository is [MIT](LICENSE). The Android SDK and system image are downloaded from Google at install time under the Android SDK license (developer.android.com/studio/terms). They are not part of this repository.
