# DomainHunter

Comprobador de disponibilidad de dominios en lote. DomainHunter consulta RDAP
cuando el registro del TLD lo ofrece y utiliza WHOIS como alternativa. Para
dominios `.es` emplea el buscador HTTPS público de Dominios.es.

## Características

- Comprueba varios nombres y TLD en una sola ejecución.
- Acepta nombres directamente en la línea de comandos o desde un archivo.
- Clasifica cada dominio como `FREE`, `TAKEN` o `UNKNOWN`.
- Muestra fecha de alta, fecha de caducidad y registrador cuando la fuente los
  publica.
- Usa `certifi` para verificar HTTPS de forma portable, incluso cuando el
  Python de macOS no encuentra correctamente los certificados del sistema.
- Incluye soporte específico para la disponibilidad de dominios `.es` sin usar
  el WHOIS autorizado del puerto 43.
- Incluye una interfaz gráfica de escritorio para cargar o pegar nombres, elegir
  extensiones y consultar los resultados en una tabla.

## Requisitos

- Python 3.11 o posterior.
- Acceso a Internet para las consultas RDAP, HTTPS y, cuando sea necesario,
  WHOIS TCP por el puerto 43.
- El programa `whois` del sistema es opcional y se prefiere cuando está
  disponible. Si no existe, DomainHunter solo usa su fallback TCP para
  servidores incluidos expresamente en la aplicación, actualmente `.io`.

En Debian o Ubuntu se puede instalar el cliente WHOIS opcional con:

```bash
sudo apt update
sudo apt install whois
```

## Instalación desde GitHub

### Opción recomendada: pipx

