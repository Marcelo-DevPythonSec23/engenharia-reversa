# Engenharia Reversa de Smart TV TCL — Analise de Sistema Embarcado e Rede

> Projeto independente de pesquisa em sistemas embarcados, Android, analise de trafego de rede e investigacao tecnica.

**Status (2026-12-05): FASE 2 CONCLUIDA** — investigacao documentada com evidencia verificavel; acesso privilegiado ainda pendente (ver Limitacoes).

## Atualizacao 2026-12-05 — organizacao do repositorio

Este repositorio foi reorganizado para separar documentacao, relatorios e evidencias:

| Pasta | Conteudo |
|---|---|
| `docs/` | `agents.md-original.md` (papeis e formato), `context.md`, `memory.md` (fatos duraveis), `manual-rt2841-referencias.md` (manual de servico) |
| `reports/` | 11 relatorios tecnicos + `MASTER_REPORT.yaml` (formato consolidado) |
| `evidence/2026-10-28/` | primeira coleta ao vivo |
| `evidence/2026-11-19/` | coleta ao vivo (18 arquivos, hashes conferidos) |
| `evidence/2026-12-04/` | coleta ao vivo + analises (arquivos com SHA-256 verificados) |
| `sources/` | procedencia da fonte oficial do kernel RTD2841 (tarball excluido do git por limite de 100 MB do GitHub; hash preservado) |

Integridade: hashes SHA-256 de todas as evidencias em `evidence/2026-12-04/SHA256SUMS.txt` e resumo em `MANIFEST.sha256`.

## Resumo do dispositivo (verificado)

| Item | Valor | Fonte |
|---|---|---|
| Modelo | UnionTV / 2K18FHDATV (modelo comercial nao verificado) | getprop |
| SoC/placa | Realtek RTD2841 (`ro.product.board`), hardware `rtd284x` | getprop/cpuinfo |
| CPU | 4x Cortex-A53 ARMv7 (32 bits, `armv7l`) | cpuinfo |
| Kernel | 4.4.3+ (build 27/01/2021) | uname |
| SO | Android 9 (SDK 28), build `user`/`release-keys` | getprop |
| RAM | ~1,37 GiB (MemAvailable ~621 MiB) | meminfo |
| Armazenamento | eMMC, 13 particoes nomeadas; `/data` 4,2G | df/by-name |
| IP atual | `192.168.1.29/24` (agents.md), MAC `f0:a3:b2:63:3c:7f` | coleta ao vivo 2026-12-04 |
| Acesso | ADB TCP 5555 autorizado; `uid=2000(shell)`; SELinux Enforcing | id/getenforce |

## Estado por vertente (agents.md)

| Funcao | Status | Entregavel |
|---|---|---|
| 1 Coordinator | concluida | `reports/MASTER_REPORT.yaml` |
| 2 ADB Recon | concluida | `evidence/*` |
| 3 Rede | concluida | relatorio 2026-11-19 + adendos |
| 4 Firmware/FS Triage | concluida | secao 5 do audit |
| 5 Binary Analyst | concluida | `reports/BINARY_ANALYSIS.md`, `reports/DEX_ANALYSIS.md` |
| 6 Linux Porting | concluida | `reports/KERNEL_SOURCE_ACQUISITION.md`, `reports/PLATFORM_HARDWARE_ANALYSIS.md` |
| 7 Server Suitability | concluida | `reports/SERVER_SUITABILITY.md` |
| 8 Evidence Reviewer | concluida | veredito no audit |

## Limitacoes atuais (explicitas)

- **Sem acesso privilegiado**: shell `uid=2000`, sem `su`, sem leitura de `/proc/partitions`, `/proc/cmdline` ou dos diretorios `/vendor`, `/system`, `/tclconfig` etc. (SELinux nega ao shell).
- **Sem imagem de firmware**: nenhuma particao foi copiada; o kernel oficial TCL foi adquirido do GitHub (TCLOpenSource/rtk2841), mas o firmware do aparelho nao.
- **Bootloader travado** nas propriedades de boot; a politica de desbloqueio OEM esta **permitida e habilitada** nas configuracoes do aparelho (toggle verificado em 2026-12-04), mas a interface de desbloqueio (ferramenta padrao vs. proprietaria Realtek) **nao foi verificada** — exige cabo USB ate o host.
- **Serial `ttyS0` documentado** (cmdline oficial `console=ttyS0,115200`; UART @`0x18062300`), mas **sem acesso fisico** (pesquisador nao tem equipamento para abrir a TV).
- **Menu de fabrica**: identificado e aberto via ADB, protegido por dialogo "Enter Password" (`input_initPsd`) cujo verificador nao e acessivel ao shell.
- **Controle remoto indisponivel** no momento — bloqueia a sequencia `1950` (Design Mode com `ADB OFF/ON`, manual RT2841).
- **Build #18/2021 do kernel**: mais novo que a arvore publica; diffs desconhecidos sem o dtb/config do aparelho.
- Nao houve exploracao de vulnerabilidades, descriptografia de trafego nem acesso root.

