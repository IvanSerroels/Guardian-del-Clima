
# GuardianClima ITBA

Aplicación de consola en Python para consultar el clima, guardar un historial global de consultas, ver estadísticas de uso y recibir consejos de vestimenta generados con IA.

**Grupo:** Hemba

**Integrantes:** Ivan Serroels, Alfonso Laborde Postolov, Santino Echaniz, Malena Armagno y Maria Josefina Carosella

![Vista de la consola de GuardianClima ITBA (diseño Glaciar)](docs/captura_consola_glaciar.png)

**Áreas integradas en el proyecto**

| Área | Dónde se ve |
|---|---|
| Programación | Código modular en funciones y módulos (`main`, `usuarios`, `clima`, `historial`, `ia`, `consola`), manejo de excepciones y validación de toda entrada. |
| Ciberseguridad | Validación de contraseñas con 8 criterios y sugerencias, contraseña oculta al escribir, límite de intentos, mensaje de login que no revela qué dato falló, advertencia sobre texto plano y explicación del *hashing*, API keys fuera del código (`.env`). |
| Análisis de Datos | `historial_global.csv` generado por código, limpieza de filas dañadas, estadísticas (conteos, promedios, extremos, porcentajes) y Excel con los 3 gráficos. |
| Inteligencia Artificial | Consejo de vestimenta con Google Gemini a partir de un prompt diseñado con los datos del clima, con manejo de cuota, modelos de respaldo y consejo local si la IA falla. |
| Cloud Computing y Conectividad | Consumo de dos APIs REST en la nube (OpenWeatherMap y Gemini) por HTTP con `requests`, con timeouts y manejo de códigos de error (401, 404, 429, 5xx). |

---

## 1. Requisitos

- **Python 3.10 o superior** (probado con **Python 3.14**).
- Conexión a internet.
- Una API key gratuita de **OpenWeatherMap** y una de **Google Gemini** (ver sección 3).

Librerías (todas se instalan con `pip`):

| Librería | Para qué se usa | ¿Obligatoria? |
|---|---|---|
| `requests` | Peticiones HTTP a OpenWeatherMap y a Gemini | Sí |
| `python-dotenv` | Leer las API keys del archivo `.env` | Recomendada (si falta, la app trae un lector propio) |
| `rich` | Interfaz de consola con colores, recuadros, tablas e íconos | Recomendada (si falta, la app usa un formato de texto simple) |
| `openpyxl` | Generar el Excel con los gráficos (opción 3) | Solo para el Excel |
| `google-genai` | SDK oficial de Gemini | No: si no está, la app llama a la API REST con `requests` |

`csv`, `getpass`, `secrets`, `collections`, `datetime` y `unicodedata` vienen con Python.

## 2. Instalación del entorno

Abrí una terminal (PowerShell, CMD, o la terminal de VS Code / PyCharm) **dentro de la carpeta del proyecto**:

```powershell
# 1. (Recomendado) crear un entorno virtual
python -m venv .venv

# 2. Activarlo
#    Windows:
.venv\Scripts\activate
#    macOS / Linux:
source .venv/bin/activate

# 3. Instalar las dependencias
pip install -r requirements.txt
```

> En Windows, si `python` no se reconoce, probá con `py` (por ejemplo `py -m venv .venv`).
> Si PowerShell no deja activar el entorno, ejecutá una vez: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

## 3. Configuración de las API keys (archivo `.env`)

Las keys **nunca** están escritas en el código: se leen de un archivo `.env` local que **no se entrega** (está en `.gitignore`).

1. Copiá `.env.example` y renombrá la copia a `.env`.
2. Completá tus claves:

```
OPENWEATHER_API_KEY=tu_clave_real
GEMINI_API_KEY=tu_clave_real
GEMINI_MODEL=
```

| Variable | Dónde conseguirla |
|---|---|
| `OPENWEATHER_API_KEY` | Registrate en <https://openweathermap.org/> → menú de tu perfil → **API keys**. *Una key nueva puede tardar hasta ~2 horas en activarse (mientras tanto da error 401).* |
| `GEMINI_API_KEY` | <https://aistudio.google.com/> → **Get API key** (necesitás una cuenta de Google). Capa gratuita. |
| `GEMINI_MODEL` *(opcional)* | Si queda vacío se usa `gemini-flash-latest`, un alias que Google mantiene apuntando al modelo Flash gratuito vigente. Si querés fijar un modelo, verificá el nombre en <https://ai.google.dev/gemini-api/docs/models>. |

