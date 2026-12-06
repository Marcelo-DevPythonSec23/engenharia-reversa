# PLATFORM_HARDWARE_ANALYSIS — Device tree e config de drivers (fonte oficial TCLOpenSource/rtk2841)

| Campo | Valor |
|---|---|
| Data | 2026-12-04 |
| Fonte | sources/rtk2841 (SHA-256 ec4ac8a0...d7202) — arvore oficial TCL |
| Metodo | dtc compilado dos scripts da propria arvore; DTB decompiado; .config e dts analisados |

## 1. Hardware (embedded_dtb -> embedded_dtb.dts, 240 linhas)

- 4x CPU cortex-a53 (armv8 em modo AArch32 — compativel com o armv7l observado na TV).
- optee: no linaro,optee-tz (compativeel com a particao optee_armtz p4 e o servico tee-supplicant).
- Serial: realtek,rtd29xx-uart @ 0x18062300 — interface de depuracao/recuperacao; compativel com ro.boot.console=ttyS0.
- GPU: arm,malit6xx (Mali T6xx) + arm,rtk-clks, arm,rtk-cpufreq, rtk_rtk299s-tmu (thermal), rtk_monitor.
- Armazenamento: realtek,rtk-emmc + realtek,rtk-sdio @ 0x18010c00 (barramento do Wi-Fi).
- No android,firmware: hardware = "rtd284x" (bate com getprop ro.boot.hardware=rtd284x).
- fstab no DT: system e vendor em /dev/block/platform/18010800.emmc/by-name, ext4, ro — caminho identico ao observado na TV (by-name.txt 2026-11-19).
- Raiz do DT: rtk,rtd299s (familia 2K; build comum rtd299s usado em placas rtd284x — divergencia de nomenclatura a conciliar com o build exato da TV).

## 2. Matriz de drivers (.config oficial do modelo 2K)

| Subsistema | Evidencia na config | Situacao |
|---|---|---|
| USB host | CONFIG_USB=y, EHCI_HCD, OHCI_HCD, USB_SUPPORT | SIM, documentado na arvore |
| USB storage | CONFIG_USB_STORAGE=y; drivers/rtk_kdriver/usb | SIM — storage externo via USB viavel |
| Modulos carregaveis | CONFIG_MODULES=y | SIM — permite drivers vendor como .ko |
| Wi-Fi | CFG80211=y, MAC80211=y (stack in-tree); driver do chip nao publicado | stack sim; driver vendor fora da arvore |
| Ethernet | CONFIG_ETHERNET=y, mas CONFIG_NET_VENDOR_REALTEK nao ativo | MAC Realtek exige driver vendor (eth0 existe na TV via modulo vendor) |
| GPU/AV | drivers/rtk_kdriver com 86 diretorios (gal, crt, cec, ir, audio, demux...) | vendor disponivel no codigo |
| Serial debug | realtek,rtd29xx-uart no DT | SIM — recuperacao via UART documentada |

## 3. Toolchain exigido

- Makefile da arvore aponta para: asdk-5.4.1-a53-EL-4.4-g2.23-a32nt-161027 (Realtek ASDK-5.4.1, gcc 5.4.1).
- Host atual: gcc 13.3 x86_64, sem cross ARM — build exige instalar o toolchain (bloqueado por permissao).
- dtc desta arvore foi compilado localmente (host gcc) para as analises acima.

## 4. Impacto

- Linux porting: fonte de kernel + DT base + config existem e sao oficiais; USB host e storage suportados in-tree (bom para servidor com disco externo).
- Servidor: caminho viavel com Wi-Fi vendor (modulo) ou Ethernet vendor; serial UART como recuperacao.
- Pendencias: driver Wi-Fi/Ethernet fora da arvore publica; build exato #18/2021 da TV ainda nao comparado (precisa dtb/config do aparelho).

## 3b. Adendo 2026-12-04: toolchain local sem root

- Obtidos via apt-get download + dpkg -x (sem sudo): gcc-12/cpp-12/binutils/libc armhf em /tmp/opencode/tcl_out/armtc/sysroot.
- Teste: compilacao cruzada OK — hello_arm = ELF 32-bit LSB pie executable, ARM, EABI5.
- O kernel 4.4.3 da arvore TCL continua exigindo o ASDK-5.4.1 exato (gcc 5.4.1); o toolchain local serve para validar/build de usuariospace e experimentos, nao para o build oficial.