## Metas / proximos passos

1. Retomar com o controle remoto: `1950` -> Design Mode -> `ADB ON`/`UartEnable` (manual RT2841, pag. 22) — sem perda de dados.
2. Descobrir a interface do bootloader (desbloqueio por ferramenta padrao ou proprietaria Realtek) — requer cabo USB TV<->host (identificar a porta de servico).
3. Com acesso privilegiado: backup com hash de todas as particoes antes de qualquer modificacao.
4. Substituicao do SO por Linux (plano em `reports/PLATFORM_HARDWARE_ANALYSIS.md`) com recuperacao via serial `ttyS0`.
5. Uso como servidor conforme `reports/SERVER_SUITABILITY.md`.

Plano de retomada completo: `reports/RESTART_PLAN.md`.

## Indice de relatorios

| Relatorio | Conteudo |
|---|---|
| `INITIAL_EVIDENCE_AUDIT.md` | auditoria das evidencias + divergencia de IPs + adendos |
| `EVIDENCE_LIVE_2026-12-04.md` | coleta ao vivo em .29 + atribuicao de portas + interfaces web |
| `KERNEL_SOURCE_ACQUISITION.md` | fonte oficial do kernel RTD2841 (hashes, verificacoes) |
| `PLATFORM_HARDWARE_ANALYSIS.md` | device tree decompiado + matriz de drivers |
| `BINARY_ANALYSIS.md` | manifestos AXML, libs ARM, simbolos, stack vdog |
| `DEX_ANALYSIS.md` | 974 classes descompiladas (JADX), payload cifrado |
| `SERVER_SUITABILITY.md` | veredito por servico (viavel condicionalmente) |
| `FACTORY_PATH.md` | menu de fabrica: ponto de entrada + API FactoryManager |
| `FACTORY_PASSWORD_FINDINGS.md` | dialogo de senha identificado; buscas executadas |
| `PRE_UNLOCK_SWEEP.md` | varredura pre-wipe + decisao do pesquisador |
| `RESTART_PLAN.md` | plano de retomada quando o controle voltar |
| `MASTER_REPORT.yaml` | consolidado (22 observacoes, formato agents.md) |

---
*Documentacao original (fase 1, preservada abaixo).*

# Engenharia Reversa de Smart TV TCL — Análise de Sistema Embarcado e Rede

> Projeto independente de pesquisa em sistemas embarcados, Android, análise de tráfego de rede e investigação técnica.

## 📌 Sobre o projeto

Este projeto documenta a investigação técnica e a engenharia reversa exploratória de uma Smart TV TCL equipada com um sistema baseado em Android.

A investigação começou após a identificação de uma anomalia na reprodução de cores da tela e evoluiu para a análise do ambiente de software, da arquitetura de hardware, das interfaces de depuração, dos serviços de rede expostos e de aspectos da comunicação do dispositivo.

O objetivo foi compreender melhor o funcionamento interno do equipamento, identificar interfaces acessíveis, analisar seu comportamento e documentar as limitações encontradas durante a investigação.

A pesquisa foi realizada em um dispositivo ao qual eu tinha acesso e conectado à minha própria rede local.

## 🎯 Objetivos

* Identificar o sistema operacional, a versão do kernel e a arquitetura do dispositivo.
* Investigar as interfaces de depuração disponíveis no Android.
* Examinar propriedades do sistema, permissões e informações acessíveis pelo shell.
* Inspecionar referências a partições, sistemas de arquivos e configurações de inicialização.
* Identificar serviços de rede acessíveis na rede local.
* Analisar informações de certificados TLS e padrões observáveis no tráfego de rede.
* Registrar limitações técnicas e diferenciar observações de hipóteses.
* Desenvolver uma documentação técnica baseada nos resultados da investigação.

## 🖥️ Ambiente investigado

| Componente                   | Informação observada                          |
| ---------------------------- | --------------------------------------------- |
| Fabricante                   | TCL                                           |
| Plataforma identificada      | UnionTV                                       |
| Sistema operacional          | Android 9 Pie                                 |
| Build do Android             | `PPR2.180905.006.A1`                          |
| Patch de segurança           | 1 de novembro de 2020                         |
| Kernel Linux                 | `4.4.3+`                                      |
| Data de compilação do kernel | 27 de janeiro de 2021                         |
| Arquitetura reportada        | `armv7l`                                      |
| Processador                  | ARM Cortex-A53, com quatro núcleos reportados |
| Memória RAM reportada        | Aproximadamente 1,4 GB                        |
| Interface de depuração       | Android Debug Bridge (ADB)                    |
| Ambiente de rede             | Rede local IPv4                               |

