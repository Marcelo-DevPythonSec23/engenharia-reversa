# INITIAL_EVIDENCE_AUDIT — Auditoria das Evidencias Existentes

| Campo | Valor |
|---|---|
| Data | 2026-12-04 |
| Escopo | Auditoria forense somente leitura |
| Base | /home/marcelo/tcl-investigation |
| Escritas no dispositivo | Nenhuma. Nenhum arquivo original alterado. |

[CONFIRMADO] = saida direta em arquivo; [INFERIDO] = deducao; [NAO VERIFICADO] = em aberto.

## 1. Inventario e integridade

39 arquivos + 1 zip auditados. Hashes SHA-256 conferem integralmente com os do out/recon_network_report.md — evidencias integras. Vazios (0 bytes): evidence/adb/factory_service_dump.txt, evidence/adb/tcl_tv_dump.txt, evidence/system/partitions.txt (restricao de permissao, nao falha — secao 5).

[CONFIRMADO] O zip (3d1e3c7c...a9ae5fcc) contem apenas 3 .md — zero firmware. Nenhum firmware/ELF/.img/particao em toda a arvore.

## 2. DIVERGENCIA CRITICA — IP do alvo

| Fonte | IP | Nota |
|---|---|---|
| agents.md em disco | 192.168.1.29 | Arquivo em disco foi substituido por nota de auditoria; IP sem lastro em nenhuma evidencia |
| agents.md no zip (original) | 197.168.1.17 | Nao verificado, possivel typo |
| context.md / memory.md | 197.168.1.17 | Idem |
| Evidencia ao vivo (ip_addr) | 192.168.1.17/24 | wlan0, 2026-11-19 |
| Evidencia antiga (ip_addr) | 192.168.1.16/24 | 2026-10-28 |

[CONFIRMADO] Mesmo MAC (f0:a3:b2:63:3c:7f) nas duas coletas — mesmo aparelho; endereco atual: 192.168.1.17/24. O 197.168.1.17 do pesquisador era typo (197 para 192). 192.168.1.29 nao corresponde a nada observado.

## 3. Cronologia

| Quando | Evento | Fonte |
|---|---|---|
| 2017-12-31 (fw) | timestamps do firmware em /dev/block/platform/18010800.emmc/by-name | by-name.txt |
| 2020-12-03 | build Android PPR2.180905.006.A1 | getprop.txt |
| 2021-01-27 | build do kernel 4.4.3+ #18 | uname.txt |
| 2026-10-28 | 1a coleta (evidence/) — TV em .16 | arquivos |
| 2026-11-19 02:16 | coleta ao vivo — TV em .17 | timestamps |
| 2026-11-19 | out/recon_network_report.md | hash 8bc4d3ca |
| 2026-12-04 | esta auditoria | este arquivo |

## 4. SO, acesso e permissoes [CONFIRMADO]

- Android 9 (SDK 28), ro.build.type=user, release-keys, PPR2.180905.006.A1.
- Kernel 4.4.3+ armv7l (2021-01-27); 4x Cortex-A53 (0xd03); Hardware: rtd284x; ro.product.board=RTD2841.
- UnionTV / 2K18FHDATV / V8-R41KT01-LF1V343; serial 1D153A42543733555481.
- Acesso: uid=2000(shell), SELinux Enforcing, sem su, ro.secure=1, ro.debuggable=0.
- ADB: adbd=running, service.adb.tcp.port=5555; USB periferico (sys.usb.config=adb, usbd=stopped); "nao host" e [INFERIDO].
- RAM: MemTotal 1437396 kB (~1,37 GiB), MemAvailable 559660 kB.
- 134 servicos binder + pacotes TCL/Realtek catalogados. HALs/daemons (rtkd, vendor.realtek.*) so no relatorio anterior — [NAO VERIFICADO] nos dumps (service list captura binder; ps tem nomes truncados).


## 5. Bootloader, particoes, firmware [CONFIRMADO]
- trava do bootloader: ro.boot.flash.locked=1, verifiedbootstate=green, ro.bootloader=unknown, ro.boot.console=ttyS0.
- politica OEM: ro.oem_unlock_supported=1, sys.oem_unlock_allowed=1 (nao executado).
- eMMC mmcblk0: 13 particoes nomeadas (p1-p13).
- /system 1,1G 98%; /vendor 1,2G 76%; /data 4,2G tamanho / 1,5G livre (~62% usado).
- /proc/partitions: Permission denied. frp/misc/res/optee_armtz nao montadas.
- Nenhum firmware coletado hoje.

## 6. Rede [CONFIRMADO]

- Coleta antiga = netstat "only servers" (LISTEN: 5555, 8008, 8009, 8443, 9000, 6466, 6467, 9080, 44643, 41818, 38243, 10042); coleta ao vivo = "w/o servers" (conexoes). Complementares, sem contradicao.
- Ao vivo: wlan0 192.168.1.17/24; eth0 NO-CARRIER; p2p0 DOWN; rota via 192.168.1.1.
- Trafego normal de smart TV (Netflix/Google/DoT) nas conexoes ao vivo.

