# TCL TV Reverse Engineering

## Project overview

**Project type:** Authorized hardware and firmware reverse engineering  
**Target:** TCL Smart TV, reportedly from around 2018  
**Reported platform:** Realtek RDT2984D Cast ICA  
**Primary tools:** Android Debug Bridge (ADB) and Cutter (Rizin)  
**Secondary tools:** Binwalk, Ghidra (if host resources permit), `file`, `readelf`, `objdump`, `strings`, TShark  
**End goal:** Understand the television's hardware/software boot chain and determine whether its stock operating system can be replaced with a suitable Linux system so the television can be repurposed as a small server.

This project is specifically about the TCL television. It is separate from any broader multi-agent cybersecurity platform.

## Current known information

- The target is a TCL television described in earlier discussions as a 2018 Android TV.
- The platform was identified in prior discussion as Realtek RDT2984D Cast ICA. This identification must be verified against the exact model, board markings, system properties, or firmware metadata.
- A previous display symptom was described as pink/green image output.
- Earlier investigation reportedly involved limited or non-root system access.
- ADB is intended to be the primary interface for initial system reconnaissance and file collection.
- Cutter is intended for static analysis of native executables and firmware components.
- The current TV IP address is `192.168.1.29` (per agents.md, confirmed live on 2026-12-04: ADB over TCP authorized, same device by wlan0 MAC f0:a3:b2:63:3c:7f). OUTDATED and NOT to be used: `192.168.1.17` (observed 2026-11-19) and `197.168.1.17` (original user-supplied value, typo).
- The earlier “IP blocked” symptom is RESOLVED: it was the outdated address. With `192.168.1.29`, TCP ADB on 5555 is reachable and authorized.

## Primary objective

Investigate whether the stock system can be replaced by a compatible Linux installation and whether the hardware can reliably operate as a server.

Potential server roles, only if hardware and driver support permit:
- SSH administration
- Lightweight HTTP service
- Local DNS or network utility service
- Small file service
- IoT or telemetry collector
- Lightweight database or automation service

Do not assume that Docker, a modern kernel, Wi-Fi, Ethernet, USB storage, or any particular distribution will work until verified.

## Investigation principles

1. **Identify before modifying.** Determine the exact TV model, board revision, SoC, architecture, RAM, storage, kernel, bootloader, and firmware.
2. **Read-only first.** Initial work should collect facts without changing device state.
3. **Preserve originals.** Acquire and hash firmware/partition images before any modification, where legitimately accessible.
4. **Recovery before flashing.** Do not write to partitions or flash firmware until a tested recovery method and correct image are available.
5. **Do not assume root.** ADB shell access does not imply root or permission to read protected partitions.
6. **Keep analysis isolated.** Treat firmware and executables as untrusted; analyze copies in a controlled environment.
7. **Record evidence.** Save command output, timestamps, hashes, tool versions, and uncertainty.
8. **No blind firmware replacement.** A generic ARM/MIPS Linux image is not automatically compatible with a TV board.

## Tool responsibilities

### ADB
Use ADB for:
- Discovering whether the TV is visible to the host.
- Checking the device state and ADB authorization.
- Opening a shell when authorized.
- Collecting system properties, kernel information, CPU information, memory, mounts, storage, and logs.
- Pulling files that the current account is permitted to access.

ADB does not automatically bypass access controls, unlock the bootloader, provide root, or expose protected partitions.

### Cutter / Rizin
Use Cutter for:
- Inspecting native executable files, especially ELF binaries.
- Identifying architecture and binary metadata.
- Examining strings, imports, symbols, functions, cross-references, and disassembly.
- Understanding selected userspace components after they have been collected safely.

Cutter is not a firmware flasher, bootloader unlocker, filesystem extractor, or complete firmware-porting environment.

### Supporting tools
- **Binwalk:** identify firmware components and embedded filesystems.
- **`file`, `readelf`, `objdump`, `strings`:** basic file and ELF triage.
- **Ghidra:** deeper decompilation and multi-architecture analysis, subject to host RAM/CPU limits.
- **TShark:** analyze authorized network traffic if network behavior becomes relevant.

## High-level workflow

1. Confirm exact model and board revision.
2. Confirm the TV's current IP address and what “blocked” means.
3. Verify host-to-TV network reachability.
4. Check ADB availability and authorization.
5. Collect read-only system facts.
6. Identify CPU architecture, kernel, RAM, storage, partitions, and bootloader clues.
7. Determine a legitimate method to obtain the firmware or partition images.
8. Preserve original images and compute hashes.
9. Extract firmware filesystems and identify executables.
10. Analyze selected binaries in Cutter.
11. Map the boot chain, kernel, device tree, drivers, and userspace dependencies.
12. Evaluate Linux porting options and server feasibility.
13. Build and test an alternative image in an appropriate recovery/test environment before any device write.
14. Flash only with explicit user approval, a verified image, and a viable recovery plan.

## Current unknowns

- Exact commercial model number and board revision.
- Whether RDT2984D is the exact SoC designation or a platform/chassis identifier.
- CPU instruction set and endianness.
- RAM size and flash/eMMC/NAND capacity.
- Kernel version and configuration.
- Bootloader name, lock state, and recovery interface.
- Firmware image format and partition layout.
- Whether ADB is enabled and which transport/port it uses.
- (RESOLVED 2026-12-04) The current IP is 192.168.1.29 per agents.md; the earlier "blocked" symptom was an outdated address.
- Whether Ethernet, Wi-Fi, USB, and storage drivers are available in a replacement kernel.

## Definition of success

The project succeeds when the hardware and boot chain are documented, an evidence-based Linux compatibility assessment exists, and a safe, reproducible path to a server-capable system is demonstrated. Replacing the stock OS is a goal, not an assumption that it is technically possible.