**API de IA utilizada:** Google Gemini (capa gratuita). Si el SDK `google-genai` está instalado se usa; si no, la app usa la API REST de Gemini con `requests`.

## 4. Ejecutar la aplicación

**Opción rápida (Windows): Centro de control.** Doble clic en **`Abrir GuardianClima.bat`**. Se abre un menú previo a la app, con los mismos colores, que muestra si Python, las librerías y el `.env` están listos y ofrece:

| Opción | Qué hace |
|---|---|
| **1** | Abrir la aplicación (si faltan librerías las instala; si falta el `.env` ofrece crearlo) |
| **2** | Generar el Excel con los 3 gráficos a partir de `historial_global.csv` y abrirlo |
| **3** | Preparar el zip de entrega **sin** las claves (ver sección 8) |
| **4** | Abrir la carpeta del proyecto |
| **5** | Instalar / actualizar las librerías |
| **6** | Leer este README |
| **7** | Configurar las claves: crea el `.env` desde `.env.example` y lo abre en el Bloc de notas |
| **0** | Salir |

> **Si recibiste el proyecto en un .zip:** primero hacé clic derecho sobre el zip → **Extraer todo…**, y abrí el `.bat` desde la carpeta extraída (desde adentro del zip no funciona, y el `.bat` lo avisa). Después copiá `.env.example` como `.env` y cargá tus claves.

**Desde una terminal**, con el entorno activado y el `.env` configurado:

```powershell
python main.py
```

Si faltan keys, la app avisa al iniciar pero igual arranca (sin clima no se puede consultar; sin Gemini el consejo usa un modo básico).

### Flujo de menús

```
MENÚ DE ACCESO
├── 1. Iniciar sesión ──────────────┐   (hasta 3 intentos; se puede volver)
├── 2. Registrar nuevo usuario ─────┤   (auto-login al registrarse)
└── 3. Salir                        │
                                    ▼
                          MENÚ PRINCIPAL
                          ├── 1. Consultar clima actual y guardar en historial global
                          ├── 2. Ver mi historial personal por ciudad
                          ├── 3. Estadísticas globales y exportar historial
                          ├── 4. Consejo IA: ¿Cómo me visto hoy?
                          ├── 5. Acerca de...
                          └── 6. Cerrar sesión ──► vuelve al MENÚ DE ACCESO
```

**Menú de Acceso**

1. **Iniciar sesión:** usuario y contraseña (la contraseña no se ve al escribirla). Se verifica contra `usuarios_simulados.csv`.
2. **Registrar nuevo usuario:** el nombre debe ser único (3 a 20 caracteres: letras, números, `.`, `-`, `_`). La contraseña debe cumplir **todos** estos criterios:
   - al menos 8 caracteres y sin espacios;
   - al menos una mayúscula, una minúscula, un número y un carácter especial;
   - no contener el nombre de usuario;
   - no ser una contraseña común (`123456`, `password`, `qwerty`...).

   Si no cumple, la app lista **qué reglas fallaron** y **cómo mejorarla**. Escribiendo `sugerir` la app genera una contraseña fuerte con el módulo `secrets`. Se pide repetirla y se muestra un medidor de fortaleza. Escribí `cancelar` para volver.
3. **Salir.**

**Menú Principal**

1. **Consultar clima:** escribí la ciudad (podés agregar el país: `Rosario, AR`). Muestra condición, temperatura, sensación térmica, mín/máx, humedad, viento (km/h), presión y nubosidad, y guarda la consulta en `historial_global.csv`.
2. **Mi historial por ciudad:** muestra las ciudades que consultaste, pedís una y ves tus consultas ordenadas por fecha y hora, con promedio, mínima y máxima. No distingue mayúsculas ni tildes (`cordoba` = `Córdoba`).
3. **Estadísticas globales:** sobre los datos de **todos** los usuarios: total de consultas, ciudad más consultada (contempla empates), temperatura promedio, máxima y mínima, consultas por ciudad y porcentaje por condición climática. Confirma que `historial_global.csv` está actualizado y permite exportar el historial completo a un **Excel con los 3 gráficos** (ver sección 6) y a una copia CSV para Excel en español.
4. **Consejo IA:** elegís la última consulta, una de tu historial o una nueva, y Gemini devuelve un consejo breve de vestimenta. **Si la IA falla** (sin key, cuota 429, modelo 404, sin conexión) se muestra *"No se pudo generar el consejo con IA en este momento"*, el detalle del error y un consejo básico por reglas locales; la app sigue funcionando.
5. **Acerca de...:** descripción de la app, uso de cada opción, funcionamiento interno, advertencia sobre las contraseñas en texto plano y el hashing, y los integrantes.
6. **Cerrar sesión:** vuelve al Menú de Acceso.

