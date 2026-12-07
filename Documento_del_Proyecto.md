# GuardianClima ITBA — Documento del Proyecto

**Grupo:** Hemba · **Integrantes:** Ivan Serroels, Alfonso Laborde Postolov, Santino Echaniz, Malena Armagno y Maria Josefina Carosella

## 1. Introducción y objetivos

GuardianClima ITBA es una aplicación de consola desarrollada en Python 3 que permite a usuarios registrados consultar el clima actual de cualquier ciudad, guardar cada consulta en un historial global, analizar estadísticas de uso de todos los usuarios y recibir un consejo de vestimenta generado por inteligencia artificial.

Objetivos:

- Integrar en un mismo producto los contenidos de Programación, Ciberseguridad, Análisis de Datos, Inteligencia Artificial y Cloud Computing y Conectividad.
- Concientizar sobre qué es una contraseña segura, guiando al usuario hacia opciones más robustas cuando su intento no alcanza.
- Consumir servicios en la nube (OpenWeatherMap y Google Gemini) de forma robusta y con las credenciales protegidas.
- Generar un conjunto de datos propio (historial_global.csv) y transformarlo en información útil: estadísticas y gráficos.

## 2. Diseño y arquitectura

### 2.1 Estructura modular

El código está dividido en módulos con una única responsabilidad cada uno:

- **main.py**: punto de entrada; Menú de Acceso, Menú Principal y protección general contra errores.
- **config.py**: carga del archivo .env, rutas de archivos, encabezados de los CSV y datos del grupo.
- **consola.py**: interfaz de consola con la librería rich y diseño "Glaciar" (paleta de azules helados, logo grande, menús en tabla, panel del clima con termómetro, indicadores en tarjetas y mensajes con íconos) y entrada validada (opciones, textos vacíos, contraseñas ocultas). Si rich no está instalada, usa un formato de texto simple.
- **usuarios.py**: registro, inicio de sesión y validación de contraseñas (simulación).
- **clima.py**: conexión con la API de OpenWeatherMap y presentación de los datos.
- **historial.py**: escritura y lectura de historial_global.csv, historial personal y estadísticas globales.
- **ia.py**: construcción del prompt, conexión con Gemini y consejo de respaldo sin IA.
- **acerca.py**: contenido de la opción "Acerca de...".
- **excel_graficos.py** (extra): arma el Excel con una hoja de resumen (indicadores y los tres gráficos), las tablas de cada gráfico y el historial completo. Lo usa la opción 3.
- **generar_excel_graficos.py** (extra): genera el mismo Excel sin abrir la app, por ejemplo después de consolidar el CSV del grupo.
- **consolidar_historial.py** (extra): une los historiales de todos los integrantes en un único historial_global.csv, descartando filas dañadas y repetidas.
- **preparar_entrega.py** (extra): arma el .zip de entrega sin el archivo .env y verifica que ninguna clave real quede incluida.
- **Abrir GuardianClima.bat** (extra): Centro de control para Windows, con la misma paleta que la aplicación. Muestra si Python, las librerías y el .env están listos y permite abrir la app, generar el Excel, armar el zip de entrega sin claves, instalar librerías, leer el README y configurar las claves.

### 2.2 Flujo de menús

```
MENÚ DE ACCESO
  1. Iniciar sesión  -----------+  (3 intentos, se puede volver)
  2. Registrar nuevo usuario ---+  (auto-login)
  3. Salir                      |
                                v
                         MENÚ PRINCIPAL
                           1. Consultar clima y guardar
                           2. Mi historial por ciudad
                           3. Estadísticas globales
                           4. Consejo IA
                           5. Acerca de...
                           6. Cerrar sesión --> MENÚ DE ACCESO
```

### 2.3 Flujo de datos

```
Usuario --ciudad--> clima.py --HTTP GET--> OpenWeatherMap (nube)
                       |  <---- JSON ------
                       v
             historial_global.csv  (una fila por consulta)
                |            |              |
                v            v              v
         Historial      Estadísticas    Excel (3 gráficos)
          personal        globales
                |
                v
       ia.py --HTTP POST (prompt)--> Gemini (nube) --> consejo
```

