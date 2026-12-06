# PRE_UNLOCK_SWEEP — varredura pre-desbloqueio + decisao do pesquisador (2026-12-04)

| Campo | Valor |
|---|---|
| Data | 2026-12-04 |
| Contexto | Pesquisador autorizou, se o 1950 falhar, seguir pelo desbloqueio OEM (aceita apagar /data e o risco de brick) |
| Metodo | adb pull em todos os APKs TCL/Realtek listados; JADX nos novos; hashes |

## 1. Varredura executada ANTES de qualquer wipe

De 32 APKs TCL/Realtek no aparelho: 7 legiveis pelo shell (todos em /system*), 25 negados pelo SELinux (/vendor/app).

| APK coletado | Caminho |
|---|---|
| pre_InitSetup.apk (ja analisado) | /system/app |
| pre_GoogleTVCustomer.apk (ja analisado) | /system/priv-app |
| pre_TvProvider... (via pull separado) | /system/priv-app |
| pre_RTKNetflixSetting.apk | /system/app |
| pre_TCLBTRcuService.apk | /system/product/app |
| pre_TCLHome_passive.apk | /system/product/app |
| pre_KeyCustomFunctionService.apk (NOVO — mapeamento de teclas do controle) | /system/product/app |
| pre_TCL_AutoPair.apk (NOVO — pareamento BT) | /system/product/app |

Local: evidence_live_2026-12-04/binaries/ — todos com SHA-256 no SHA256SUMS.txt.

## 2. Novos achados (JADX)

- KeyCustomFunctionService (20 classes): usa FactoryManager; doGetAttribute(46) = FACTORY_ATTR_WARM_UP_MODE (log proprio). Confirmado que apps de sistema leem atributos de fabrica.
- Nenhum codigo de tecla para factory/design encontrado nos novos APKs (1950/9735 nao aparecem — vivem em app de controle remoto NAO coletavel, ex.: KeyHelp em /vendor/app, negado).
- API FactoryManager observada: atributos 0 (project ID), 46 (warm-up), 94 (regiao/shop).

## 3. Decisao do pesquisador (registro)

- Caminho 1 (PIN/Design Mode 1950): testar primeiro, sem custo.
- Caminho 2 (desbloqueio OEM): se o 1 falhar — ACEITA apagar /data e o risco de brick. Pesquisador NAO tem equipamento para abrir a TV (serial ttyS0 fica sem rede de seguranca fisica).
- Caminho 3 (exploit): disponivel se necessario.
- Risco aceito explicitamente. Nenhuma escrita ainda executada.

## 4. Plano de execucao do desbloqueio (com ressalvas)

- PRE-REQUISITO NAO VERIFICADO: acesso ao bootloader/fastboot deste aparelho. ro.bootloader=unknown, ro.bootmode=unknown; Realtek frequentemente usa ferramenta proprietaria (nao fastboot padrao). Descobrir: reboot em modo bootloader e inspecionar (acao de estado reversivel, mas requer sua aprovacao no momento).
- ORDEM: (a) testar 1950; (b) se falhar, descobrir modo de boot; (c) desbloquear; (d) backup nao sera possivel apos wipe — por isso a varredura acima foi feita ANTES.
- Lembretes: ADB TCP pode nao voltar sozinho apos reboot (persist.sys nao confirmado); MAC f0:a3:b2:63:3c:7f como ancora; NAO usar Reset ALL / NVM Reset / USB Update no menu de fabrica.
