"""
Configuración centralizada del bot The Real Seb
Modifica estos valores para personalizar el comportamiento del bot
"""

# === VERSIÓN ===
VERSION = "1.0.0"
GITHUB_REPO = "AndresVRamos/TheRealSeb"

# === BOT ===
# Prefijo para comandos de texto (ej: .play, !play)
BOT_PREFIX = "."

# === TIMEOUTS ===
# Tiempo en segundos antes de desconectarse si el bot está solo en el canal de voz
ALONE_TIMEOUT_SECONDS = 60

# Timeout para conexión a canal de voz (segundos)
VOICE_CONNECT_TIMEOUT = 60.0

# Timeout de las vistas interactivas (segundos)
QUEUE_VIEW_TIMEOUT = 180
MUSIC_CONTROLS_TIMEOUT = 180
SEARCH_VIEW_TIMEOUT = 60

# === QUEUE ===
# Cantidad de canciones por página en el comando .queue
QUEUE_ITEMS_PER_PAGE = 25

# === REPRODUCTOR ===
# Volumen de reproducción (0.0 a 1.0) - Solo se usa si LOUDNORM_ENABLED = False
PLAYBACK_VOLUME = 0.375

# Normalización de volumen EBU R128 (todas las canciones suenan al mismo nivel)
LOUDNORM_ENABLED = True
LOUDNORM_TARGET = -14  # LUFS objetivo (-14 es estándar streaming)
LOUDNORM_TP = -1       # True Peak máximo (evita clipping)
LOUDNORM_LRA = 11      # Rango de loudness

# Intervalo de actualización del embed nowplaying (segundos)
NOWPLAYING_UPDATE_INTERVAL = 15

# Delay de estabilización después de seek (segundos)
SEEK_STABILIZATION_DELAY = 0.5

# Protección contra canciones que se cortan al instante (FFmpeg falla)
# Si una canción termina antes de estos segundos, se considera fallida
# y no se registra en las estadísticas
MIN_PLAYBACK_SECONDS = 3
# Fallos seguidos permitidos antes de detener la reproducción y avisar
MAX_CONSECUTIVE_PLAYBACK_FAILURES = 3

# Longitud de la barra de progreso (cantidad de caracteres)
PROGRESS_BAR_LENGTH = 15

# Caracteres de la barra de progreso
PROGRESS_BAR_FILLED = "■"
PROGRESS_BAR_EMPTY = "─"

# === BÚSQUEDA ===
# Cantidad de resultados en el comando .search
SEARCH_MAX_RESULTS = 5

# Sufijo para búsquedas en YouTube (evita videos musicales, obtiene audio limpio)
# Dejar vacío "" para desactivar
SEARCH_SUFFIX = "audio"

# === ESTADÍSTICAS ===
# Ruta de la base de datos SQLite para estadísticas
STATS_DATABASE_PATH = "data/stats.db"

# Cantidad de canciones en el comando .topsongs
TOP_SONGS_LIMIT = 10

# Cantidad de usuarios en el comando .topusers
TOP_USERS_LIMIT = 5

# Cantidad de canciones top del usuario en .stats y .mystats
USER_TOP_SONGS_LIMIT = 5

# Cantidad de canciones en el historial (.history)
HISTORY_LIMIT = 10

# === WRAPPED ===
# Habilitar o deshabilitar el módulo Wrapped (comandos .wrapped, .ws, etc.)
# Por defecto está desactivado. Cambiar a True para habilitar.
WRAPPED_ENABLED = False

# Contar en el Wrapped (y en las rachas) las canciones que puso el autoplay/radio.
# False = solo cuentan las canciones pedidas por los usuarios.
WRAPPED_INCLUDE_AUTOPLAY = False  # True = el Wrapped también cuenta las canciones del autoplay

# Año mínimo para estadísticas Wrapped
WRAPPED_MIN_YEAR = 2020

# Cantidad de canciones en el top de Wrapped
WRAPPED_TOP_TRACKS_LIMIT = 5

# Cantidad de artistas en el top de Wrapped
WRAPPED_TOP_ARTISTS_LIMIT = 5