Também foram encontrados identificadores relacionados à família Realtek RT284x. A variante exata do SoC não foi confirmada de maneira conclusiva.

## 🔬 Metodologia de investigação

### 1. Identificação do sistema e do hardware

Foram examinadas propriedades do sistema e informações disponibilizadas pelo shell para estabelecer uma referência inicial sobre o ambiente do dispositivo.

A investigação identificou:

* Android 9 Pie.
* Kernel Linux 4.4.3+.
* Ambiente de usuário ARM de 32 bits.
* Referências ao processador ARM Cortex-A53.
* Aproximadamente 1,4 GB de memória RAM reportada.
* Identificadores de build associados à plataforma UnionTV.
* Referências à família de hardware Realtek RT284x.

Essas informações ajudaram a caracterizar o equipamento e orientar as etapas seguintes.

### 2. Análise do Android Debug Bridge (ADB)

O ADB foi utilizado para obter acesso ao shell e consultar informações disponibilizadas pelo firmware.

A sessão identificada utilizava o usuário não privilegiado `shell`:

```text
uid=2000(shell)
```

Outras propriedades observadas incluíram:

* SELinux em modo `Enforcing`.
* Propriedade `ro.debuggable=0`.
* Verified Boot reportando o estado `green`.
* Estado do bootloader reportado como bloqueado.
* Autorização persistente de depuração durante parte da investigação.

Essas informações indicaram a presença de restrições de segurança características de uma configuração de produção.

**Limitação de privilégios:** o acesso disponível não forneceu privilégios de root. Algumas informações internas permaneceram inacessíveis devido às permissões impostas pelo sistema.

Durante a investigação, a conectividade ADB variou. Embora o acesso remoto tenha sido estabelecido anteriormente, tentativas posteriores de conexão à porta TCP `5555` foram recusadas. A causa dessa mudança não foi determinada.

### 3. Inspeção do sistema de arquivos e da inicialização

Foram examinadas referências à organização do sistema de arquivos, aos pontos de montagem e à configuração de inicialização do Android.

Entre os elementos investigados ou identificados para análise estavam:

```text
/fstab.rtd284x
/fstab.rtd284x_pmode
/init.rtd284x.rc
/init.rtd284x.usb.rc
/SH
```

Também foram identificadas referências a partições e componentes como:

* `system`
* `vendor`
* `userdata`
* `misc`
* `optee_armtz`

A investigação considerou as diferenças entre sistemas de arquivos montados como somente leitura e aqueles com permissão de escrita.

O acesso restrito impediu uma inspeção completa de determinados componentes. A identificação de um arquivo ou nome de partição não foi tratada como prova de sua funcionalidade integral.

### 4. Enumeração de serviços de rede

Foram realizados testes de conectividade e enumeração de serviços contra a televisão na rede local.

| Porta TCP | Resultado observado                           | Interpretação                                                       |
| --------- | --------------------------------------------- | ------------------------------------------------------------------- |
| `5555`    | Conexão recusada em teste posterior           | O serviço não aceitou a conexão naquele momento                     |
| `8009`    | Serviço acessível                             | Comportamento compatível com comunicação relacionada ao Google Cast |
| `8443`    | Porta acessível, com negociação TLS observada | Serviço protegido por TLS que exige identificação adicional         |

Uma requisição HTTP ao caminho `/` do serviço na porta `8443` retornou o código `404`.

Esse resultado indica que o recurso solicitado não foi encontrado naquele caminho. Não demonstra, isoladamente, a existência ou a ausência de vulnerabilidades em outros recursos do serviço.

### 5. Análise de certificados e tráfego de rede

A comunicação de rede foi examinada para identificar padrões de tráfego e obter pistas sobre os serviços utilizados pelo dispositivo.

Foram observados:

* Anúncios de serviços relacionados ao Google Cast via mDNS.
* Comunicação envolvendo a porta TCP `8009`.
* Registros de dados de aplicação TLS.
* Tráfego bidirecional recorrente entre dispositivos da rede local.
* Pacotes UDP originados pela televisão.
* Atividade ARP associada à comunicação na rede local.

Durante a análise, foi observado o seguinte início de registro:

```text
17 03 03 00 69
```

Essa sequência é compatível com um cabeçalho de registro TLS contendo dados de aplicação. O registro observado possuía 110 bytes no total, incluindo o cabeçalho de cinco bytes.