## 5. Archivos de datos

Los genera la app automáticamente la primera vez (no se editan a mano):

- `usuarios_simulados.csv` → `username,password_simulada`
- `historial_global.csv` → `NombreDeUsuario,Ciudad,Fecha_Hora,Temperatura_C,Condicion_Clima,Humedad_Porcentaje,Viento_kmh`

`Condicion_Clima` guarda la descripción textual que devuelve OpenWeatherMap (`cielo claro`, `nubes dispersas`, `lluvia ligera`...). `Fecha_Hora` usa el formato `AAAA-MM-DD HH:MM:SS`.

> ⚠️ **Simulación educativa:** las contraseñas se guardan en texto plano solo para simplificar el ejercicio. Esto **no es seguro**. En un sistema real se guarda un *hash* con sal (bcrypt, scrypt, Argon2 o PBKDF2), nunca la contraseña.

## 6. Gráficos (Excel)

Los 3 gráficos se arman a partir de `historial_global.csv`:

- **Barras:** número de consultas por ciudad.
- **Líneas:** evolución de la temperatura de una ciudad en el tiempo.
- **Torta:** distribución porcentual de las condiciones climáticas.

**Desde la app (extra):** en el Menú Principal, opción **3 → "¿Generar el Excel con los 3 gráficos y abrirlo?" → s**. Elegís la ciudad del gráfico de líneas (Enter = la más consultada) y la app crea `graficos_guardianclima.xlsx` en la carpeta del proyecto y lo abre. El libro tiene:

- **Resumen:** indicadores (total de consultas, ciudad más consultada, temperatura promedio, usuarios) y los 3 gráficos nativos de Excel.
- **Tablas:** las tablas que alimentan cada gráfico.
- **Datos:** el historial completo como tabla de Excel con filtros.

Si el archivo ya está abierto en Excel, se guarda una copia con la fecha en el nombre.

**Sin abrir la app** (por ejemplo, después de consolidar el CSV del grupo):

```powershell
python generar_excel_graficos.py
```

Para elegir la ciudad del gráfico de líneas: `python generar_excel_graficos.py "Buenos Aires"`.

> Abrir `historial_global.csv` directamente en Excel muestra solo los datos: un CSV es texto y no puede guardar gráficos ni formato.

**Opción manual:** en Excel, *Datos → Obtener datos → Desde texto/CSV*, elegí `historial_global.csv`, origen **UTF-8**, delimitador **coma**, y verificá que `Temperatura_C` quede como número (si tu Excel usa coma decimal, cambiá la configuración regional en la importación a "Inglés (Estados Unidos)"). También podés usar la copia `historial_para_excel_*.csv` que exporta la opción 3 (separador `;` y coma decimal).

**Consolidar el CSV del grupo:** cada integrante genera su propio `historial_global.csv`. Para la entrega, cada uno le pasa su archivo (renombrado, por ejemplo `historial_ana.csv`) a quien arma la entrega, que ejecuta:

```powershell
python consolidar_historial.py historial_ana.csv historial_juan.csv
python generar_excel_graficos.py
```

`consolidar_historial.py` agrega esas filas al `historial_global.csv` de la carpeta, descarta las dañadas y las repetidas, ordena por fecha y guarda antes una copia de respaldo. Para que los gráficos luzcan bien conviene tener varias ciudades, varias consultas de una misma ciudad en distintos días y horarios (para la línea) y climas variados (para la torta).

## 7. Estructura del proyecto

