# TCL TV Reverse Engineering: Project Memory

This file contains durable project facts and decisions. Keep verified facts separate from assumptions.

## Project identity

- **Project:** TCL TV Reverse Engineering
- **Purpose:** Investigate the television's hardware, firmware, operating system, and boot process; assess whether the stock system can be replaced with a compatible Linux system; repurpose the hardware as a server if feasible.
- **Primary tools:** ADB and Cutter/Rizin.
- **Supporting tools under consideration:** Binwalk, Ghidra, `file`, `readelf`, `objdump`, `strings`, TShark.
- **Scope:** This is a dedicated TV investigation, not the broader Cybersecurity Autonomous Lab project.

## Known information from prior discussion

- The device is a TCL Smart TV described as approximately a 2018 model.
- It was previously described as Android TV.
- The platform was described as Realtek RDT2984D Cast ICA. This identifier still needs verification against the actual board, SoC, system properties, or firmware.
- A prior display issue was described as pink/green.
- Earlier investigation reportedly had limited or non-root access.
- The user wants to replace the current operating system with Linux and repurpose the TV as a server.
- ADB is intended for device access and reconnaissance.
- Cutter is intended for static reverse engineering of collected native binaries.

## Network address: unverified

The user supplied the current IP as:

```text
197.168.1.17
```

Important:
- Preserve this exact user-provided value in project notes until verified.
- It may be a typo for `192.168.1.17`, which is a common private IPv4 LAN address, but do not silently substitute it.
- Confirm the address in the TV's network settings or router DHCP/client list.
- The user described the IP as “blocked”; the exact meaning is unknown.
- Determine whether the issue is address typo, network reachability, router/client isolation, host firewall, ADB disabled, ADB authorization, or TCP ADB not enabled.
- Do not assume ADB uses TCP port 5555 unless network ADB has been explicitly enabled and confirmed.

## Unverified technical details

- Exact TCL model and board revision.
- Exact SoC and CPU architecture (ARM, MIPS, or other).
- Whether “RDT2984D” identifies the SoC itself or a broader platform/chassis.
- RAM and flash/eMMC/NAND capacity.
- Kernel version and configuration.
- Bootloader name, lock state, and recovery options.
- Firmware format and partition layout.
- ADB state, transport, authorization, and privilege level.
- Ethernet, Wi-Fi, USB, and storage driver support.
- Feasibility of running a replacement Linux distribution.

## Current strategy

1. Verify exact TV model and board revision.
2. Verify the actual IP address and diagnose what “blocked” means.
3. Check ADB discovery and authorization.
4. Collect read-only system information.
5. Determine CPU architecture, kernel, RAM, storage, and mounts.
6. Identify a legitimate firmware acquisition method.
7. Preserve original firmware/partitions and calculate hashes.
8. Extract and inspect firmware filesystems.
9. Analyze selected ELF binaries in Cutter.
10. Map bootloader, kernel, device tree, drivers, and userspace dependencies.
11. Evaluate Linux porting feasibility.
12. Evaluate server use cases based on verified hardware constraints.
13. Only consider flashing after a compatible image, backup, and recovery procedure exist.

## Useful initial commands

On the host:
```bash
adb version
adb devices -l
```

If the TV is listed as authorized:
```bash
adb shell
```

Inside the TV shell, where supported:
```bash
uname -a
cat /proc/cpuinfo
cat /proc/meminfo
getprop
mount
df -h
cat /proc/partitions
id
```

For host-side network checks, only after confirming the TV's address:
```bash
ip addr
ip route
ping -c 3 <CONFIRMED_TV_IP>
```

If TCP ADB has explicitly been enabled:
```bash
nc -vz <CONFIRMED_TV_IP> 5555
```

## Safety and recovery rules

- Keep initial work read-only.
- Do not attempt to bypass ADB authorization or device access controls.
- Do not run root, remount, unlock, erase, or flash commands during reconnaissance.
- Never write firmware without a verified exact-model image, original backup, and recovery plan.
- Preserve original files and hashes.
- Analyze firmware and binaries in a controlled environment.
- Do not store Wi-Fi passwords, ADB keys, tokens, or other secrets in this file.

## Next session checklist

- [ ] Confirm exact model number from the TV label/settings.
- [ ] Confirm board revision and readable board markings, if safely accessible.
- [ ] Confirm actual IP address from router or TV settings.
- [ ] Clarify what “IP blocked” means and where the block occurs.
- [ ] Run `adb devices -l` and record the exact state.
- [ ] If authorized ADB works, collect read-only system facts.
- [ ] Record host specifications before deciding whether to use Ghidra locally.

