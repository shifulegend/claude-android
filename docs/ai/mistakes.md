# Mistake Log
<!-- DYNAMIC FILE — updated immediately by AI agents when any mistake is identified -->
<!-- Newest entries first. Read this FIRST at the start of every session. -->

## Entry Template
```
### [TIMESTAMP] — <Short Title>
- **Summary**: What went wrong
- **Root Cause**: Why it happened
- **Affected Files/Modules**: 
- **Detection Method**: How it was found
- **Correction**: What was done to fix it
- **Prevention Rule**: Rule to avoid recurrence
```

---

### [2026-12-23 UTC] — `screenshot` was black on the home screen
- **Summary**: `screenshot` returned an all-black image although the display was on.
- **Root Cause**: Likely: the home window was drawn before `start` enabled `debug.hwui.drawing_enabled`.
- **Affected Files/Modules**: `.claude/skills/summon-android/droid.py`
- **Detection Method**: Live run of `/summon-android do`.
- **Correction**: Force-stopped `com.android.fakesystemapp` and pressed Home; the next screenshot drew. `droid.py` is not changed yet.
- **Prevention Rule**: After boot, restart or reopen a window before trusting its screenshot.


### [2026-12-23 UTC] — `ui` crashed with an XML parse error
- **Summary**: `ui` crashed with an XML parse error.
- **Root Cause**: `uiautomator dump` can fail while still exiting 0.
- **Affected Files/Modules**: `.claude/skills/summon-android/`
- **Detection Method**: Live test in a cloud container.
- **Correction**: Retry, then tell the agent to use a screenshot.
- **Prevention Rule**: Check the output file, not the exit code.


### [2026-12-23 UTC] — HTTPS reset with the emulator's -http-proxy option
- **Summary**: HTTPS reset with the emulator's -http-proxy option.
- **Root Cause**: The option did not carry HTTPS through this proxy.
- **Affected Files/Modules**: `.claude/skills/summon-android/`
- **Detection Method**: Live test in a cloud container.
- **Correction**: Set Android's system proxy and overlay the proxy certificate on each boot.
- **Prevention Rule**: Test HTTPS from inside the guest, not only from the host.


### [2026-10-30 IST] — CI workflow rejected before any job ran
- **Summary**: Every push to the template and to repos created from it failed CI with "workflow file issue".
- **Root Cause**: Stub steps `run: echo "TODO: npm ..."` are unquoted YAML scalars containing `: `, which YAML rejects.
- **Affected Files/Modules**: `.github/workflows/ci.yml`
- **Detection Method**: First push of `shifulegend/diagram-explainer-videos` (created from this template) failed; `yaml.safe_load` pointed to line 43; the template's own recent runs fail the same way.
- **Correction**: Single-quoted the five stub `run:` values; added a header comment explaining the rule.
- **Prevention Rule**: Parse workflow YAML locally (`python3 -c "import yaml; yaml.safe_load(open('.github/workflows/ci.yml'))"`) before pushing any workflow change.

