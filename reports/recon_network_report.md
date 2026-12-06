# Relatório — Recon ADB + Investigação de Rede

| Campo | Valor |
|---|---|
| Data do relatório | 2026-11-19 |
| Escopo executado | Função 2 (ADB Reconnaissance Operator) + Função 3 (Network Connectivity Investigator) |
| Fonte | Evidência de 2026-10-28 (`evidence/`) **+ coleta ao vivo em 2026-11-19** (`evidence_live_2026-11-19/`) |
| Execução | **Somente leitura.** Nenhum `root`, `remount`, `unlock`, `erase` ou `flash` foi executado. |
| Ações de escrita | **Planejadas, NÃO executadas** (ver §7) |
| Correção importante | A conclusão anterior ("TV em 192.168.1.16") estava **desatualizada**. A TV está hoje em **`192.168.1.17`**. |

> Convenção: **[CONFIRMADO]** = saída direta preservada em arquivo; **[INFERIDO]** = dedução; **[NÃO VERIFICADO]** = em aberto.

---

## 1. Resumo executivo — CORRIGIDO

1. **[CONFIRMADO] O IP informado `197.168.1.17` tinha apenas um dígito errado.** O endereço correto é **`192.168.1.17/24`** — confirmado ao vivo por `ip addr` dentro da TV, por ARP e pela conexão ADB bem-sucedida.
2. **[CONFIRMADO] A TV mudou de IP entre as duas coletas.** Em 2026-10-28 estava em `192.168.1.16`; em 2026-11-19 está em `192.168.1.17`. O MAC do `wlan0` é o mesmo (`f0:a3:b2:63:3c:7f`), o que prova que é o mesmo aparelho — portanto o valor `197.168.1.17` do usuário apontava, na prática, para o endereço certo exceto pelo typo `197`→`192`.
3. **[CONFIRMADO] O ADB por TCP está funcionando agora.** `adb connect 192.168.1.17:5555` retornou `connected`; `adb devices -l` mostra o dispositivo como **`device`** (autorizado), e a porta 5555 respondeu ao teste `nc`.
4. **[CONFIRMADO] A TV responde ao ADB, mas não ao ICMP.** `ping 192.168.1.17` falhou (0/3), porém o vizinho ARP está `REACHABLE` com o MAC da TV e a porta 5555 está aberta. Ou seja: **o "IP bloqueado" era o IP errado, não um bloqueio de rede**.
5. **[CONFIRMADO] Acesso não-root.** `uid=2000(shell)`, SELinux `Enforcing`, `which su` sem resultado (exit 1).
6. **[CONFIRMADO] Bootloader bloqueado:** `ro.boot.flash.locked=1`, `verifiedbootstate=green`, com `oem_unlock_allowed=1` (política permite, mas não foi feito).
7. **[CONFIRMADO] `197.168.1.17` não é RFC1918** (é IP público); `192.168.1.17` é o endereço privado real.

---

## 2. Verificações ao vivo executadas (host)

Ambiente: host Linux x86_64, `enp2s0` em `192.168.1.14/24`, gateway `192.168.1.1`, ADB `1.0.41` / `34.0.4-debian`.

| Comando | Resultado |
|---|---|
| `adb version` | `Android Debug Bridge version 1.0.41`, `Version 34.0.4-debian` |
| `adb devices -l` (antes) | `* daemon not running; starting now at tcp:5037` → lista vazia |
| `ip addr` | host `192.168.1.14/24` em `enp2s0`, mesmo `192.168.1.0/24` da TV |
| `ip route` | `default via 192.168.1.1 dev enp2s0`, `192.168.1.0/24 dev enp2s0 src 192.168.1.14` |
| `ping -c 3 192.168.1.16` | 3/3 recebidos — **é outro dispositivo** (MAC `ba:4a:f0:aa:60:7d`), não a TV |
| `ping -c 3 192.168.1.17` | 0/3 recebidos (TV não responde ICMP) |
| `nc -vz -w 3 192.168.1.16 5555` | `Connection refused` |
| `nc -vz -w 3 192.168.1.17 5555` | **`succeeded`** |
| `ip neigh show` | `192.168.1.17 ... lladdr f0:a3:b2:63:3c:7f REACHABLE` (MAC do `wlan0` da TV) |
| `adb connect 192.168.1.17:5555` | **`connected to 192.168.1.17:5555`** |
| `adb devices -l` (depois) | `192.168.1.17:5555  device product:UnionTV model:UnionTV device:UnionTV transport_id:1` |

**Interpretação do ping:** `192.168.1.16` hoje pertence a outro equipamento; a TV migrou para `.17`. O teste de ICMP negativo em `.17` é comportamento de firewall/localização do Android TV, não indicador de desligamento — a prova de alcance é o ARP + porta 5555 + sessão ADB.

