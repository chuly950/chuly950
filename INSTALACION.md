# CHULY958 — Functional Cyberpunk

## 1. Subir los archivos

Copia el contenido del ZIP a la raíz del repositorio público `chuly958/chuly958` (no dentro de otra carpeta). Incluye `.github`, `assets`, `docs` y `README.md`. Si la interfaz web omite la carpeta oculta `.github`, usa Git o crea los dos archivos del workflow y script desde Add file > Create new file con sus rutas completas.

## 2. Activar las estadísticas reales

En Settings > Actions > General, permite GitHub Actions. El workflow solicita `contents: write` para guardar los SVG. En Actions > Update profile cards > Run workflow, selecciona la rama predeterminada y ejecútalo. Se actualiza diariamente y conserva las últimas tarjetas válidas si una API falla. Revisa el log si el job falla.

El usuario se obtiene automáticamente del propietario del repositorio. Los proyectos se seleccionan únicamente de repositorios públicos propios, no archivados ni forks, según estrellas y fecha de actualización. No necesitas introducir nombres. Opcionalmente, crea una variable de repositorio `FEATURED_REPOS` en Settings > Secrets and variables > Actions > Variables, con hasta dos nombres públicos separados por comas. Si un nombre no es elegible, el generador no lo publica y usa alternativas públicas.

El panel animado incluye la racha actual, el historial mensual del calendario y la distribución de lenguajes por bytes de código de tus repositorios públicos y privados propios. Si GitHub todavía no ha clasificado un repositorio, calcula la distribución a partir del tamaño de sus archivos fuente reconocidos. La distribución solo publica los porcentajes agregados por lenguaje.

## 3. Repositorios privados

En tu perfil personal de GitHub, busca Contribution settings > Private contributions y habilítalo si quieres compartir los recuentos anónimos de actividad privada. La API puede mostrar distintos recuentos según los permisos y la configuración. El calendario no publica nombres, código, enlaces ni descripciones privadas. La tarjeta de repositorios y sus estadísticas siempre se limita a proyectos públicos.

Para actualizar los porcentajes de lenguajes privados, crea un token de acceso personal de granularidad fina para los repositorios que quieras incluir, con permisos de lectura de Metadata y Contents. Guárdalo como secreto de Actions `LANGUAGE_TOKEN`. Si el secreto falta o pierde acceso, el panel conserva los últimos porcentajes privados calculados y su fecha de actualización mientras continúa regenerando las estadísticas públicas.

Si la consulta GraphQL de contribuciones falla con el token automático, crea un token personal de acceso con los mínimos permisos necesarios para consultar el calendario y guárdalo como secreto de Actions `PROFILE_TOKEN` (Settings > Secrets and variables > Actions > New repository secret). Para consultar únicamente actividad visible públicamente, prueba primero un token sin acceso a repositorios privados. Un token personal del propietario puede devolver actividad privada agregada: configúralo solo si deseas publicarla. Nunca pegues tokens en el README, en el código ni en el chat. El token personal solo se utiliza para la consulta del calendario, no para listar repositorios ni para publicar commits.

## 4. Spotify (opcional)

El workflow usa el widget público de Spotify de `chulyfloo` para actualizar diariamente las cinco canciones recientes en `assets/spotify.svg` con el diseño del perfil. Puedes cambiar `SPOTIFY_WIDGET_USER` en `.github/workflows/profile-stats.yml` si conectas otra cuenta. Si el widget deja de responder, se conserva la última tarjeta generada.

También puedes configurar un cliente OAuth en Spotify Developer Dashboard. Autoriza tu propia cuenta con el scope `user-read-recently-played` y obtén el refresh token mediante el flujo Authorization Code con una URI de redirección registrada. Guarda `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET` y `SPOTIFY_REFRESH_TOKEN` como secretos de Actions. El workflow utilizará primero esa conexión y recurrirá al widget público si falla.

## 5. Minijuego

Settings > Pages > Deploy from a branch > rama predeterminada > `/docs`. Tras un despliegue correcto, abre https://chuly958.github.io/chuly958/. También puedes abrir `docs/index.html` localmente. El README contiene una vista previa enlazada; GitHub no ejecuta JavaScript dentro del README.

## 6. Comprobación

El generador se ha probado con respuestas simuladas, no con tu cuenta. Los datos reales se obtienen al ejecutar Actions en GitHub. Las imágenes de encabezados son locales; los iconos tecnológicos aún usan servicios externos. Si alguno no carga, su texto alternativo sigue identificando la tecnología.