## Atualizacao 2026-12-04 (Investigation Coordinator)

- Auditoria completa das evidencias concluida: reports/INITIAL_EVIDENCE_AUDIT.md + out/MASTER_REPORT.yaml.
- IP confirmado ao vivo em 2026-11-19: 192.168.1.17/24 (MAC f0:a3:b2:63:3c:7f); 197.168.1.17 era typo; agents.md em disco citava 192.168.1.29 sem lastro.
- Plataforma confirmada: RTD2841/rtd284x (nao RDT2984D — nao encontrado no aparelho); kernel 4.4.3+ armv7l, 4x Cortex-A53, Android 9 user build.
- FONTE DE KERNEL adquirida: github.com/TCLOpenSource/rtk2841 (oficial TCL), SHA-256 ec4ac8a0...d7202, copia em sources/rtk2841/; .config 2K-model, optee, ttyS0; build da TV #18/2021 posterior ao publico.
- TV inalcancavel em 2026-12-04 (ARP FAILED) — necessario ligar/confirmar IP antes de nova coleta ao vivo.
- Host sem toolchain ARM cross — build de kernel depende de instalacao (aprovacao).
- Nenhuma escrita executada no aparelho; bootloader travado; politica OEM permite desbloqueio mas NAO executado.
- Analise de plataforma (fontes oficiais): DTB decompiado confirma 4x A53 AArch32, optee-tz, UART ttyS0 @0x18062300, eMMC+SDIO, fstab 18010800.emmc (identico ao by-name.txt da TV); config 2K-model tem USB host + USB_STORAGE + MODULES; drivers Wi-Fi/Ethernet Realtek fora da arvore publica.
- dtc 1.4.1 foi compilado localmente dos scripts da arvore (host gcc) para as analises de device tree.

## Diretiva de IP (2026-12-04, pesquisador)

- UNICO endereco a usar: 192.168.1.29 (agents.md). TERMINADOS EM 17 ESTAO DESATUALIZADOS: 192.168.1.17 (visto em 2026-11-19) e 197.168.1.17 (valor original do pesquisador, typo). Nao trabalhar com eles.
- confirmado ao vivo em 2026-12-04: TV em 192.168.1.29/24 (wlan0, MAC f0:a3:b2:63:3c:7f), ADB TCP 5555 autorizado (device). Symptoma "IP bloqueado" = endereco desatualizado.
- RDT2984D RESOLVIDO (2026-12-04): e a identidade Widevine/DRM Cast ICA do aparelho (certificado TLS 8443, issuer CN=TCL TV UnionTV Realtek RDT2984D Cast ICA, OU Widevine/Google). O SoC/kernel reportam RTD2841/rtd284x. Reconciliacao completa com context.md.
- Interfaces web confirmadas: 8008 Google Cast/DIAL 3.72.446070 (friendlyName TV do quarto, TCL/UnionTV); 9080 Netflix local; 8443 TLS Widevine. Evidencia em evidence_live_2026-12-04/network/.
- SERVIDOR (2026-12-04): veredito VIAVEL apenas condicionalmente (hardware suporta servicos leves apos OS alternativo; hoje bloqueado no Android sem root). Relatorio: reports/SERVER_SUITABILITY.md.
- DEX (2026-12-04): JADX 1.5.1 + JRE obtidos sem root; 974 classes descompiladas; GoogleTVCustomer tem carregador vdog de payload cifrado (main.data/enc.mf/cert0 + libs crazy) via DexClassLoader; relatorio reports/DEX_ANALYSIS.md.
- FABRICA (2026-12-04): passo 1 executado — menu de fabrica aberto na TV (com.tcl.factory.intent.action.FACTORYMENU); API FactoryManager mapeada (leitores e escritores de atributos); relatorio reports/FACTORY_PATH.md. Bloqueio fisico: navegacao via controle remoto + pinagem serial ttyS0 a inspecionar.
- SENHA DE FABRICA (2026-12-04): dialogo "Enter Password" (input_initPsd) identificado via uiautomator; modal; sem derivacao possivel ao shell (SELinity/particoes uid1000). Proximo passo fisico: 1950 = Design Main Menu (manual RT2841 documenta UartEnable + ADB OFF/ON la).