```
GuardianClima/
├── main.py                   # Punto de entrada: Menú de Acceso y Menú Principal
├── config.py                 # Carga de .env, rutas, constantes y datos del grupo
├── consola.py                # Interfaz de consola (diseño con rich) y entrada validada
├── usuarios.py               # Registro, login y validación de contraseñas
├── clima.py                  # Conexión con OpenWeatherMap
├── historial.py              # historial_global.csv, historial personal y estadísticas
├── ia.py                     # Consejo de vestimenta con Gemini (+ respaldo local)
├── acerca.py                 # Texto de "Acerca de..."
├── excel_graficos.py         # (Extra) Arma el Excel con resumen y los 3 gráficos
├── generar_excel_graficos.py # (Extra) Genera el Excel sin abrir la app
├── consolidar_historial.py   # (Extra) Une los historiales de los integrantes en uno
├── Abrir GuardianClima.bat   # (Extra) Centro de control: app, Excel, zip de entrega, claves
├── preparar_entrega.py       # (Extra) Arma el .zip de entrega sin el .env
├── docs/                     # Documento del Proyecto (PDF y fuente .md)
├── requirements.txt
├── .env.example              # Plantilla de keys (el .env real NO se entrega)
├── .gitignore
├── usuarios_simulados.csv    # Generado por la app
└── historial_global.csv      # Generado por la app
```

## 8. Preparar la entrega

Desde el Centro de control: **`Abrir GuardianClima.bat` → opción 3**. O desde una terminal en la carpeta del proyecto:

```powershell
python preparar_entrega.py
```

> ⚠️ No comprimas la carpeta a mano (clic derecho → Comprimir): ese zip incluiría el `.env` con tus claves reales.

Crea `GuardianClima_entrega.zip` en la carpeta de arriba del proyecto con todo **excepto** el `.env` (las claves reales), `__pycache__` y las copias temporales. Antes de cerrar el zip verifica que ninguna clave real aparezca en los archivos incluidos. Quien corrija usa sus propias claves copiando `.env.example` como `.env`.

## 9. Manejo de errores

La app nunca se cierra de golpe: cada opción se ejecuta dentro de un bloque de protección. Se contemplan: API key faltante, inválida o sin activar (401), ciudad no encontrada (404), límite de consultas (429), servidor caído (5xx), sin internet, demora excesiva (timeout), respuesta inesperada, archivos CSV inexistentes (se crean) o con filas dañadas (se ignoran), entrada vacía u opción inválida, `Ctrl+C` dentro de una opción (vuelve al menú) y cualquier error de la IA.

## 10. Funciones extra

- Interfaz de consola con diseño **"Glaciar"** (librería `rich`, paleta de azules helados y blanco): barra de estado con fecha y hora, logo grande "GUARDIAN CLIMA" en degradé, títulos con línea en degradé, menús en forma de tabla (número, opción y descripción), panel del clima con la temperatura destacada, ícono según la condición y un termómetro de frío a calor, estadísticas en tarjetas de indicadores, tablas con filas alternadas, gráficos de barras en la consola y mensajes con íconos (✔ éxito, ▲ aviso, ✖ error). Todo el diseño está centralizado en `consola.py` (paleta y ancho en las constantes del principio del archivo). El lanzador `.bat` y el Excel usan la misma paleta.
- Script `consolidar_historial.py` que une los historiales de todos los integrantes en un único `historial_global.csv` (valida filas, quita repetidas, ordena por fecha y deja un respaldo).
- Script `preparar_entrega.py` que arma el zip de entrega sin las claves y verifica que no se filtre ninguna.
- Generador de contraseñas seguras (`sugerir`) con el módulo `secrets`.
- Medidor de fortaleza de contraseña y confirmación de la contraseña.
- Contraseña oculta al escribir (`getpass`) y límite de 3 intentos de login.
- Lista de contraseñas comunes prohibidas y prohibición de usar el usuario dentro de la contraseña.
- Búsqueda de ciudades sin distinguir mayúsculas ni tildes.
- Promedio, mínima y máxima en el historial personal; extremos, conteos y porcentajes en las estadísticas.
- Exportación del historial a CSV para Excel en español.
- Consejo básico por reglas locales cuando la IA no está disponible.
- Generación del Excel con los 3 gráficos desde la opción 3 (hoja de resumen con indicadores, tablas y datos con filtros), o con el script `generar_excel_graficos.py`.
- Centro de control `Abrir GuardianClima.bat`: menú previo a la app con la misma estética, que muestra el estado de Python, librerías y claves, y permite abrir la app, generar el Excel, armar el zip de entrega sin claves, instalar librerías, leer el README y configurar el `.env`. Detecta si se abrió desde adentro del zip y explica cómo extraerlo.
- Modelo de Gemini configurable desde `.env`, con modelos de respaldo automáticos (`gemini-flash-latest`, `gemini-flash-lite-latest`) si el elegido está saturado (503), no existe (404) o tarda demasiado. Ante cuota agotada (429) o key inválida no se reintenta, porque son errores de la cuenta.
