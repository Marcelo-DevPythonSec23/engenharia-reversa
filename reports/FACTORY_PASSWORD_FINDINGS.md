# FACTORY_PASSWORD_FINDINGS — analise da tela de senha de fabrica (2026-12-04)

| Campo | Valor |
|---|---|
| Data | 2026-12-04 |
| Metodo | uiautomator dump (sem foto), dumpsys window/activity, getprop, busca nos decompilados |
| Evidencia | evidence_live_2026-12-04/system/ui_factory.xml, ui_factory2.xml, factory_current_focus.txt |

## 1. Identificacao da tela (sem necessidade de foto)

- Dialogo ativo: AlertDialog do com.tcl.factory.view — titulo "Enter Password", campo com.tcl.factory.view:id/input_initPsd, botoes OK / CANCEL (ui_factory.xml).
- Estrutura: package com.tcl.factory.view, MainMenu em primeiro plano, app rodando com uid=1000 (system) (dumpsys activity).
- Modal: BACK (keyevent 4) nao fecha — o mesmo dialogo persiste (ui_factory2.xml).

## 2. Manual TCL RT2841 (pesquisador, 2026-12-04)

- Fonte: manualzz.com/doc/60169742/tcl-rtd2841-series-service-manual (copia em manualslib.com/manual/1874491).
- Codigos documentados: 9735 = habilitar Factory Hotkey (Sita P Mode); 1950 = entrar no Design Main Menu.
- Design Mode (pag. 22): submenu Other -> UartEnable, WatchDog, ADB (OFF/ON) — habilitacao/desabilitacao documentada.
- Manual NAO documenta PIN universal do FactorySettings — compativel com o dialogo proprio "Enter Password" observado.

## 3. O que NAO foi encontrado (buscas executadas)

- getprop ao vivo: nenhuma propriedade de senha/pin/factory.
- Particoes /tclconfig, /rtdata, /persist, /userdata: Permission denied ao shell (UIDs de sistema).
- APK FactorySettings (3,3 MB, /vendor/app): DAC rwxrwxr-x mas pull negado pelo SELinux — codigo do verificador inacessivel ao shell.
- Decompilados: nenhuma referencia a input_initPsd/EnterPassword. Unico "0000" esta no LockDialog do Setup Wizard (checagem propria do initsetup, nao da fabrica).

## 4. Conclusao e proximo passo

- A tela e a autenticacao propria do FactorySettings (nao os codigos de controle 9735/1950). Sem o verificador, nao ha derivacao da senha por evidencia.
- Caminho mais promissor segue o manual: entrar no DESIGN MAIN MENU (1950 pelo controle, apos sair do FactorySettings). O manual documenta la UartEnable e ADB OFF/ON — possivelmente sem senha propria.
- Aguardando acao fisica: no controle, sair do FactorySettings (Home), digitar 1950 e reportar o que aparece (ou foto da tela).

## 5. Alertas

- NAO executar no menu de fabrica: Reset ALL, NVM Reset, USB Update, alteracao de Project ID.
- Nenhuma escrita foi executada nesta etapa.
