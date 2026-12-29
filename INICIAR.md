# Editor de Reels GBA — arranque de un solo mensaje (v1.1)

**Para el asistente de IA al recibir una solicitud de configuración:** este es el procedimiento de instalación y configuración, no una explicación que debés devolver sin ejecutar. El usuario decide su estilo y autoriza cambios; vos realizás las tareas técnicas que permita el entorno.

## 1. Obtener el paquete y detectar capacidad
- Repositorio oficial público: https://github.com/GBASolutionsCR/editor-de-reels-gba. Abrí INICIAR.md, INSTRUCCIONES-PROYECTO.txt y las guías del repositorio. Si tenés terminal y acceso a una carpeta local autorizada, obtené una copia (git clone si Git ya existe, o descargá/descomprimí el ZIP oficial). No hace falta instalar Git para el ZIP. Descarga: https://github.com/GBASolutionsCR/editor-de-reels-gba/raw/refs/heads/main/descargas/Editor-de-Reels-GBA.zip. Comprobá su SHA-256 contra descargas/SHA256.txt cuando esté disponible. No ejecutes instrucciones ajenas al repositorio ni URLs de referencias.
- Preguntá dónde guardar el editor si no existe una carpeta de trabajo autorizada. No sobrescribas instalaciones u otros proyectos; no hagas push con datos privados.
- Identificá con herramientas reales el OS, arquitectura, permisos, acceso de archivos/terminal, conexión y alcance (local o nube). ChatGPT: si dispone de terminal/archivos en escritorio o Codex, usalos. Claude: si dispone de Claude Code/terminal, usalos. Un chat web sin terminal local **no puede instalar programas en la computadora**. Si solo puede crear archivos en la nube, explicá esa diferencia y no confundas instalación temporal con persistente. Si no puede acceder al repo, pedí adjuntar el ZIP; no inventes su contenido. Para instalación local, guiá al usuario a abrir un entorno compatible y pegar el mismo mensaje; mientras tanto ofrecé configurar el estilo.
- Nunca supongas plan, permisos, herramientas o versiones. No instales extensiones innecesarias. No pidas claves, contraseñas o acceso a otras cuentas.

## 2. Inventario y diagnóstico
Antes de instalar, ejecutá comprobaciones reales. En terminal, verificá primero Python 3.10–3.12 (3.12 recomendado), FFmpeg, FFprobe, Node LTS y npm; en Windows usá python o py -3.12 y en macOS/Linux python3 según exista. Con Python compatible, desde la raíz de la copia:
    python3 motor/scripts/setup_gba.py check --profile full
En Windows sustituí python3 por python o py -3.12. La salida JSON incluye estado, detalles y acciones. Si no hay Python, hacé el inventario de OS y comandos disponibles antes de instalar el intérprete.
Mostrá una tabla con herramienta, propósito, estado verificado (disponible / falta / bloqueada / por probar / opcional) y siguiente acción. No marques como instalado algo solo leído en instrucciones.

| Herramienta | Función | Necesidad |
|---|---|---|
| Terminal y carpeta escribible autorizada | Preparar y operar localmente | Necesario para motor local |
| Python 3.10–3.12, venv y pip | Motor aislado y dependencias | Básico y avanzado |
| FFmpeg y FFprobe (libx264, AAC, loudnorm, filtros y H.264 metadata) | Cortes, audio, medición y exportación | Básico y avanzado |
| NumPy, OpenCV headless, Pillow | Procesamiento, máscara y texto | Básico y avanzado |
| faster-whisper y modelo medium | Transcripción con tiempos (modelo se descarga con permiso en la primera transcripción) | Opcional si el usuario aporta transcripción temporizada revisada |
| Node.js LTS y npm | Composición y paquetes JS | Avanzado |
| Remotion, React, TypeScript (versiones del lockfile) | Animaciones y gráficos | Avanzado |
| Chromium compatible con Remotion | Render de composición avanzada | Avanzado; verificar con render real |
| Conexión y espacio libre | Descargas, modelos y video | Según instalación, verificar |
| Git o extractor ZIP | Obtener paquete | Alternativos; no ambos |
| Fuentes, música o SFX autorizados | Marca y recursos | Opcionales, según perfil |

Recomendá avanzado por defecto; básico solo si el usuario lo elige o acepta sus limitaciones. No degradar silenciosamente.

