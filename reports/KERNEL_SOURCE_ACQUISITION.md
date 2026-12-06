# KERNEL_SOURCE_ACQUISITION — Fonte do kernel RTD2841 adquirida

| Campo | Valor |
|---|---|
| Data | 2026-12-04 |
| Fonte | github.com/TCLOpenSource/rtk2841 (organizacao TCL OpenSource — fonte oficial) |
| Artefato | rtk2841.tar.gz (198.767.436 bytes) |
| SHA-256 | ec4ac8a0c187d8e5a59ea077a88447922215e080fa33e951dc256e3d956d7202 |
| Copia preservada | sources/rtk2841/rtk2841.tar.gz + SHA256SUMS (verificado: SUCESSO) |
| Trabalho | /tmp/opencode/tcl_sources/rtk2841-master/ (extracao de trabalho, NAO evidencia) |

## 1. Verificacao de correspondencia com a TV

| Item | Fonte TCLOpenSource/rtk2841 | TV (evidencia) | Match |
|---|---|---|---|
| Versao do kernel | Makefile: 4.4.3 | uname: 4.4.3+ | sim (arvore Realtek/TCL 4.4.3) |
| Arquitetura | arch/arm, config Linux/arm | armv7l | sim |
| Modelo | CONFIG_REALTEK_2K_MODEL_ENABLED=y | 2K18FHDATV | sim |
| Android | pie (nome do prebuilt) | Android 9 / PPR2 (Pie) | sim |
| Optee | CONFIG_OPTEE=y + prebuilt ...optee... | particao optee_armtz p4 + tee-supplicant | sim |
| Console serial | CONFIG_CMDLINE console=ttyS0,115200 | ro.boot.console=ttyS0 | sim |
| Emmc/SMP/PREEMPT | prebuilt .emmc.; CONFIG_SMP=y, CONFIG_PREEMPT=y | SMP PREEMPT | sim |
| Toolchain | gcc 5.4.1 Realtek ASDK-5.4.1 Build 2485 | (não observado na TV) | referencia |
| Banner | vmlinux 2K-model: "4.4.3+ #7 SMP PREEMPT Tue Mar 26 2019" | TV: "4.4.3+ #18 SMP PREEMPT Wed Jan 27 2021" | mesma arvore; build da TV posterior (#18, 2021) |

## 2. Artefatos relevantes dentro da arvore

- .config (103.086 B): config real de build do modelo 2K.
- embedded_dtb (4.327 B): device tree blob valido (magic 0xd00dfeed).
- arch/arm/boot/dts/rtd284x.dts: fonte do device tree do SoC.
- vmlinux.bin (22.941.696 B) e vmlinux.develop.android.pie.rtd284x.tv030.emmc.andtv.optee.2K-model.bin (24.621.056 B): kernels pre-construidos da plataforma.
- arvore completa de drivers Realtek (drivers/rtk_kdrv etc.).

## 3. O que isto resolve

- [RESOLVIDO] Bloqueador principal do Linux porting: existe fonte de kernel publica e oficial para a plataforma RTD2841/rtd284x, modelo 2K.
- [RESOLVIDO] Base para compilar kernel/device tree customizados; config de build conhecida; caminho de recuperacao serial (ttyS0,115200) confirmado pela config.

## 4. O que permanece em aberto

- Toolchain: host sem compilador ARM cross (ASDK-5.4.1 ou equivalente arm-linux-gnueabihf).
- Bootloader: formato de boot image e estado real (fastboot nao acessado; ro.bootloader=unknown).
- Imagem de firmware completa (particoes de boot/dtb/recovery) ainda nao coletada — depende de root/recovery/fabrica.
- Build exato #18 de 2021 da TV: a arvore publica e de 2019/2021-base; diffs contra o build da TV desconhecidos.

## 5. Proximos passos

1. Instalar toolchain ARM (requer aprovacao para instalacao de pacotes).
2. Quando a TV voltar a ficar alcancavel: coletar /proc/config.gz (se exposto), cmdline, dtb em uso, e binarios legiveis.
3. Cross-referenciar drivers da arvore com os HALs observados na TV.

---
Investigation Coordinator, 2026-12-04.