---

## 3. Função 2 — ADB Reconnaissance (ao vivo)

### 3.1 Estado e identidade

| Item | Valor | Evidência |
|---|---|---|
| Dispositivo ADB | `192.168.1.17:5555`, estado `device` | saída de `adb devices -l` |
| Serviço `adbd` | `running` | `evidence_live_.../system/getprop.txt` |
| Porta TCP | `service.adb.tcp.port=5555` | ídem |
| Usuário | `uid=2000(shell)`, `context=u:r:shell:s0` | `system/id.txt` |
| SELinux | `Enforcing` | `system/getenforce.txt` |
| Root | `which su` → exit 1 (nenhum `su`) | `system/su_check.txt` |
| Bootloader | `ro.boot.flash.locked=1`, `verifiedbootstate=green`, `oem_unlock_allowed=1` | `system/getprop.txt` |
| Modelo / build | `UnionTV`, `2K18FHDATV`, `PPR2.180905.006.A1`, Android 9 (SDK 28) | `system/getprop.txt` |
| Software | `V8-R41KT01-LF1V343` | `system/getprop.txt` |
| Serial | `1D153A…55481` (parcialmente ocultado; valor integral no arquivo) | `system/getprop.txt` |

### 3.2 Hardware e armazenamento

- **Kernel:** `Linux localhost 4.4.3+ #18 SMP PREEMPT Wed Jan 27 21:55:36 CST 2021 armv7l`.
- **CPU:** 4× ARMv7 `rev 4 (v7l)`, `CPU part 0xd03` (Cortex‑A53, 32 bits), `Hardware: rtd284x`; `ro.product.board=RTD2841`, `ro.hardware.version_id=RT2841` → **Realtek RTD2841**.
- **RAM:** ~1,37 GiB (`MemTotal: 1437396 kB`), swap 1 GiB, CMA 475 MiB.
- **ABI:** `armeabi-v7a, armeabi`; sem 64 bits.
- **Partições (`df -h`, ao vivo):**

| Partição | Tamanho | Uso | Montagem |
|---|---|---|---|
| `mmcblk0p12` | 1,1 G | 98% (30 M livres) | `/system` |
| `mmcblk0p11` | 1,2 G | 76% | `/vendor` |
| `mmcblk0p13` | 4,2 G | 62% (1,5 G livres) | `/data` |
| `mmcblk0p10` | 27 M | 85% | `/tclconfig` |
| `mmcblk0p9` | 14 M | 2% | `/rtdata` |
| `mmcblk0p7` | 22 M | 11% | `/userdata` |
| `mmcblk0p6` | 27 M | 2% | `/cache` |
| `mmcblk0p5`, `p8` | 6,7 M cada | 1–2% | `/impdata`, `/persist` |

- **`/proc/partitions`:** `Permission denied` para `shell` — isso **explica** o arquivo vazio da coleta anterior. Não é falha de captura, é restrição de permissão.
- **Mapa `by-name`:** `frp p1`, `misc p2`, `res p3`, `optee_armtz p4`, `impdata p5`, `cache p6`, `userdata p7`, `persist p8`, `rtdata p9`, `tclconfig p10`, `vendor p11`, `system p12`, `data p13`. Bootloader/boot/dtb **não** aparecem como partições legíveis pelo `shell`.

### 3.3 Serviços

`adbd`, `sserver`, `rtkd`, `rtk_burn_key`, `vendor.realtek.{ginga,input,media,system,tv}@1.0-service`, `vendor.tcl.input@1.0-service`, `tee-supplicant`, `com.tcl.factory.service`, `TVKitService`, `oem_lock`, `ethernet`, `tv_input`, `wpa_supplicant`. Coletados em `evidence_live_2026-11-19/adb/{services,packages}.txt`.

---

## 4. Função 3 — Rede (ao vivo, dentro da TV)

| Item | Valor |
|---|---|
| `wlan0` | `192.168.1.17/24`, MAC `f0:a3:b2:63:3c:7f`, UP |
| `eth0` | `NO-CARRIER`, DOWN, MAC `d8:14:df:0b:fc:87` (cabo desconectado) |
| `p2p0` | DOWN, MAC `f2:a3:b2:63:3c:7f` |
| Rota | `192.168.1.0/24 dev wlan0 proto kernel scope link src 192.168.1.17` |
| Gateway DHCP | `192.168.1.1` |
| Porta 5555 | `:::5555 LISTEN`; sessão `ESTABLISHED` com nosso host `192.168.1.14` |
| Outras portas | `9080`, `8008`, `8009`, `8443`, `9000`, `6466`, `6467`, `41818`, `44643`, `38243`, `10042` |