## 7. Veredito do Evidence Reviewer (revisao independente)

| Afirmacao | Veredito |
|---|---|
| IP ao vivo 192.168.1.17; 197.168.1.17 typo | confirmed |
| agents.md disco vs zip divergentes | confirmed |
| netstat antigo (LISTEN) vs ao vivo (conexoes) | confirmed |
| Linha truncada ::ffff:192.168.1.1:5555 <-> ...:41036 "resolvida" pelo relatorio anterior | needs_more_evidence |
| Board RTD2841/rtd284x | confirmed |
| "RDT2984D Cast ICA" | needs_more_evidence |
| Acesso shell/SELinux/sem su | confirmed |
| Bootloader travado/verified boot | confirmed |
| Hardware/kernel/modelo | confirmed |
| 13 particoes; boot/dtb/recovery ausentes | confirmed |
| Nenhum firmware/ELF na arvore | confirmed |
| USB periferico | confirmed ("nao host" e inferencia) |
| Relatorio majoritariamente consistente | confirmed (exagero pontual so na linha de netstat) |

Contradicoes entre documentos: IP (disco .29 vs zip/context 197.168.1.17); RDT2984D vs RTD2841/rtd284x. Sem contradicao real em .16 -> .17.

## 8. Sintese

Confirmados (24): IP atual .17 com MAC ancora; typo 197->192; .29 sem lastro; Android 9 user; kernel 4.4.3 armv7l; 4x A53; RTD2841; UnionTV/2K18FHDATV; shell sem root; SELinux Enforcing; flash locked + VB green; politica OEM permitida mas nao executada; ttyS0; 13 particoes; boot/dtb/recovery invisiveis; /proc/partitions negado; /system 98%; /data 4,2G; nenhum firmware; zip so docs; USB periferico; RAM 1,37 GiB; evidencias integras (hashes).

Incognitas (13): modelo comercial e revisao de placa; capacidade total do eMMC; layout boot/dtb/recovery; versao real do bootloader; conteudo de frp/misc/res/optee; imagem de firmware legitima; RDT2984D (SoC vs chassi); acesso fastboot; linha netstat truncada; interfaces web/TLS; drivers Linux (Ethernet/Wi-Fi/USB-host); HALs/daemons nativos; estabilidade do IP (DHCP).

Firmware Triage: nenhum firmware na arvore; layout de 13 particoes reconstruido; bootloader travado; aquisicao legitima exigiria imagem oficial TCL + acesso privilegiado + aprovacao.

Linux Porting: viavel apenas condicionalmente — ARMv7l roda Linux e ha Ethernet/Wi-Fi/eMMC, mas nenhum driver, fonte de kernel, device tree ou bootloader foi evidenciado; bloqueador = ausencia de fonte do kernel RTD2841 e de recuperacao confirmada. Nao recomendado unlock/gravacao agora.

## 9. Conclusao e proxima fase

Investigacao anterior solida; evidencia integra; dispositivo identificado o suficiente para prosseguir com seguranca, mas sem firmware, sem root, bootloader travado. Nenhuma escrita executada.

Pendentes, todos dependentes de aprovacao:
1. Aquisicao de firmware oficial TCL (2K18FHDATV/RTD2841) por canal legitimo.
2. Avaliar OEM unlock/fastboot — apaga /data.
3. Backup com hash antes de modificar; testar recuperacao via ttyS0.
4. Coleta de binarios legiveis (adb pull de /vendor/lib, /system/lib) para Cutter/Rizin.

---
Investigation Coordinator, 2026-12-04. Revisao independente: Evidence Reviewer (12 afirmacoes, 10 confirmed / 2 needs_more_evidence — incorporada).

---

## ADENDO 2026-12-04 (coleta ao vivo em 192.168.1.29)

- Item "linha de netstat truncada" (sec. 6/7): RESOLVIDO — /proc/net/tcp6 ao vivo mostra ::ffff:192.168.1.29:5555 <-> ::ffff:192.168.1.14:45536 ESTABLISHED uid=2000; o endpoint local 5555 e a TV (o 192.168.1.1 de 2026-11-19 era truncamento de exibicao).
- Item "HALs/daemons nao verificados" (sec. 4.1): RESOLVIDO — ps -A ao vivo lista rtkd, watchdogd, sserver, sitatvservice, tmmgr, vendor.realtek.*@1.0-service, threads [rtice]/[cfg80211]/[RTW_CMD_THREAD].
- Portas LISTEN atribuidas a apps (Netflix 9080, mediashell/Cast 8008/8009/8443/9000, TV remote 6466/6467, Spotify 45581) — ver reports/EVIDENCE_LIVE_2026-12-04.md sec. 6.
- IP: diretiva do pesquisador — unico endereco operante 192.168.1.29 (agents.md); .17 desatualizado.
