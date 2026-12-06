# RESTART_PLAN — retomada quando o controle voltar (2026-12-04)

| Campo | Valor |
|---|---|
| Status atual | Caminho por controle BLOQUEADO (fisico) — sem impacto nos entregaveis |
| Objetivo | acesso privilegiado -> backup -> troca de SO -> servidor |

## 1. Por que travou (evidencia)

- Teclas globais TCL chegam por broadcast android.intent.action.GLOBAL_BUTTON com extra parcelavel KeyEvent (GlobalKeyReceiver, decompilado do KeyCustomFunctionService). am broadcast do shell nao anexa parcelavel — a injecao depende do pipeline IR do controle fisico.
- input keyevent so alcanca a janela em foco: testado 1950 no launcher, o Design Mode nao abriu (dumpsys window + uiautomator comprovam foco inalterado).

## 2. Sequencia de retomada

PASSO A — Design Mode (custo zero, primeiro): com o controle, Home + 1950; se abrir, verificar Other -> ADB (OFF/ON) e UartEnable conforme manual RT2841 pag. 22.

PASSO B — descoberta do modo de boot (reversivel): verificar qual interface o bootloader expoe (fastboot ou ferramenta proprietaria Realtek). Decisao conjunta com o pesquisador antes de qualquer acao de estado.

PASSO C — acesso privilegiado (destrutivo em /data; pesquisador ja aceitou o risco): executar somente com ordem explicita no momento, apos PASSO B.

PASSO D — pos-acesso, coletar: imagens das particoes com hash, /proc/partitions, /proc/cmdline, dtb em uso, /proc/config.gz, pull de /vendor e /system; revalidar SERVER_SUITABILITY e o plano Linux com drivers reais.

## 3. Alternativas sem controle

- Modo burn USB da Realtek (teclas no power-on) — independente de controle.
- Exploit (caminho 3 do pesquisador) — root temporario em kernel 4.4.3/Android 9; nao sobrevive a reboot; ultimo recurso.

## 4. Estado dos entregaveis

Tudo preservado e hasheado: 56 arquivos em evidence_live_2026-12-04/ (sha256sum -c: todos SUCESSO), 10 APKs coletados e analisados, fonte do kernel oficial, 8 relatorios em reports/, MASTER_REPORT.yaml valido.