**Nota sobre o `netstat`:** a linha `::ffff:192.168.1.1:5555 ↔ ::ffff:192.168.1.:41036` está **truncada** pela largura de coluna. Com a captura ao vivo sabemos que a forma completa é `::ffff:192.168.1.17:5555` (TV) ↔ `::ffff:192.168.1.14:41036` (host). Isso resolve a ambiguidade da captura antiga.

**Diagnóstico final do "IP bloqueado":** o endereço informado tinha typo (`197` em vez de `192`), e a TV inclusive trocou de `.16` para `.17`. O bloqueio percebido foi apenas **endereço incorreto**, não ADB desligado, não firewall de rede e não autorização recusada.

---

## 5. Evidência nova (2026-11-19)

Diretório: `evidence_live_2026-11-19/` — 18 arquivos, nenhum sobrescreveu a evidência original.

| Arquivo | SHA-256 |
|---|---|
| `adb/packages.txt` | `ba1dd49d845c2de246cf4963016a8752a4404f2d240e7c5dd91e90534a053bd8` |
| `adb/services.txt` | `5820fe7962c860655d45c48abd09a7f9363eff2211f6bc2f892b5d482f29cd50` |
| `network/ip_addr.txt` | `762c31155cfbe95c23543a5fc0598c7bea96d142f51e568d2527cf8a5c7c792f` |
| `network/ip_route.txt` | `44416b7a5c44cb93e39531e653690baecd6770e3e80e071ee51fd5507599a59b` |
| `network/listening_ports.txt` | `ec6245a0f8844a94dbc6d7e48671f46e23946e3fe2ac7615fa53e261c76fbaab` |
| `network/wifi.txt` | `1afdb2510712204e4feb6d8b5fac64ffc08e624f38308f3f816f4218a7344e6b` |
| `system/by-name.txt` | `5b3ae1f70a05be7346dbc468eff87138edb96a47064a48e762e0e379b8b63c50` |
| `system/cpuinfo.txt` | `61b011f3bae417023d75f1f48040a780bafbd8d60bcc2c4c60a5dbb54088645e` |
| `system/df.txt` | `70bfe1d3aab1cc3e4f4b648ea6d133d1d532461ebd57d00c5aa6a748e795ca8c` |
| `system/getenforce.txt` | `7b2fd65719601c3b11b69419a0e731912df048f4ec1579bfc8c3f503e2189220` |
| `system/getprop.txt` | `93b492cc72457f6f0570d18104c6bc959e4b5ffe294fb7211f17495b7522274c` |
| `system/id.txt` | `600e06f9cdc2f1f4aa65a0814108792fae90d32c7f8c078d4b5f668e01f913cb` |
| `system/meminfo.txt` | `e87e580e2ec3a060db9701e98759b7a301016ddf82f42fa91be0471cf000ac5c` |
| `system/mounts.txt` | `371e6d8ffabad1edf5870c840404c374de5277103d12c74d229bf7fde94dc413` |
| `system/partitions.txt` | `79cb4fe303540881a72b6afeb0eb3579a1110ffd1191afd1d57e02f73c7bc5eb` |
| `system/ps.txt` | `54852dd7aac7addcab3c514f2a937717fe978d7ffd9db619d36b463aa7198f33` |
| `system/su_check.txt` | `71ea5f32735fc44ae1aebd681cae70a1884ae812e00ae34bd1f7e5c217271618` |
| `system/uname.txt` | `8aa443a16111389971f234a948ded98309864fd5799914fd53048a3b840830a5` |

Os hashes da evidência antiga foram registrados na versão anterior deste relatório e permanecem válidos (arquivos intactos).

---

## 6. Limitações e pendências

- **[NÃO VERIFICADO]** Modelo comercial exato e revisão da placa (só há `UnionTV` / `2K18FHDATV` / `V8-R41KT01-LF1V343`).
- **[NÃO VERIFICADO]** Estado real do bootloader além das propriedades (`fastboot` não foi acessado).
- **[NÃO VERIFICADO]** Capacidade total do eMMC e layout de `boot`/`dtb` — `/proc/partitions` negado.
- **[NÃO VERIFICADO]** Estabilidade do endereço `192.168.1.17` (DHCP pode mudá-lo de novo); o MAC é âncora mais confiável.
- **[NÃO VERIFICADO]** Conteúdo de `factory_service_dump.txt` e `tcl_tv_dump.txt` (vazios na coleta antiga).
- Nenhuma conclusão sobre portabilidade de Linux ou uso como servidor foi feita — fora do escopo escolhido.

---

## 7. Ações de escrita — planejadas, NÃO executadas

