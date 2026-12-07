"""
acerca.py - Texto de la opción "Acerca de..." (Opción 5 del Menú Principal).
"""

import config
import consola

SECCIONES = [
    ("¿QUÉ ES GUARDIANCLIMA ITBA?", """
GuardianClima ITBA es una aplicación de consola en Python que permite consultar
el clima actual de cualquier ciudad, guardar cada consulta en un historial
global compartido, ver estadísticas de uso y recibir un consejo de vestimenta
generado por inteligencia artificial. Integra Programación, Ciberseguridad,
Análisis de Datos, Inteligencia Artificial y Cloud Computing/Conectividad.
"""),
    ("CÓMO SE USA - MENÚ DE ACCESO", """
1. Iniciar sesión: ingresás usuario y contraseña. Si son correctos pasás al
   Menú Principal; si no, podés reintentar (hasta 3 veces) o volver.
2. Registrar nuevo usuario: elegís un nombre que no exista y una contraseña
   que cumpla los criterios de seguridad. Si no los cumple, la app te dice
   exactamente qué regla falló y cómo mejorarla. Escribiendo 'sugerir' la app
   te genera una contraseña fuerte. Al registrarte entrás directo (auto-login).
3. Salir: cierra la aplicación.
"""),
    ("CÓMO SE USA - MENÚ PRINCIPAL", """
1. Consultar clima: escribís una ciudad (podés agregar el país, ej.
   'Rosario, AR') y ves temperatura, sensación térmica, humedad, viento, etc.
   La consulta se guarda automáticamente en historial_global.csv.
2. Mi historial por ciudad: ves tus consultas de una ciudad, ordenadas por
   fecha y hora, con promedio, mínima y máxima.
3. Estadísticas globales: ciudad más consultada, total de consultas y
   temperatura promedio de TODOS los usuarios, más el resumen que alimenta los
   gráficos. Permite exportar el historial completo a un Excel con los 3
   gráficos (barras, líneas y torta), que se abre automáticamente, y también
   a una copia CSV lista para Excel en español.
4. Consejo IA: elegís la última consulta, una del historial o una nueva, y
   la IA te sugiere cómo vestirte.
5. Acerca de...: esta pantalla.
6. Cerrar sesión: volvés al Menú de Acceso.
"""),
    ("CÓMO FUNCIONA - USUARIOS Y CONTRASEÑAS (CIBERSEGURIDAD)", """
Los usuarios se guardan en usuarios_simulados.csv (username,password_simulada).
La contraseña se valida con una función propia que exige: 8+ caracteres,
mayúscula, minúscula, número, símbolo, sin espacios, que no contenga el
usuario y que no sea una contraseña común. La contraseña se escribe sin
mostrarse en pantalla (getpass) y se pide dos veces para evitar errores.

ADVERTENCIA: guardar contraseñas en TEXTO PLANO, como hace esta simulación,
es INSEGURO: cualquiera que lea el archivo las ve. Es solo con fines
educativos. La técnica segura real es el HASHING: se guarda únicamente un
hash con 'sal' (salt) aleatoria calculado con un algoritmo lento pensado para
contraseñas (bcrypt, scrypt, Argon2 o PBKDF2). Un hash no se puede 'revertir';
al iniciar sesión se calcula el hash de lo ingresado y se compara. Además se
suman límites de intentos, autenticación en dos pasos (2FA) y conexiones
cifradas (HTTPS).
"""),
    ("CÓMO FUNCIONA - CLIMA E HISTORIAL (CLOUD Y CONECTIVIDAD)", """
La app hace una petición HTTP GET a la API de OpenWeatherMap (un servicio en
la nube) con la librería requests, pidiendo unidades métricas y textos en
español. La respuesta llega en formato JSON; de ahí se extraen los datos y el
viento se convierte de m/s a km/h. Se contemplan los errores típicos: key
inválida o no activada (401), ciudad inexistente (404), límite de uso (429),
sin internet o demora excesiva. Cada consulta exitosa se agrega como una fila
en historial_global.csv: NombreDeUsuario, Ciudad, Fecha_Hora, Temperatura_C,
Condicion_Clima (la descripción que devuelve la API), Humedad_Porcentaje y
Viento_kmh. Las API keys se leen del archivo .env, nunca están en el código.
"""),
    ("CÓMO FUNCIONA - ESTADÍSTICAS Y GRÁFICOS (ANÁLISIS DE DATOS)", """
La opción 3 lee historial_global.csv, descarta filas dañadas y calcula con
Python (collections.Counter) la ciudad más consultada (contemplando empates),
el total de consultas, la temperatura promedio, extremos y los conteos por
ciudad y por condición. Ese mismo CSV es la fuente de los 3 gráficos que se
arman en Excel: barras (consultas por ciudad), líneas (temperatura de una
ciudad en el tiempo) y torta (distribución de condiciones climáticas). La app
puede generar ese Excel (con la librería openpyxl) con una hoja de resumen,
las tablas de cada gráfico y el historial completo con filtros.
"""),
    ("CÓMO FUNCIONA - CONSEJO CON IA (INTELIGENCIA ARTIFICIAL)", """
Se arma un prompt con un rol (asesor de vestimenta), todos los datos del
clima y un formato de salida acotado (máximo 5 viñetas), y se envía a la API
de Google Gemini (capa gratuita). Si la IA falla (sin key, cuota agotada,
modelo no disponible, sin conexión) la app lo informa con un mensaje claro,
muestra un consejo básico calculado por reglas locales (sin IA) y sigue
funcionando con normalidad.
"""),
]


def mostrar_acerca_de():
    consola.titulo("ACERCA DE GUARDIANCLIMA ITBA")
    for nombre, texto in SECCIONES:
        consola.subtitulo(nombre)
        for linea in texto.strip("\n").splitlines():
            print(f"  {linea}")
    consola.subtitulo("EQUIPO DE DESARROLLO")
    consola.info(f"Grupo: {config.NOMBRE_GRUPO}")
    for nombre in config.DESARROLLADORES:
        consola.info(f"- {nombre}")