### 2.4 Decisiones de diseño

- **CSV con el módulo csv**: se usa csv.writer / DictReader en lugar de escribir texto a mano, para que comas o comillas dentro de los datos no rompan el archivo. Los archivos se crean automáticamente con su encabezado si no existen.
- **Fecha y hora en formato AAAA-MM-DD HH:MM:SS**: se ordena correctamente como texto y Excel la reconoce.
- **Ciudad normalizada por la API**: se guarda el nombre que devuelve OpenWeatherMap ("Córdoba") y no lo que escribió el usuario ("cordoba"), para que las estadísticas no cuenten la misma ciudad dos veces. Las búsquedas ignoran mayúsculas y tildes.
- **Condicion_Clima**: se guarda la descripción textual de la API, en minúsculas, para que sea consistente entre consultas.
- **Funciones que devuelven (resultado, error)**: los módulos de clima e IA no imprimen ni lanzan excepciones; devuelven el error como mensaje y main.py decide cómo mostrarlo. Esto separa la lógica de la interfaz.
- **Doble vía para Gemini**: si el SDK google-genai está instalado se usa; si no, se llama a la API REST con requests. La app no depende de un paquete extra para funcionar.
- **Modelo configurable con respaldo**: el nombre del modelo de Gemini se lee de .env (por defecto el alias gemini-flash-latest). Si ese modelo está saturado (503), no existe (404) o tarda demasiado, la app prueba automáticamente con gemini-flash-lite-latest. Ante cuota agotada (429) o key inválida no reintenta, porque son errores de la cuenta.
- **Diseño centralizado**: toda la presentación pasa por consola.py, así que cambiar colores o anchos ahí cambia toda la app, sin tocar la lógica de los demás módulos.
- **Red de seguridad**: cada opción del menú corre dentro de ejecutar_seguro(), que atrapa cualquier error inesperado y vuelve al menú.

## 3. Integración de las áreas

- **Programación**: modularidad, funciones con responsabilidades claras, estructuras de datos (listas, diccionarios, Counter), manejo de excepciones y archivos, y una interfaz de consola clara y amigable.
- **Ciberseguridad**: función propia de validación de contraseñas con 8 criterios (longitud mínima 8, mayúscula, minúscula, número, carácter especial, sin espacios, no contener el usuario, no ser una contraseña común); mensajes que indican la regla incumplida y cómo mejorarla; generador de contraseñas con el módulo secrets; contraseña oculta con getpass; límite de intentos de login; mensajes que no revelan si existe el usuario; API keys fuera del código (.env + .gitignore). Se advierte que guardar contraseñas en texto plano es inseguro y que la técnica real es el hashing con sal (bcrypt, scrypt, Argon2, PBKDF2).
- **Análisis de Datos**: generación de un dataset propio, limpieza (se descartan filas dañadas), agregaciones (conteos, promedios, máximos y mínimos, porcentajes) y visualización en Excel con tres gráficos.
- **Inteligencia Artificial**: ingeniería de prompts (rol, contexto con todos los datos del clima, formato de salida acotado y restricciones) y consumo de un modelo generativo con manejo de errores de cuota (429), modelo inexistente (404) y conexión.
- **Cloud Computing y Conectividad**: consumo de dos APIs REST en la nube por HTTPS, parámetros de consulta, respuestas JSON, códigos de estado HTTP y timeouts.

## 4. Guía de usuario

