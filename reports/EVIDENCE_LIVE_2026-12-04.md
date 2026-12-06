# EVIDENCE_LIVE_2026-12-04 — Coleta ao vivo em 192.168.1.29

| Campo | Valor |
|---|---|
| Data | 2026-12-04 |
| Endereco | 192.168.1.29 (UNICO operante, per agents.md; .17 desatualizado por diretiva do pesquisador) |
| Identidade | UnionTV, wlan0 MAC f0:a3:b2:63:3c:7f — mesmo aparelho das coletas anteriores |
| Acesso | ADB TCP 5555, device (autorizado); uid=2000(shell); SELinux Enforcing; sem su |
| Modo | SOMENTE LEITURA — nenhuma escrita no aparelho |
| Integridade | evidence_live_2026-12-04/SHA256SUMS.txt — 17 arquivos, sha256sum -c: todos SUCESSO |

## 1. Diretiva de IP aplicada

- IP operante: 192.168.1.29 (agents.md). Desatualizados: 192.168.1.17 (2026-11-19) e 197.168.1.17 (original).
- Confirmado ao vivo: ip addr da TV mostra 192.168.1.29/24 em wlan0; ADB conectado e autorizado.
- O sintoma historico de IP bloqueado era endereco desatualizado — resolvido.

## 2. Coleta (17 arquivos)

| Grupo | Arquivos | Conteudo |
|---|---|---|
| system | getprop, ps_A, by-name, proc_version, default.prop, cmdline(vazio=Permission denied) | identidade, processos, particoes, versao do kernel |
| network | ip_addr, ip_route, proc_net_tcp, proc_net_tcp6 | enderecos, rotas, sockets crus |
| adb | system_bin, system_lib, vendor_lib, vendor_bin_hw (catalogos) | inventario de binarios |
| binaries | InitSetup.apk, TvProvider.apk, GoogleTVCustomer.apk | APKs world-readable (alvos de analise) |

## 3. Achados novos

1. **Linha de netstat truncada RESOLVIDA**: /proc/net/tcp6 linha 11 = ::ffff:192.168.1.29:5555 <-> ::ffff:192.168.1.14:45536 ESTABLISHED uid=2000. O local 5555 e a TV; o remoto e este host. (O 192.168.1.1 do relatorio de 2026-11-19 era truncamento de exibicao.)
2. **Portas LISTEN decodificadas**: 5555 (adbd, uid shell), 6466/6467 (uid 10015), 8008/8009/8443/9000/34570/36330 (uid 10019), 9080 (uid 10061), 45581 (uid 10071), 127.0.0.1:10042 (uid 10019).
3. **HALs/daemons nativos identificados** (ps -A): rtkd, watchdogd, vendor.realtek.{ginga,input,media,system,tv}@1.0-service, vendor.tcl.input@1.0-service, threads do kernel [rtice], [cfg80211], [rtk_teeproxy_re].
4. **Particoes de boot ocultas existem**: threads mmcqd/0boot0, mmcqd/0boot1, mmcqd/0rpmb (eMMC boot0/boot1/rpmb) — nao expostas em by-name.
5. **Binarios de /vendor e /system inacessiveis ao shell** (pull: Permission denied) — catalogos de nomes coletados (374 libs vendor, 429 libs system, 254 bins system).
6. **APKs coletados**: InitSetup.apk com data 2021-01-27 (mesma data do build do kernel). GoogleTVCustomer.apk contem 3 libs armeabi.

## 4. Analise estatica inicial (extracao de trabalho em /tmp)

- libnMg.so, libsqlite_encrypt.so, libvdog.so: ELF32 LSB ARM EABI5, stripped, interpreter /system/bin/linker.
- libvdog.so: telemetria JSON com campos uuid/data/token; simbolos JNI (GetClassNameList etc.).
- libsqlite_encrypt.so: wrapper de SQLite com criptografia (depende apenas de libc/libm/libdl/liblog).
- Hashes das extracoes registrados no MASTER_REPORT.yaml.

## 5. Pendencias

- /proc/cmdline e /proc/partitions: Permission denied (root).
 Servicos por tras das portas 8008/8009/8443/9080/9000: uids conhecidos, nomes de servico/pacote ainda nao correlacionados.
- Sem toolchain ARM no host; build do kernel adquirido depende de instalacao.

---
Investigation Coordinator, 2026-12-04. Nenhuma escrita executada no aparelho.

## 6. Adendo: atribuicao das portas LISTEN (2026-12-04)

| Porta(s) | uid | Processo (evidencia) | Natureza |
|---|---|---|---|
| 5555 | 2000 | adbd | ADB TCP |
| 6466, 6467 | 10015 | com.google.android.tv.remote.service (threads TcpPairingServe/Binder:1092_1) | pareamento remoto |
| 8008, 8009, 8443, 9000, 34570, 36330, 127.0.0.1:10042 | 10019 | com.google.android.apps.mediashell (u0_a19) | Google TV/Cast; 8443 TLS |
| 9080 | 10061 | com.netflix.ninja (Binder:2820_1) | app Netflix |
| 45581 | 10071 | com.spotify.tv.android | app Spotify |

Confianca: 10015/10061/10071 direto em /proc/PID/status; 10019 por u0_a19 do ps_A (pid 3149 reiniciado).

## 7. Adendo 2: identificacao direta das interfaces web (curl autorizado ao proprio aparelho)

- 8008: Google Cast/DIAL — /ssdp/device-desc.xml (200): manufacturer TCL, modelName UnionTV, friendlyName TV do quarto, URLBase http://192.168.1.29:8008; /setup/eureka_info (200): cast_build_revision 3.72.446070, ip_address 192.168.1.29; /apps/ (204 = DIAL). Evidencia: network/cast_device_desc.xml, network/cast_eureka_info.json.
- 9080: Netflix local (HTTP 200, corpo status=ok).
- 8443: TLS com certificado Widevine/DRM (network/tls_cert_8443.txt): issuer CN=TCL TV UnionTV Realtek RDT2984D Cast ICA (OU=Widevine, O=Google Inc), subject CN=5221089477354023138, validade 2023-11-27 a 2043-11-27. Cert autoassinado (verificacao falha — esperado para Widevine).
- 8009/9000/6466/6467/34570/36330/41818: sem resposta HTTP/TLS nas rotas testadas (provavelmente protocolos proprietarios ou caminhos especificos).
- RDT2984D RESOLVIDO: e a identidade Widevine/DRM Cast ICA do aparelho (nao o SoC; o SoC/kernel reporta RTD2841/rtd284x). Reconciliado com context.md/memory.md.