| Ação | Status | Motivo / pré-requisito |
|---|---|---|
| `adb root` | **Bloqueado** | `ro.secure=1`, SELinux Enforcing, sem `su`; nenhum exploit verificado |
| `remount /system` | **Bloqueado** | `/system` montado `ro`, bootloader travado, sem root; `/system` já está com 98% de uso |
| OEM unlock via `fastboot flashing unlock` | **Planejado, aguardando aprovação** | `oem_unlock_allowed=1` permite, mas **apaga `/data`**; sem acesso confirmado ao fastboot |
| Flash de firmware | **Bloqueado** | Sem imagem exata para `2K18FHDATV`/RTD2841 e sem backup |
| Backup de partições | **Planejado, aguardando aprovação** | Requer root/recovery; como `shell` não há leitura de blocos |
| `adb disconnect` | Não executado | Sessão deixada ativa para você continuar; é apenas fechar a conexão, sem risco |

**Ordem segura:** manter o IP confirmado → backup integral com hashes → documentar recuperação (`ro.boot.console=ttyS0`) → só então considerar unlock/flash, com aprovação explícita.

---

## 8. Formato exigido (agents.md)

```yaml
date: 2026-11-19
task: "Recon ADB e rede — coleta ao vivo somente leitura apos correcao do IP informado"
status: completed
target:
  model: "UnionTV / 2K18FHDATV (modelo comercial ainda nao verificado)"
  board: "Realtek RTD2841 (rtd284x) — verificado por getprop/cpuinfo/first capture"
  ip_as_supplied: "197.168.1.17"
  ip_verified: true
  ip_corrected_to: "192.168.1.17"
  previous_observed_ip: "192.168.1.16 (2026-10-28)"
  mac_wlan0: "f0:a3:b2:63:3c:7f"
access:
  adb_state: "connected via TCP 192.168.1.17:5555; adb devices = device (autorizado)"
  privilege: "uid=2000(shell), SELinux Enforcing, sem su"
  bootloader_locked: true
  verified_boot_state: "green"
observations:
  - "TV responde em 192.168.1.17:5555; ping ICMP falha mas ARP e porta TCP confirmam alcance"
  - "192.168.1.16 hoje e outro dispositivo (MAC ba:4a:f0:aa:60:7d)"
  - "Kernel 4.4.3+ armv7l, 4x Cortex-A53 (part 0xd03), Hardware rtd284x"
  - "Android 9 SDK 28, build PPR2.180905.006.A1, ro.build.type=user"
  - "MemTotal ~1.37 GiB; /system 1.1G 98%; /data 4.2G 62%"
  - "/proc/partitions negado para shell (Permission denied)"
commands_and_tools:
  - "adb version, adb devices -l, adb connect 192.168.1.17:5555"
  - "ip addr, ip route, ip neigh, ping, nc -vz"
  - "adb shell: uname -a, id, getenforce, getprop, cat /proc/cpuinfo, cat /proc/meminfo, mount, df -h, ps, ip addr, ip route, netstat, pm list packages, service list"
evidence_files:
  - "evidence_live_2026-11-19/system/getprop.txt"
  - "evidence_live_2026-11-19/system/id.txt"
  - "evidence_live_2026-11-19/system/df.txt"
  - "evidence_live_2026-11-19/network/ip_addr.txt"
  - "evidence_live_2026-11-19/network/ip_route.txt"
  - "evidence_live_2026-11-19/network/listening_ports.txt"
  - "evidence_live_2026-11-19/adb/services.txt"
hashes:
  - "SHA-256 de 18 arquivos em evidence_live_2026-11-19, tabela sec. 5"
hypotheses:
  - "Confirmado: IP informado tinha typo 197->192; TV hoje esta em 192.168.1.17"
  - "Confirmado: ADB TCP habilitado e autorizado; bloqueio percebido era endereco errado"
risks:
  - "Endereco pode mudar por DHCP; usar MAC f0:a3:b2:63:3c:7f como referencia"
  - "Sem root, nao ha leitura de /proc/partitions nem de particoes de boot"
  - "Sessao ADB ficou aberta; nenhuma acao de escrita foi executada"
next_steps:
  - "Se desejar, desconectar com adb disconnect 192.168.1.17:5555"
  - "Antes de qualquer escrita: backup, hashes e plano de recuperacao via ttyS0"
requires_user_approval: true
```

---

## 9. Encerramento

- **Nada foi escrito na TV.** A sessão ADB foi apenas aberta para leitura.
- Artefatos criados: `evidence_live_2026-11-19/` (18 arquivos) e este relatório atualizado.
- **Correção central:** o IP `197.168.1.17` era quase correto — o certo é `192.168.1.17`. A TV estava em `.16` em outubro e passou a `.17`; o MAC idêntico prova que é o mesmo aparelho.
- Ações de escrita seguem **bloqueadas** até aprovação explícita com imagem verificada e plano de recuperação.