# === PERSONALIDAD MUSICAL ===
# Umbrales para validar que la hora favorita sea significativa
# para asignar personalidades como "Night Owl" o "Early Bird"
PERSONALITY_MIN_HOUR_PLAYS = 10       # Mínimo de reproducciones en la hora favorita
PERSONALITY_MIN_HOUR_PERCENTAGE = 0.20  # Porcentaje mínimo del total (20%)

# Umbrales para asignación de personalidades
DEVOTED_FAN_THRESHOLD = 0.4      # >40% del mismo artista = Devoted Fan
EXPLORER_THRESHOLD = 0.8         # >80% canciones únicas = Explorer
LOYALIST_THRESHOLD = 0.3         # <30% variedad = Loyalist
SPECIALIST_MAX_ARTISTS = 5       # <5 artistas diferentes = Specialist
ENTHUSIAST_MIN_PLAYS = 100       # >100 reproducciones = Music Enthusiast

# === AUTOPLAY ===
# Habilitar o deshabilitar autoplay globalmente
AUTOPLAY_ENABLED = True

# Cantidad de canciones a mantener en historial para evitar repeticiones
AUTOPLAY_HISTORY_SIZE = 10

# Tiempo maximo de espera para buscar cancion relacionada (segundos)
AUTOPLAY_SEARCH_TIMEOUT = 10

# === LETRAS ===
# Timeout para APIs de letras (segundos)
LYRICS_API_TIMEOUT = 10
# Umbral de similitud para coincidencia de artista
LYRICS_ARTIST_SIMILARITY = 0.3

# === COLORES DE EMBEDS ===
# Color verde de Spotify (RGB)
SPOTIFY_GREEN_RGB = (30, 215, 96)

# === OTROS TIMEOUTS ===
# Timeout para esperar resultados de futures (segundos)
FUTURE_RESULT_TIMEOUT = 5

# === RECONEXIÓN ===
# Tiempo máximo entre intentos de reconexión (segundos)
# El bot usa backoff exponencial (1s, 2s, 6s, 24s...) hasta este máximo
MAX_RECONNECT_DELAY = 60.0

# === YOUTUBE COOKIES ===
# Navegador del cual extraer cookies para videos con restricción de edad
# Opciones: "brave", "chrome", "chromium", "edge", "firefox", "opera", "safari", "vivaldi"
# Dejar None para desactivar (algunos videos no funcionarán)
YOUTUBE_COOKIES_BROWSER = None

# === YOUTUBE FORMATO DE AUDIO ===
# Se prefiere el audio HLS (m3u8): las URLs directas (https) de los clientes
# TV/visionOS a veces responden 403 a FFmpeg y la canción se corta al instante.
# Si no hay HLS, se usa el mejor audio directo.
YOUTUBE_AUDIO_FORMAT = (
    "bestaudio[protocol^=m3u8]/bestaudio[ext=m4a]/bestaudio[ext=webm]/bestaudio/best"
)

# === YOUTUBE JS RUNTIME ===
# Motor de JavaScript que usa yt-dlp para resolver los retos de YouTube
# (necesario para obtener las URLs de audio). Requiere Node.js o Deno instalado.
# Se usa el primero que se encuentre con una versión soportada.
YOUTUBE_JS_RUNTIMES = {"node": {}, "deno": {}}

# Versión mínima que acepta yt-dlp para cada runtime. Con una versión menor
# yt-dlp ignora el runtime y las canciones se cortan al instante.
YOUTUBE_JS_RUNTIME_MIN_VERSIONS = {
    "node": (22, 0, 0),
    "deno": (2, 3, 0),
}

# Rutas donde buscar cada runtime si no está en el PATH del proceso
# (pasa cuando el bot se inicia con pythonw, el Programador de tareas o al
# arrancar Windows antes de que el PATH incluya Node.js)
YOUTUBE_JS_RUNTIME_FALLBACK_PATHS = {
    "node": [
        r"C:\Program Files\nodejs\node.exe",
        r"C:\Program Files (x86)\nodejs\node.exe",
        r"%LOCALAPPDATA%\Programs\nodejs\node.exe",
        r"%NVM_SYMLINK%\node.exe",
        r"%USERPROFILE%\scoop\apps\nodejs\current\node.exe",
    ],
    "deno": [
        r"%USERPROFILE%\.deno\bin\deno.exe",
        r"%LOCALAPPDATA%\Microsoft\WinGet\Links\deno.exe",
        r"%USERPROFILE%\scoop\shims\deno.exe",
    ],
}

