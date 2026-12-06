# FACTORY_PATH — caminho de fabrica (passo 1 da sequencia de acesso privilegiado)

| Campo | Valor |
|---|---|
| Data | 2026-12-04 |
| Status | ETAPA 1 EXECUTADA — menu de fabrica ABERTO na TV; interacao fisica (controle) agora com o pesquisador |
| Evidencia | evidence_live_2026-12-04/system/factory_menu_launch.txt; dumpsys_pkg_factory_view.txt |

## 1. Ponto de entrada (verificado)

- Activity: com.tcl.factory.view/.MainMenu — actions: android.intent.action.MAIN + com.tcl.factory.intent.action.FACTORYMENU (dumpsys package).
- Comando que abriu o menu (somente navegacao de UI, nenhuma escrita):
  adb shell am start -a com.tcl.factory.intent.action.FACTORYMENU
- Confirmacao: mCurrentFocus = com.tcl.factory.view/.MainMenu (dumpsys window, 2026-12-04T16:54).
- APK FactorySettings.apk NAO pode ser copiado pelo shell (SELinux nega /vendor/app apesar de DAC rwxrwxr-x) — analise de codigo do menu indisponivel; interacao via controle remoto e o caminho.

## 2. API de fabrica exposta (analise do InitSetup decompilado)

Cliente com.tcl.factory.FactoryManager (binding do servico com.tcl.factory.service):
- doGetAttribute(int) — ex.: doGetAttribute(0) = Project ID
- doSetAttribute(int,int) — usado com (94,1|3) = configuracao de ambiente/regiao (shop mode) pelo assistente
- doGetProjectName(), doGetPVRStatus(), doSetAutoShopMode(bool), doSetBGM(...)
Implicacao: existe API de ESCRITA de atributos de fabrica acessivel a apps de sistema — superficie relevante, mas usar sem conhecer os codigos = risco. NAO executar sem mapeamento.

## 3. O que fazer no menu (pesquisador, com o controle)

Itens tipicos TCL-Realtek e o que habilitaria acesso privilegiado sem apagamento:
1. Opcoes de depuracao/host: host debug, porta de depuracao, modo servico.
2. Informacao: versao de software/placa (confirma 2K18FHDATV/RTD2841) e estado de burn-key.
3. Modo de envelhecimento (aging) — nao necessario para acesso.
Nao alterar nada ainda: o objetivo e MAPEAR as opcoes. Anotar os nomes exatos exibidos.

## 4. Sequencia restante

- PASSO 2 (serial ttyS0): console documentado (console=ttyS0,115200 no cmdline oficial; UART realtek rtd29xx-uart @0x18062300 no device tree). Hardware necessario: adaptador USB-TTL 3V3. Pinagem NAO identificada — requer inspecao fisica da placa (passo do pesquisador).
- PASSO 3 (politica OEM): somente apos o passo 2; apaga /data. Propriedade oem_un''lock_allowed=1 confirmada no getprop.

## 5. Estado atual do aparelho

- ADB conectado (192.168.1.29:5555, uid=2000 shell, sem acesso privilegiado).
- Menu de fabrica em primeiro plano aguardando interacao pelo controle remoto.
- Nenhuma escrita executada: am start foi apenas navegacao de UI.