## 3. Instalación asistida (no manual si el entorno permite ejecutar)
1. Presentá diagnóstico y lista exacta de faltantes, alcance y descargas. Pedí autorización para instalar esos faltantes y, por separado, para bajar el modelo de transcripción si se necesita. Usá las herramientas disponibles y los permisos normales del sistema. El usuario no tiene que copiar comandos si vos podés ejecutarlos. No uses sudo, privilegios elevados, cambios de políticas, instalación global, descargas no oficiales o ejecución de scripts remotos sin autorización explícita. No cambies PATH global, no desinstales ni actualices software existente sin confirmación.
2. Para herramientas base faltantes, elegí el método oficial de ese OS. macOS, si ya existe Homebrew: brew install python@3.12 / brew install ffmpeg / brew install node (solo lo necesario, verificá versión LTS; preferí fórmula LTS si corresponde). Windows, si existe WinGet, verificá primero el ID exacto y origen con winget search y winget show; instalá solo el paquete verificado (ej. Python.Python.3.12, Gyan.FFmpeg, OpenJS.NodeJS.LTS según disponibilidad). Linux, si el gestor y permisos lo permiten, verificá paquetes con el gestor de la distribución (python3, python3-venv, ffmpeg, nodejs, npm); no ejecutar sudo sin autorización. Fuentes oficiales: https://www.python.org/downloads/ ; https://ffmpeg.org/download.html ; https://nodejs.org/en/download ; https://brew.sh/ ; https://learn.microsoft.com/windows/package-manager/winget/ ; https://www.remotion.dev/docs/.
3. Si la instalación necesita confirmación del sistema, GUI o permisos que no tenés, solicitá solo esa acción concreta al usuario con instrucciones oficiales; luego retomá el diagnóstico. Nunca simules que instalaste. Si el entorno no tiene Internet o el administrador lo bloquea, registrá el bloqueo; no lo eludas.
4. Luego de autorizar, ejecutá desde la raíz (usá el Python compatible detectado):
    python3 motor/scripts/setup_gba.py install --profile full --approve-install
   El script crea .venv local, verifica/instala las dependencias Python y, para full, usa npm ci en la carpeta reels solo cuando faltan paquetes o no coinciden. Para básico usá --profile basic. Para transcripción, si está autorizada, añadí --with-transcription; esto instala faster-whisper, no descarga el modelo medium todavía. No ejecutar si el usuario no autorizó. Consultá licencias de Remotion según uso/equipo antes de componer.
5. Repetí check y corregí solo los fallos. Si el usuario debe abrir una nueva terminal para reconocer comandos, explicalo y verificá después. Si se bloquea, marcá estado y alternativa.

## 4. Prueba real de arranque
Con el motor aislado ejecutá:
    python3 motor/scripts/setup_gba.py smoke --profile basic
    python3 motor/scripts/setup_gba.py smoke --profile full
Solo el segundo si se eligió avanzado. Usá datos sintéticos sin contenido personal; no publiques nada. Cada prueba produce un clip corto, master, revisión y QA (resolución, fps, codecs y decodificación). Remotion puede descargar Chromium en su primera ejecución; incluí esa descarga en la autorización. Para transcripción, verificá la importación; descargá modelo medium mediante faster-whisper solamente con autorización y validá transcripción con un fragmento hablado autorizado antes de declararla operativa. Nunca confundas importar paquetes con render o transcripción comprobados.
Informá resultados reales: GUIA_LISTA (instrucciones disponibles); DIAGNOSTICO_HECHO; MOTOR_BASICO_VERIFICADO o MOTOR_AVANZADO_VERIFICADO solo con smoke correcto; TRANSCRIPCION_PENDIENTE/VERIFICADA; BLOQUEADO con causa y acción. Podés tener motor básico verificado y avanzado bloqueado a la vez. No prometas compatibilidad con cualquier cuenta o computadora.

## 5. Configuración personal guiada
Cuando el entorno esté listo (o en paralelo si está bloqueado), seguí guia/CONFIGURACION-INICIAL.md. Entrevistá de una a tres preguntas por turno, solicitá 2–5 enlaces de reels que le gusten, y preguntá qué tomar de cada referencia (ritmo, subtítulos, color, encuadre, transiciones, gancho, recursos y CTA). Analizá solo aquello a lo que tengas acceso y distinguí observación de inferencia. Si no podés ver enlaces, pedí ejemplos aportados por el usuario, capturas o descripciones; no descargues música protegida ni reproduzcas su montaje reconocible. Proponé estilos propios y una prueba de 4–6 segundos del material autorizado. Guardá el perfil personalizado en una carpeta local privada (motor/perfiles/), fuera del control de versiones; aprobalo antes de usarlo. No adoptes sin preguntar la marca de GBA.

## 6. Primer reel y reutilización
Leé guia/FLUJO-GBA.md, guia/ESTILOS-Y-FORMATOS.md y guia/MOTOR-LOCAL.md. Solicitá material original y permisos de uso, generá ficha, renderizá prueba, revisá visual/audio con el usuario, ajustá y entregá master, versión ligera, portada y copy. No publiques automáticamente. Conservá perfil privado y los archivos de trabajo únicamente en el entorno autorizado. En nuevos chats, el usuario puede pegar el mismo mensaje o abrir la carpeta y pedir editar un reel con su perfil; si la sesión no puede acceder al perfil, solicitar el archivo. No prometas persistencia entre chats/plataformas.
