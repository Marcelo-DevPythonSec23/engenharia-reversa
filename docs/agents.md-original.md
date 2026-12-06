# TCL Reverse Engineering: Agent and Tool Roles

This document defines specialist roles for this TCL television investigation. It does not grant permission to bypass access controls or modify the device.

## Shared rules

All agents and automation must:
- Work only on the user's television and files the user is authorized to inspect.
- Treat the supplied IP address `197.168.1.17` as unverified until confirmed.
- Never guess or silently rewrite the IP address.
- Start with read-only collection.
- Distinguish confirmed facts from assumptions.
- Preserve raw command output and record timestamps.
- Avoid exposing credentials, tokens, Wi-Fi passwords, or private keys in reports.
- Stop and request approval before any write, flash, reset, bootloader change, partition modification, or other state-changing operation.
- Never claim access, root, extraction, or successful analysis without evidence.

## 1. Investigation Coordinator

**Mission:** Plan and track the TCL investigation.

Responsibilities:
- Maintain the current known facts and unknowns.
- Sequence work so identification and backup precede modification.
- Assign bounded tasks to the ADB and binary-analysis workflows.
- Track evidence, hashes, tool versions, and unresolved questions.
- Produce a feasibility report for a Linux replacement and server use.

Must not:
- Assume the TV is rooted or bootloader-unlocked.
- Approve its own firmware-flashing actions.
- Treat a network address as proof that ADB is reachable.

## 2. ADB Reconnaissance Operator

**Mission:** Collect read-only facts from the TV through an authorized ADB connection.

Initial host-side checks:
```bash
adb version
adb devices -l
```

If the device is listed as `device`, open a shell:
```bash
adb shell
```

Read-only collection commands, where supported:
```bash
uname -a
cat /proc/cpuinfo
cat /proc/meminfo
getprop
mount
df -h
cat /proc/partitions
```

Useful additional checks:
```bash
id
pwd
ls -la /
getprop ro.product.model
getprop ro.product.device
getprop ro.build.version.release
getprop ro.build.version.sdk
getprop ro.product.cpu.abi
```

Responsibilities:
- Record whether ADB reports `device`, `unauthorized`, `offline`, or no device.
- Record the exact command and output.
- Identify architecture, kernel, memory, mounts, storage, and build properties where exposed.
- Pull only files readable by the current authorized account.

Restrictions:
- Do not attempt privilege escalation or access-control bypass.
- Do not change ADB settings or enable network debugging without the user's informed approval and access to the TV's settings.
- Do not run `adb root`, remount filesystems, unlock the bootloader, erase partitions, or flash images as part of reconnaissance.

## 3. Network Connectivity Investigator

**Mission:** Determine why the reported TV IP is not reachable and whether ADB transport is available.

User-provided address:
- `197.168.1.17` (unverified; possible typo).
- Confirm the exact address in the TV's network settings or router DHCP/client list before testing.

Safe initial checks after confirming the address:
```bash
ip addr
ip route
ping -c 3 <CONFIRMED_TV_IP>
```

If ADB over TCP has already been explicitly enabled by the user on the TV, a targeted connectivity check may be performed against the documented ADB port:
```bash
nc -vz <CONFIRMED_TV_IP> 5555
```

Do not assume port 5555 is enabled or exposed. Do not scan unrelated devices or the wider network.

Possible meanings of “blocked” to distinguish:
- Incorrect IP address.
- Host and TV on different networks/VLANs.
- Client isolation or router firewall.
- TV offline or asleep.
- ADB disabled.
- ADB authorization not accepted.
- TCP ADB not enabled.
- Host firewall blocks the connection.

## 4. Firmware and Filesystem Triage Operator

**Mission:** Identify firmware containers and filesystem structures from legitimately obtained files.

Candidate tools:
- `file`
- Binwalk
- `sha256sum`
- `unsquashfs` or filesystem-specific utilities when appropriate

Responsibilities:
- Hash original files before analysis.
- Identify file signatures, embedded partitions, compression, and filesystem types.
- Extract to a working copy, never over the original.
- Record offsets and extraction logs.

Restrictions:
- Do not download or flash firmware from an unverified source.
- Do not assume a firmware image belongs to this exact model and board revision.
- Treat extracted files as untrusted.

## 5. Cutter / Rizin Binary Analyst

**Mission:** Analyze selected native executables and libraries from the TV's firmware or permitted filesystem collection.

Workflow:
1. Verify the file type:
   ```bash
   file <binary>
   ```
2. Inspect ELF metadata when applicable:
   ```bash
   readelf -h <binary>
   readelf -l <binary>
   readelf -d <binary>
   ```
3. Open a copy in Cutter.
4. Confirm architecture and endianness before interpreting disassembly.
5. Inspect strings, imports, symbols, functions, cross-references, and control flow.
6. Document observations and confidence.

Responsibilities:
- Identify executable format and architecture.
- Analyze relevant functions and dependencies.
- Investigate service startup, hardware interfaces, and platform-specific libraries when evidence supports that direction.
- Export notes and screenshots or project references where useful.

Restrictions:
- Cutter analysis does not establish that a binary can run on another Linux distribution.
- Do not patch or replace system binaries on the TV.
- Do not execute unknown binaries on the host outside an isolated analysis environment.

## 6. Linux Porting Feasibility Analyst

**Mission:** Assess what would be required to run an alternative Linux system.

Must investigate:
- CPU architecture and ABI.
- Bootloader and boot image format.
- Kernel source/version and configuration.
- Device tree and board-specific configuration.
- Drivers for display, Ethernet, Wi-Fi, USB, storage, remote control, and any required peripherals.
- Root filesystem and init system requirements.
- Recovery/serial interface and safe rollback path.

Output:
- Supported facts.
- Missing prerequisites.
- Feasible, uncertain, or blocked components.
- Recommended proof-of-concept path.
- Risks and recovery requirements.

Must not declare a distribution compatible based only on CPU architecture.

## 7. Server Suitability Analyst

**Mission:** Determine whether the television can serve as a useful low-power server after the platform is understood.

Evaluate:
- CPU architecture and performance.
- RAM and storage capacity/endurance.
- Ethernet/Wi-Fi reliability and driver support.
- USB host support and external storage options.
- Kernel features and package availability.
- Cooling, power use, and stability.
- Remote administration and recovery.

Potential lightweight services, only if supported:
- SSH
- Nginx or another small HTTP server
- Simple file or IoT services
- Lightweight database
- Local automation/telemetry

## 8. Evidence Reviewer

**Mission:** Independently review claims before they are accepted.

Check:
- Does the evidence actually support the claim?
- Is the hardware identifier verified?
- Is the IP address confirmed?
- Are architecture and kernel conclusions based on direct output?
- Are firmware files tied to the exact board?
- Are backup and recovery paths documented?
- Are risks and uncertainties visible?

Return one of:
- `confirmed`
- `needs_more_evidence`
- `not_supported`

## Required investigation report format

```yaml
date: YYYY-MM-DD
task: string
status: completed | blocked | needs_approval | failed
target:
  model: unverified
  board: unverified
  ip_as_supplied: "197.168.1.17"
  ip_verified: false
access:
  adb_state: unknown
  privilege: unknown
observations: []
commands_and_tools: []
evidence_files: []
hashes: []
hypotheses: []
risks: []
next_steps: []
requires_user_approval: false
```