O conteúdo da comunicação não foi interpretado integralmente. Não foi possível determinar conclusivamente o significado em nível de aplicação dos dados criptografados apenas a partir desse registro.

**Distinção importante:** padrões de tráfego, tamanhos de pacotes e certificados ajudam a caracterizar uma comunicação, mas não comprovam, por si só, o conteúdo semântico de mensagens criptografadas.

## 🔐 Observações relevantes para segurança

A investigação produziu observações úteis para o estudo de segurança em dispositivos embarcados:

* Existência de uma interface de depuração ADB disponível durante parte dos testes.
* Acesso ao shell com privilégios limitados.
* Restrições impostas por SELinux e pelas permissões do sistema.
* Presença de serviços de rede que merecem caracterização individual.
* Comunicação e descoberta de serviços relacionadas ao Google Cast.
* Possibilidade de examinar metadados TLS e padrões de tráfego sem afirmar que houve descriptografia.
* Limitações de acesso a determinados arquivos e informações internas do dispositivo.

Essas observações descrevem o comportamento e a configuração encontrados durante a investigação. Elas não constituem, isoladamente, evidência de uma vulnerabilidade explorável.

## 🧰 Tecnologias e áreas técnicas

* **Android Debug Bridge (ADB):** acesso ao shell e inspeção do ambiente Android.
* **Linux Shell:** consulta de propriedades e configurações do sistema.
* **TCP/IP:** testes de conectividade e enumeração de serviços.
* **DNS/mDNS:** descoberta de serviços na rede local.
* **TLS:** inspeção de certificados e registros de comunicação.
* **Análise de tráfego:** observação de padrões e características dos pacotes.
* **Internos do Android:** propriedades do sistema, permissões e SELinux.
* **Sistemas embarcados:** arquitetura ARM, configuração do dispositivo e referências a partições.

## ⚠️ Limitações da investigação

Durante o trabalho, foram identificadas limitações técnicas:

* Ausência de acesso root confirmado.
* Restrições de leitura de determinados arquivos e informações internas.
* Disponibilidade inconsistente do ADB remoto.
* Impossibilidade de interpretar conclusivamente o conteúdo de determinados registros criptografados.
* Identificação incompleta da variante exata do hardware.
* Ausência de exploração confirmada de vulnerabilidades.

Essas limitações foram mantidas explícitas para evitar conclusões além do que as observações permitiam sustentar.

## 📊 Resultados

A investigação permitiu estabelecer uma referência técnica sobre o dispositivo e documentar diferentes aspectos de seu ambiente de software e de rede.

Entre os resultados estão:

1. Identificação da versão do Android e do kernel Linux.
2. Caracterização inicial da arquitetura de hardware reportada.
3. Investigação das interfaces de depuração e das restrições de privilégios.
4. Identificação de serviços de rede acessíveis.
5. Observação de mecanismos de descoberta relacionados ao Google Cast.
6. Análise inicial de certificados TLS e registros de tráfego.
7. Inspeção de referências à estrutura do sistema de arquivos e à inicialização.
8. Documentação das limitações e das questões que permaneceram sem resposta.

O projeto demonstra uma abordagem de investigação que combina inspeção de sistema, análise de rede e interpretação cuidadosa de evidências técnicas.

## 🚧 Possíveis etapas futuras

* Investigar a identificação exata do SoC e da placa.
* Examinar com mais profundidade os arquivos de inicialização e as configurações específicas do fabricante.
* Caracterizar individualmente os protocolos dos serviços identificados.
* Comparar o comportamento da rede em diferentes estados do dispositivo.
* Investigar possibilidades de aquisição e verificação de firmware.
* Analisar separadamente a anomalia de cores da tela, distinguindo possíveis causas de hardware e software.

Essas etapas dependem da obtenção de novas evidências e não são apresentadas como resultados já concluídos.

## ⚖️ Escopo e ética

A investigação foi realizada em um dispositivo ao qual eu tinha acesso, conectado à minha própria rede local.

O trabalho teve como foco compreender a arquitetura, as interfaces disponíveis e o comportamento observável do equipamento.

Não há alegação de comprometimento do dispositivo, obtenção de privilégios root, exploração bem-sucedida de vulnerabilidades ou descriptografia completa do tráfego.

As observações diretas foram diferenciadas de interpretações e hipóteses que ainda exigem validação.

## 👨‍💻 Autor

Projeto independente de pesquisa em:

* Cibersegurança e Cyber Threat Intelligence (CTI).
* Engenharia reversa.
* Sistemas embarcados.
* Análise de redes.
* Análise de sistemas operacionais.
* Investigação técnica e análise de evidências digitais.
