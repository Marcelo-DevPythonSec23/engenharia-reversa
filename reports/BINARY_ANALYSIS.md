# BINARY_ANALYSIS — analise estatica dos artefatos coletados (2026-12-04)

| Campo | Valor |
|---|---|
| Data | 2026-12-04 |
| Fonte | evidence_live_2026-12-04/binaries/*.apk + extracao de trabalho das libs armeabi |
| Artefatos | evidence_live_2026-12-04/analysis/ (parser, manifestos, tabelas de simbolos) |
| Metodo | parser AXML proprio (python), readelf/dynsyms+c++filt, objdump raw (cross-objdump ARM), strings |

## 1. AndroidManifest dos 3 APKs (parser AXML proprio — axml2.py)

| APK | package | versionName | versionCode | min/target SDK | perms | componentes |
|---|---|---|---|---|---|---|
| InitSetup.apk | com.tcl.initsetup | 1.1.02 | 1102 | 19 / 23 | 26 | 18 |
| TvProvider.apk | com.android.providers.tv | 9 | 28 | 28 / 28 | 3 | 5 |
| GoogleTVCustomer.apk | com.tcl.partnercustomizer | 8.26.046519e | 826 | 26 / 26 | 16 | 6 |

Destaques: InitSetup (assistente de configuracao TCL) pede SEND_SMS e WRITE_SECURE_SETTINGS; GoogleTVCustomer (partnercustomizer) pede RECORD_AUDIO, SET_TIME, CHANGE_COMPONENT_ENABLED_STATE e READ_GSERVICES — superficie de ataque relevante para avaliacao de servidor.

## 2. Bibliotecas nativas armeabi (GoogleTVCustomer.apk)

| Lib | Tamanho | Formato | dynsyms FUNC (demangled) | Notas |
|---|---|---|---|---|
| libnMg.so | 280 KB | ELF32 LSB ARM EABI5, stripped | 181 | JNI (JNIEnv nas assinaturas); namespace crazy::; exports iat_open, GetApiLevel |
| libvdog.so | 1,6 MB | ELF32 LSB ARM EABI5, stripped, secoes nao-padrao (so DYNSYM/STRTAB/DYNAMIC; codigo no PT_LOAD) | 392 | telemetria JSON uuid/data/token; crazy::elfhash, crazy::crc32, crazy::GetEnv, anti_debug_start() |
| libsqlite_encrypt.so | 493 KB | ELF32 LSB ARM EABI5, stripped | 207 | strings "Encypt SQLite 3", "MySqliteMagic" (formato proprio cifrado); crypto++ embutido (__ndk1) |

## 3. Achados de seguranca

- libvdog.so: anti_debug_start() (76 B @0x4a25d) — tecnica anti-depuracao; crazy::elfhash (hash de nomes) tipico de ofuscacao de imports.
- libvdog.so: telemetria com jsonString={"uuid":%d,"data":"%s","token":"%s"} @0x70d98 (formato de reporte com token).
- libsqlite_encrypt.so: camada de cifra propria sobre SQLite (magica MySqliteMagic); algoritmo nao identificado por nome.
- As tres libs compratilham o namespace crazy (codigo vendor comum).

## 4. Limitacoes

- libvdog.so nao possui secoes .text/.rodate nomeadas → objdump -d indisponivel; desmontagem crua possivel mas exige sincronizacao ARM/Thumb manual (binario misto). Funcoes registradas em analysis/dynsyms_*.txt para trabalho futuro.
- APKs tem dex; analise de bytecode Java nao executada nesta etapa (sem JADX/aapt no host).

---
Investigation Coordinator, 2026-12-04.
