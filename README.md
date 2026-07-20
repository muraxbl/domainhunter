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
- No necesita dependencias Python de terceros durante la ejecución.
- Incluye soporte específico para la disponibilidad de dominios `.es` sin usar
  el WHOIS autorizado del puerto 43.

## Requisitos

- Python 3.11 o posterior.
- Acceso a Internet para las consultas RDAP y HTTPS.
- El programa `whois` del sistema para TLD que no ofrecen RDAP.

En Debian o Ubuntu se puede instalar WHOIS con:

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

La versión `0.2.0` incluye únicamente el CLI. El mismo núcleo puede utilizarse
en una GUI pequeña con Tkinter y distribuirse como `.exe` mediante PyInstaller.
Ese ejecutable debe generarse en Windows.

Antes de publicar una versión Windows autocontenida habrá que reemplazar o
empaquetar el comando externo `whois`, que Windows no instala de serie. Los TLD
consultados por RDAP y la comprobación HTTPS de `.es` no tienen esa dependencia.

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

El proyecto usa una estructura `src/`; el punto de entrada del ejecutable es
`domainhunter.cli:main`.

## Uso responsable

RDAP, WHOIS y el buscador de Dominios.es pueden aplicar límites de frecuencia.
Evita consultas agresivas, respeta las condiciones de cada registro y vuelve a
intentarlo más tarde cuando aparezcan errores temporales o límites de uso.

## Estado del proyecto

DomainHunter está en desarrollo activo. Los resultados dependen de la calidad y
disponibilidad de los servicios externos consultados.

## Licencia

DomainHunter se distribuye bajo la [licencia MIT](LICENSE). Puedes usarlo, copiarlo, modificarlo y redistribuirlo, siempre que conserves el aviso de copyright y la licencia.
