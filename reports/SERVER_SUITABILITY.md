# SERVER_SUITABILITY — adequacao da TV TCL como servidor (funcao 7 do agents.md)

| Campo | Valor |
|---|---|
| Data | 2026-12-04 |
| Base | evidencias verificadas — nenhuma suposicao sem lastro |

## 1. Hardware (evidencia)

| Item | Valor | Fonte |
|---|---|---|
| CPU | 4x ARMv7 Cortex-A53 (0xd03), 32 bits (armv7l); clock NAO exposto (sem MHz em /proc/cpuinfo; BogoMIPS 54) | evidence_live_2026-12-04/system/cpuinfo.txt |
| RAM | MemTotal 1.437.396 kB (~1,37 GiB); MemAvailable 635.944 kB (~621 MiB); CMA 475 MiB | system/meminfo.txt |
| Swap | 1 GiB total, 689 MB livres (swap em eMMC) | system/meminfo.txt |
| Armazenamento | /data 4,2G (1,5G livres); /system 1,1G 98% cheio; /vendor 1,2G 76%; eMMC mmcblk0 | system/df.txt |
| Rede | wlan0 Wi-Fi ativo (driver Realtek carregado — thread [RTW_CMD_THREAD]); eth0 sem cabo (MAC presente); USB host + USB_STORAGE no kernel oficial | system/ps_A.txt; .config TCLOpenSource/rtk2841 |
| Recuperacao | console serial ttyS0 (DT/config oficiais) | reports/PLATFORM_HARDWARE_ANALYSIS.md |
| SO atual | Android 9 user build, sem acesso privilegiado, SELinux Enforcing | system/getprop.txt, id.txt |

## 2. Classificacao por servico candidato

| Servico | Veredito | Justificativa (evidencia) |
|---|---|---|
| SSH admin | VIAVEL apos OS alternativo | 621 MiB disponiveis sustentam sshd leve; hoje bloqueado (sem acesso privilegiado no Android) |
| HTTP leve | VIAVEL apos OS alternativo | RAM e disco (/data 1,5G) suficientes; hoje bloqueado |
| DNS local | VIAVEL apos OS alternativo | carga leve; cuidado: portas 9080/8008 ocupadas por apps hoje |
| Arquivo/NAS (USB) | VIAVEL COM RESSALVAS | USB host + USB_STORAGE confirmados no kernel oficial; dados em USB por desgaste do eMMC |
| IoT/telemetria | VIAVEL apos OS alternativo | RAM suficiente para MQTT leve; hoje portas 6466/8008 ocupadas por apps Google |
| Banco leve (SQLite) | VIAVEL | a propria TV ja usa SQLite cifrado; 1,5G livres em /data |
| Automacao | VIAVEL apos OS alternativo | servico leve; sem evidencia de consumo energetico |

## 3. Riscos e ressalvas

- Consumo energetico e refrigeracao: NAO MEDIDOS (TV como chassi; sem dados) — incognita.
- Estabilidade do Wi-Fi como unica rede hoje: desconhecida; eth0 sem cabo no momento, mas driver/MAC existem.
- eMMC: escrita continua (logs, DB) tem desgaste tipico de NAND — dados devem preferir USB.
- Clock da CPU nao exposto: dimensionamento de carga e inferencia, nao medicao.
- 32 bits apenas (armeabi-v7a): distribucoes modernas reduzem suporte armhf; kernel 4.4.3 (2021) exigiria correcoes de seguranca.
- Android 9 user build sem acesso privilegiado: hoje o aparelho NAO pode hospedar servicos arbitrarios.

## 4. Veredito preliminar

VIAVEL apenas condicionalmente: o hardware (4x A53, 1,37 GiB, USB host/storage, Wi-Fi/Ethernet, serial ttyS0) suporta servicos leves apos substituicao do SO por Linux com drivers vendor; hoje, no Android sem acesso privilegiado, esta BLOQUEADO. Pre-requisitos: porting do kernel (fonte oficial adquirida), toolchain, drivers Wi-Fi/Ethernet vendor, decisao sobre desbloqueio OEM e copia de seguranca.

---
Fontes: evidence_live_2026-12-04/system/{cpuinfo,meminfo,df,ps_A,getprop}.txt; reports/{PLATFORM_HARDWARE_ANALYSIS,KERNEL_SOURCE_ACQUISITION}.md; out/MASTER_REPORT.yaml.
