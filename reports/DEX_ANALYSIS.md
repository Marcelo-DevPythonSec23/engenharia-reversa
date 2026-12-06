# DEX_ANALYSIS — analise de bytecode dos APKs coletados (2026-12-04)

| Campo | Valor |
|---|---|
| Data | 2026-12-04 |
| Ferramenta | JADX 1.5.1 (baixado de github.com/skylot/jadx/releases, SHA verificado) rodando em OpenJDK 17 obtido sem root (apt-get download + dpkg -x) |
| Alvos | InitSetup.apk, TvProvider.apk, GoogleTVCustomer.apk (evidence_live_2026-12-04/binaries/) |
| Saida | 974 arquivos .java descompilados (23 MB); fontes-chave em evidence_live_2026-12-04/analysis/dex/ |

## 1. Inventario

| APK | classes .java | Pacotes principais |
|---|---|---|
| InitSetup.apk (com.tcl.initsetup 1.1.02) | 957 | com.tcl.{ttvs,weixin,initsetup,usercenter,appconfiger,uicompat,ff,areaconfiger}, org.*, bi, commentjson |
| TvProvider.apk (com.android.providers.tv) | 9 | com.android.providers.tv |
| GoogleTVCustomer.apk (com.tcl.partnercustomizer 8.26.046519e) | 8 | com.vdog, com.tcl.partnercustomizer |

## 2. Achado principal: stack protegido vdog (GoogleTVCustomer)

A camada Java com.vdog (8 classes: a, VDogApplication, Defines, VLibrary) e um carregador de payload cifrado:

- Defines.java define: SO_ARM=libvdog.so, SO_NMG_ARM=libnMg.so, SO_SQLITE_ARM=libsqlite_encrypt.so; ASSETS_ENC="meta-inf/", ENC_MF="enc.mf", CERT0="cert0", MAIN_DATA="main.data", DATARC, RES_DATA, SCREEN_TABLE, SUB_ASSETS="main000/".
- com.vdog.a extrai em runtime os assets main000/{main.data, datarc, res.data, cert0}, meta-inf/enc.mf, scrtable.dat e as 3 libs .so para o diretorio de dados do app, e carrega codigo via DexClassLoader/reflexao.
- Conexao com a analise nativa: as libs extraidas sao exatamente as analisadas em reports/BINARY_ANALYSIS.md (ELF32 ARM, namespace crazy, anti_debug_start, telemetria JSON uuid/data/token, SQLite cifrado MySqliteMagic). O certificado cert0 correlaciona-se com a identidade Widevine/RDT2984D vista no TLS 8443.

## 3. Outros achados

- InitSetup.apk inclui SDK WeChat (com.tcl.weixin: WeiXmppManager, QRCodeUtils) para login no user center; com.tcl.usercenter e com.tcl.appconfiger para provisionamento.
- Enderecos HTTP explicitos encontrados sao apenas de bibliotecas de terceiros (weixin/schema); endpoints proprietarios residem no payload cifrado (main.data) — nao inspecionavel sem execucao.
- TvProvider: 9 classes, EPG padrao AOSP (TvProvider, EpgDataCleanupService, receptores).

## 4. Implicacoes

- Telemetria/protecao: o app partnercustomizer executa codigo cifrado extraido em runtime (anti-analise), com anti-debug nativo e banco SQLite cifrado — qualquer avaliacao de seguranca do firmware deve tratar esse stack como caixa-preta.
- Nenhum segredo (senha/token) foi exposto nesta analise estatica; nao havia credenciais em claro nas 974 classes.

## 5. Limitacoes

- Payload main000/main.data cifrado: nao descompilado (seria necessaria execucao ou reversao do carregador).
- JADX 1.5.1 reportou 1 excecao benigna no carregamento do GoogleTVCustomer (97/98 classes OK).

---
Ferramentas obtidas sem root: openjdk-17-jre-headless (deb extraido, symlinks /etc corrigidos) + jadx-1.5.1.zip. Tabelas de simbolos e manifestos em evidence_live_2026-12-04/analysis/.