[`pipx`](https://pipx.pypa.io/) instala aplicaciones Python en entornos
aislados y deja disponible el comando globalmente:

```bash
pipx install git+https://github.com/muraxbl/domainhunter.git
```

Si `pipx` no está instalado:

```bash
python3 -m pip install --user pipx
python3 -m pipx ensurepath
```

Después de `ensurepath`, abre una terminal nueva y ejecuta la instalación.

Para actualizar una instalación realizada desde GitHub:

```bash
pipx upgrade domainhunter
```

### Opción alternativa: entorno virtual y pip

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install git+https://github.com/muraxbl/domainhunter.git
```

## Instalación desde una carpeta descargada

Si ya has descargado y descomprimido el proyecto, abre una terminal dentro de
la carpeta que contiene `pyproject.toml` e instala esa copia local:

```bash
cd ruta/a/domainhunter
python3 -m pipx install .
```

En Windows:

```powershell
cd C:\ruta\a\domainhunter
py -m pipx install .
```

Si DomainHunter ya estaba instalado con `pipx` y quieres sustituirlo por los
archivos de esa carpeta:

```bash
python3 -m pipx install --force .
```

Para desarrollo, el modo editable refleja los cambios del código sin tener que
reinstalar después de cada modificación:

```bash
python3 -m pipx install --editable .
```

Tras la instalación estarán disponibles tanto `domainhunter` como
`domainhunter-gui`.

## Uso

### Pasar nombres directamente

Los nombres deben indicarse sin extensión:

```bash
domainhunter --names dominio1 dominio2 dominio3 --tlds com net org es io dev app
```

DomainHunter combina cada nombre con todos los TLD proporcionados. El ejemplo
anterior comprueba `dominio1.com`, `dominio1.net`, etc.

### Leer los nombres desde un archivo

El archivo debe contener un nombre sin extensión por línea:

```text
# Se permiten comentarios y líneas vacías
dominio1
dominio2
mi-proyecto
```

Ejecuta la consulta pasando la ruta del archivo:

```bash
domainhunter nombres.txt --tlds com net org es io dev app
```

El archivo y `--names` son alternativas: no se pueden utilizar a la vez.

### Consultar ayuda y versión

```bash
domainhunter --help
domainhunter --version
```

## Interpretación de la salida

```text
🔴 example.com  TAKEN   rdap          alta=1995-08-14 caduca=2026-08-13 registrador=...
🟢 ejemplo.dev  FREE    rdap          alta=-          caduca=-
🟡 ejemplo.io   UNKNOWN whois         alta=-          caduca=-
```

- `FREE` / círculo verde: la fuente informa que el dominio está disponible.
- `TAKEN` / círculo rojo: el dominio está registrado.
- `UNKNOWN` / círculo amarillo: no se pudo obtener una respuesta concluyente.
- `alta` y `caduca`: fechas publicadas por RDAP o WHOIS; `-` significa que la
  fuente no proporciona el dato.

Una respuesta `UNKNOWN` no debe interpretarse como dominio libre. Puede deberse
a límites de consultas, indisponibilidad temporal del registro o una respuesta
WHOIS que DomainHunter todavía no reconoce.

## Particularidades de `.es`

Dominios.es no publica actualmente un servicio RDAP para `.es`. Su WHOIS por
puerto 43 requiere autorización previa y la página pública de detalles protege
las consultas mediante CAPTCHA.

DomainHunter utiliza el buscador HTTPS público para determinar únicamente si el
dominio está disponible. Por ese motivo, las fechas de alta y caducidad de `.es`
se muestran como `-`.

## Aplicación de escritorio para Windows

Desde la versión `0.3.0`, DomainHunter incluye una interfaz gráfica construida
con [Tkinter](https://docs.python.org/3/library/tkinter.html). Permite:

- elegir un archivo de texto o pegar nombres directamente;
- seleccionar `.com`, `.net`, `.org`, `.es`, `.io`, `.dev` y `.app`;
- escribir extensiones adicionales;
- ejecutar las consultas sin bloquear la ventana;
- consultar disponibilidad, fuente, alta, caducidad, registrador y errores en
  una tabla.

### Descargar el ejecutable sin compilar

La opción más sencilla es abrir la [última versión publicada](https://github.com/muraxbl/domainhunter/releases/latest), descargar `DomainHunter-Windows-x64.zip`, descomprimirlo y ejecutar `DomainHunter.exe`. No requiere Python, pipx ni instalación.

### Ejecutar la GUI desde Python en Windows

La distribución oficial de Python para Windows incluye Tcl/Tk. Se puede
comprobar con `py -m tkinter`; debería abrir una pequeña ventana de prueba.
Después de clonar el repositorio:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install .
.venv\Scripts\domainhunter-gui.exe
```

### Generar `DomainHunter.exe` localmente

[PyInstaller](https://pyinstaller.org/en/stable/usage.html) no realiza
compilación cruzada: el ejecutable Windows debe construirse en Windows. El
repositorio incluye un script que instala la herramienta, genera un único
`.exe` sin consola y crea un ZIP con el ejecutable, el README y la licencia:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build-windows.ps1
```

Los resultados quedan en:

```text
dist/DomainHunter.exe
dist/DomainHunter-Windows.zip
```

### Generar el ejecutable en GitHub Actions

El workflow **Windows executable** permite compilar sin disponer de un equipo
Windows:

1. Abre la pestaña **Actions** del repositorio.
2. Selecciona **Windows executable**.
3. Pulsa **Run workflow**.
4. Al terminar, descarga el artefacto `DomainHunter-Windows-x64`.

Al publicar una etiqueta que empiece por `v`, por ejemplo `v0.3.3`, el workflow
**Publish release** construye Windows y ambas arquitecturas macOS, y adjunta los
tres ZIP a una Release permanente.

### Configurar un cliente WHOIS en Windows

La aplicación Windows incluye una pestaña **Configuración** que permite indicar
la ruta de un cliente `whois.exe` instalado por el usuario:

1. Abre **Configuración**.
2. Pulsa **Examinar…** y selecciona `whois.exe`.
3. Pulsa **Guardar**.

La ruta se conserva en `%APPDATA%\DomainHunter\config.json`. El ejecutable
seleccionado se usa para TLD sin RDAP antes del fallback integrado. El botón
**Usar automático** elimina la ruta configurada. Selecciona únicamente un
`whois.exe` obtenido de una fuente de confianza.

### Limitaciones del ejecutable

Windows no incluye el comando externo `whois`. DomainHunter usa RDAP como
fuente principal, mantiene la consulta HTTPS específica para `.es` y, solo
cuando falta `whois`, puede usar un fallback TCP limitado a servidores incluidos
expresamente en la aplicación. La versión `0.3.3` incluye `whois.nic.io` para
`.io`.

El fallback fija el puerto 43, un timeout y un límite de respuesta; no descubre
ni sigue servidores arbitrarios. Si la red bloquea el puerto 43 o no existe un
servidor permitido para el TLD, el resultado será `UNKNOWN` con el motivo, nunca
`FREE`.

El ejecutable no está firmado digitalmente. Windows SmartScreen podría mostrar
una advertencia al abrir una compilación descargada por primera vez.

## Aplicación standalone para macOS

La versión `0.3.3` produce dos aplicaciones nativas independientes:

- `DomainHunter-macOS-Apple-Silicon.zip` para equipos M1, M2, M3, M4 y posteriores;
- `DomainHunter-macOS-Intel.zip` para Mac con procesador Intel.

Ambas están disponibles en la [última versión publicada](https://github.com/muraxbl/domainhunter/releases/latest). Descomprime el archivo adecuado y abre `DomainHunter.app`; no requiere Python ni pipx.

Para compilarla localmente en el mismo Mac:

```bash
./scripts/build-macos.sh
```

El script detecta `arm64` o Intel, genera `dist/DomainHunter.app` y crea el ZIP correspondiente. PyInstaller no permite generar de forma fiable una aplicación macOS desde Windows o Linux.

Las aplicaciones automáticas llevan firma ad hoc, pero no están notarizadas con una cuenta Apple Developer. La primera vez puede ser necesario hacer clic derecho sobre `DomainHunter.app`, elegir **Abrir** y confirmar. La firma/notarización oficial puede añadirse más adelante si se dispone de certificados de Apple Developer.

## Redistribución

Los ZIP de Windows y macOS pueden redistribuirse. Conserva juntos el ejecutable o la aplicación, `LICENSE` y `THIRD_PARTY_NOTICES.md` para respetar la licencia MIT de DomainHunter y los avisos de los componentes incluidos.

## Desarrollo

Clona el repositorio e instala el paquete en modo editable con las herramientas
de pruebas:

```bash
git clone https://github.com/muraxbl/domainhunter.git
cd domainhunter
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest -q
```

El proyecto usa una estructura `src/`; los puntos de entrada son
`domainhunter.cli:main` para la CLI y `domainhunter.gui:main` para la GUI.

## Uso responsable

RDAP, WHOIS y el buscador de Dominios.es pueden aplicar límites de frecuencia.
Evita consultas agresivas, respeta las condiciones de cada registro y vuelve a
intentarlo más tarde cuando aparezcan errores temporales o límites de uso.

## Estado del proyecto

DomainHunter está en desarrollo activo. Los resultados dependen de la calidad y
disponibilidad de los servicios externos consultados.

## Licencia

DomainHunter se distribuye bajo la [licencia MIT](LICENSE). Puedes usarlo, copiarlo, modificarlo y redistribuirlo, siempre que conserves el aviso de copyright y la licencia.