1. Copiar .env.example como .env y completar OPENWEATHER_API_KEY y GEMINI_API_KEY.
2. En Windows, hacer doble clic en "Abrir GuardianClima.bat" y elegir la opción 1 del Centro de control (instala las librerías la primera vez y abre la app; la opción 7 ayuda a cargar las claves). En otro sistema: `pip install -r requirements.txt` y luego `python main.py`.
3. En el Menú de Acceso, elegir 2 para registrarse. Si la contraseña es débil, la app indica qué reglas no cumple y cómo mejorarla; escribiendo "sugerir" genera una contraseña fuerte. Tras el registro se ingresa automáticamente.
4. En el Menú Principal:
   - **1**: escribir una ciudad (por ejemplo "Buenos Aires" o "Rosario, AR"). Se muestran los datos y se guarda la consulta.
   - **2**: elegir una ciudad para ver el historial propio, ordenado por fecha y hora.
   - **3**: ver las estadísticas globales y, opcionalmente, generar el Excel con los tres gráficos (se abre solo) o exportar una copia del CSV para Excel en español.
   - **4**: elegir la última consulta, una del historial o una nueva, y leer el consejo de la IA.
   - **5**: leer la descripción de la app y su funcionamiento.
   - **6**: cerrar sesión y volver al Menú de Acceso.
5. Para el Excel definitivo con los datos de todo el grupo: ejecutar `python consolidar_historial.py historial_de_cada_integrante.csv ...` para unir los historiales en historial_global.csv y luego `python generar_excel_graficos.py`, que crea graficos_guardianclima.xlsx.
6. Para entregar: opción 3 del Centro de control (o `python preparar_entrega.py`), que arma el .zip sin las claves.

## 5. Desafíos y soluciones

- **Activación de la key de OpenWeatherMap**: las keys nuevas dan error 401 durante un tiempo. Se agregó un mensaje específico para ese caso en lugar de un error genérico.
- **Cambios en los modelos de IA**: los nombres de modelos gratuitos cambian y un nombre viejo da error 404. Se hizo el modelo configurable desde .env y se usa un alias que apunta al Flash vigente.
- **Servicio de IA saturado (503)**: en las pruebas reales el modelo Flash principal respondía 503 en algunos momentos. Se agregó un modelo de respaldo que la app prueba automáticamente, y así el consejo llega igual.
- **El CSV no muestra gráficos**: al abrir historial_global.csv en Excel solo se ven datos, porque un CSV es texto. Se agregó la generación del Excel con gráficos nativos directamente desde la opción 3.
- **Unir los datos del grupo**: cada integrante genera su propio CSV y copiar filas a mano es propenso a errores (encabezados repetidos, filas duplicadas). Se creó consolidar_historial.py, que los une validando cada fila.
- **No entregar las claves**: al comprimir la carpeta es fácil incluir el .env por error. Se creó preparar_entrega.py, que arma el zip sin ese archivo y verifica que ninguna clave quede en los demás.
- **Cuota gratuita de la IA (429)**: se captura el error, se explica al usuario qué hacer y se muestra un consejo básico por reglas locales, para que la opción siga siendo útil.
- **Ciudades escritas de distintas formas**: "cordoba", "Córdoba" y "CORDOBA" se contaban como ciudades distintas. Se guarda el nombre oficial de la API y se normalizan tildes y mayúsculas al buscar.
- **Números importados como texto en Excel**: Excel en español espera coma decimal y punto y coma. Se agregó la exportación con ese formato y un script que arma el Excel con los tipos de datos correctos.
- **Tildes en Windows**: se fuerza UTF-8 en la consola y el CSV se crea con BOM para que Excel muestre bien los acentos.
- **Consolidar los datos del grupo**: cada integrante generó su propio CSV; se unieron las filas en un único historial_global.csv para la entrega.

## 6. Conclusiones y aprendizajes

El proyecto nos permitió ver cómo se combinan en una aplicación real temas que vimos por separado. Aprendimos que una contraseña segura depende de varios factores a la vez y que la experiencia de usuario importa: explicar por qué se rechaza una contraseña y cómo mejorarla es más efectivo que solo rechazarla. También entendimos por qué las contraseñas nunca deben guardarse en texto plano y cómo funciona el hashing.

Consumir APIs en la nube nos mostró que los servicios externos pueden fallar por muchos motivos (claves, cuotas, red, cambios de versión), y que una aplicación robusta tiene que anticiparlos y seguir funcionando. Por último, generar nuestro propio conjunto de datos y convertirlo en estadísticas y gráficos nos mostró el recorrido completo del dato: desde la consulta hasta la visualización.
