# Referencias do Manual de Servico RT2841 (fornecidas pelo pesquisador, 2026-12-04)

| Campo | Valor |
|---|---|
| Fonte primaria | manualzz.com/doc/60169742/tcl-rtd2841-series-service-manual |
| Copia | manualslib.com/manual/1874491/Tcl-Rt2841-Series.html |
| Natureza | Documentacao do pesquisador acrescentada a investigacao (nao verificada por fetch automatizado — os sites retornaram 403) |

## Codigos documentados

| Codigo | Finalidade | E PIN do Factory Menu? |
|---|---|---|
| 9735 | Habilitar Factory Hotkey (Sita P Mode) | Nao |
| 1950 | Entrar no Design Main Menu | Nao |
| 1234 | Controle parental | Nao |
| 0423 | Recuperacao de controle parental | Nao |

O manual NAO documenta PIN universal para autenticar o FactorySettings.

## Achado principal (pagina 22, Design Mode)

- Submenu `Other` contem: `UartEnable`, `WatchDog`, `ADB` (estado OFF/ON com descricao de habilitacao/desabilitacao).
- Implicacao: possibilidade documentada de habilitar ADB e a UART pelo menu de servico, sem modificacao de kernel.

## Notas de conducao (do pesquisador)

- Nao executar no menu de fabrica: Reset ALL, NVM Reset, USB Update, alteracao de Project ID.
- Solicitar evidencia (foto) da tela que pede senha antes de prosseguir — verificamos por uiautomator que e o dialogo proprio do FactorySettings ("Enter Password", campo input_initPsd).

## Cruzamento com a investigacao

- Confirmado na TV: activity `com.tcl.factory.view/.MainMenu` com action `com.tcl.factory.intent.action.FACTORYMENU` (aberta via ADB, 2026-12-04).
- API `com.tcl.factory.FactoryManager` observada no codigo decompilado (leitores e escritores de atributos: 0=project ID, 46=warm-up mode, 94=regiao/ambiente).