# === SLASH COMMANDS ===
# ID del servidor para sync de desarrollo (instantáneo)
# Cambiar a None para sync global (tarda hasta 1 hora)
SLASH_COMMANDS_GUILD_ID = None  # Ej: 123456789012345678

# === WRAPPED - NAVEGACIÓN ===
# Timeout para la vista interactiva de Wrapped (segundos)
WRAPPED_VIEW_TIMEOUT = 300  # 5 minutos

# === WRAPPED - LÍMITES DE VISUALIZACIÓN ===
# Máximo de eventos a mostrar en la timeline
WRAPPED_MAX_TIMELINE_EVENTS = 10

# Máximo de fun facts a mostrar
WRAPPED_MAX_FUN_FACTS = 6

# Máximo de canciones "solo tú" a mostrar
WRAPPED_MAX_UNIQUE_SONGS_DISPLAY = 5

# Longitud máxima de títulos de canciones (truncar si excede)
WRAPPED_TRACK_TITLE_MAX_LENGTH = 50

# Líneas máximas para gráficos ASCII
WRAPPED_ASCII_CHART_MAX_LINES = 12

# === WRAPPED - TIMELINE EVENTS ===
# Umbral mínimo para considerar una canción como "obsesión del mes"
TIMELINE_OBSESSION_MIN_PLAYS = 8  # Reducido de 20 a 8

# Umbral mínimo para "canción del mes" (menos restrictivo que obsesión)
TIMELINE_TOP_SONG_MIN_PLAYS = 5

# Umbral para considerar un día como "maratón musical"
TIMELINE_MARATHON_MIN_SONGS = 15

# Umbral para considerar un mes como "diverso"
TIMELINE_DIVERSE_MIN_ARTISTS = 10

# Meses de inactividad para considerar un "redescubrimiento"
TIMELINE_REDISCOVERY_MONTHS_GAP = 2

# === PERSONALIDADES EXPANDIDAS ===
# Umbral para Weekend Warrior (>60% reproducciones en fines de semana)
WEEKEND_WARRIOR_THRESHOLD = 0.6

# Umbral para Commute Companion (>40% en horas de tránsito)
COMMUTE_COMPANION_THRESHOLD = 0.4

# Mínimo de sesiones largas para Study Buddy
STUDY_BUDDY_MIN_SESSIONS = 10

# Duración promedio de sesión para Study Buddy (segundos)
STUDY_BUDDY_AVG_DURATION = 7200  # 2 horas

# Días de anticipación para Hipster (descubrir artista antes que otros)
HIPSTER_DISCOVERY_DAYS = 30

# === ACHIEVEMENTS - UMBRALES ===
# Tiempo
ACHIEVEMENT_MARATHON_HOURS = 50
ACHIEVEMENT_CENTURY_CLUB_HOURS = 100
ACHIEVEMENT_TIME_TRAVELER_HOURS = 500

# Exploración
ACHIEVEMENT_EXPLORER_ARTISTS = 50
ACHIEVEMENT_HUNTER_ARTISTS = 100
ACHIEVEMENT_VARIETY_TRACKS = 500

# Lealtad
ACHIEVEMENT_LOYAL_FAN_PLAYS = 200
ACHIEVEMENT_SUPER_FAN_PLAYS = 500
ACHIEVEMENT_OBSESSED_PLAYS = 100

# Rachas
ACHIEVEMENT_WEEK_STREAK_DAYS = 7
ACHIEVEMENT_MONTH_STREAK_DAYS = 30
ACHIEVEMENT_QUARTER_STREAK_DAYS = 90

# Actividad
ACHIEVEMENT_POWER_USER_PLAYS = 1000
ACHIEVEMENT_MEGA_USER_PLAYS = 5000
