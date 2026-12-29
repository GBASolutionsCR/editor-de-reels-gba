# Guía del motor local GBA
Este motor portable proporciona composición y edición parametrizadas. No replica la biblioteca privada del creador, ni incluye grabaciones, fuentes descargadas, música, SFX, LUT personales, binarios, paquetes de terceros o credenciales. Es una implementación nueva basada en la metodología, incluye los tres formatos como overlays adaptables y carrusel individual; no equivale exactamente a toda la antigua composición Remotion. El usuario puede autorizar herramientas adicionales para segmentación de personas, HDR u otros efectos complejos.

## Preparación asistida (v1.1)
Primero seguir INICIAR.md. El asistente de ChatGPT o Claude con terminal autorizada debe verificar e instalar solo los faltantes, con permiso explícito. Desde la raíz del paquete, con Python compatible (en Windows usar python o py -3.12):
```sh
python3 motor/scripts/setup_gba.py check --profile full
# Solo después de que el usuario autorice:
python3 motor/scripts/setup_gba.py install --profile full --approve-install
# Añadir --with-transcription si autorizó las dependencias de transcripción.
python3 motor/scripts/setup_gba.py smoke --profile basic
python3 motor/scripts/setup_gba.py smoke --profile full
```
El perfil basic omite Node/npm/Remotion. El script instala localmente, no modifica el sistema; el asistente gestiona herramientas base aprobadas usando métodos oficiales del OS. El modelo medium y Chromium pueden requerir descargas autorizadas; sin render real no declarar avanzado verificado. Las pruebas no sustituyen edición y revisión real. Usar motor/.venv/bin/python en macOS/Linux o motor/.venv/Scripts/python.exe en Windows para los comandos de trabajo (o activar el entorno según el sistema).
 
## Trabajo
1. Crear `motor/fuentes/`, copiar archivos **autorizados** allí, sin mover originales. No incluir esas fuentes al redistribuir el paquete.
2. Comprobar el video con `python scripts/editar.py probe fuentes/original.mp4`; detectar orientación/HDR. Para HDR, convertir físicamente a SDR (no solamente etiquetar) mediante método probado y aprobado; el motor rechaza HLG/PQ/BT.2020. No aplica estilos a clientes.
3. Inspeccionar el crudo, definir regiones de voz y transcribir por región. Crear un JSON como `[[0,10.4],[11.2,24.8]]` y ejecutar `python scripts/transcribir.py fuentes/original.mp4 regiones.json palabras.json`. Se requiere modelo faster-whisper medium instalado/descargable. Corregir transcripción escuchando el crudo; no utilizar resultados sin revisar.
4. Copiar `../config/ficha-reel.json` y rellenarla con el guion y plan acordados, usando marca del perfil.
5. Primero una prueba de hasta 6 s. `modo_prueba:true`, ID de versión único, plano y eventos dentro del rango. Hacer una segunda ficha tras aprobación; `modo_prueba:false` y `aprobado_diseno:true` únicamente cuando el usuario apruebe.
6. `python scripts/editar.py render ficha-reel.json` produce `motor/out/<id>/`: master, revisión, portada, descripción y qa.json. Abrir y comprobar. Para una prueba puede usar exactamente los mismos entregables de 4–6 s. Cambiar el ID para rerenderizar.
7. El QA técnico no sustituye la inspección de cuadros, escucha y retranscripción. Revisar los informes, los congelados (podrían ser intencionales), el audio, los primeros/cortes/últimos fotogramas y toda la lista del manual. Si loudness o pico están fuera de tolerancia, ajustar y repetir. No publicar sin aprobación explícita.

## Ficha y tiempos
- `fuente` y cualquier recurso son rutas absolutas o relativas a motor/. Nunca rutas de otros usuarios.
- `planos`: orden final; cada inicio/fin en segundos del crudo. zoom 1–1.25, centro cx/cy 0–1. No usar zoom si la anchura efectiva no llega a 1080. `protagonista:true` aplica color y exige rostro o excepción aprobada. Para planos sin protagonista, false.
- `palabras`: lista t/s/e en tiempo del crudo, incluyendo toda toma seleccionada. Se retiman a los cortes; se agrupan por 1–3 palabras e intervalo, evitando duplicaciones si se indica ocultaSub. Verificar especialmente inicios/finales.
- Rostro: en cada plano del protagonista, rellenar `rostro:[{"t":0,"box":[0.25,0.15,0.5,0.36]},{"t":2,"box":[0.26,0.15,0.49,0.36]}]` con cajas x,y,ancho,alto relativas al **plano ya encuadrado**, t relativo al plano. Ejemplo solo de formato; nunca usar sin localizar la cara real. Colocar puntos suficientes cuando se mueve, revisar o dividir plano. Campo opcional `excluir:[[x,y,w,h]]` en coordenadas relativas a la caja facial para barba/gafas/cabello/manchas que no debe afectar. El algoritmo interpola máscaras revisadas con umbral de piel, suavizado conservador y bandas de exclusión; no es face tracking automático. Si falla o hay otra persona dentro de la máscara, corregir y revisar. `sin_retoque_autorizado:true` solo si el usuario confirma excepción o no aparece rostro; documentarla.
- `titulos`: eventos inicio/fin en segundos del reel final, texto, clave, y, ocultaSub (solo cuando realmente repite subtítulo).
- `tarjetas`: inicio/fin, texto/nombre, sub, y opcional, src autorizado (video o imagen). Para formato panel/recomendaciones, escoger tarjeta en área libre o mostrar plano gráfico. No congelar clips.
- `comparativos`: inicio/fin, izquierda y derecha (rutas a medios reales), izquierdaTexto, derechaTexto, y opcional. Usar antes/después; no recrear interfaces.
- `clientes`: inicio/fin, nombre, src, tipo opcional «imagen»; una tarjeta centrada, transición lateral, sin sonido. No solapar eventos. Si clip es demasiado corto, corregir timing o recurso.
- `cta`: inicio/fin, texto, sub, y y ocultaSub. Confirmar CTA única.
- `marca`: fondo/acento/acentoClaro/texto en hex; fuenteTitular y fuenteSubtitulo; subtitulosY. Si se desean fuentes exactas, aportar archivos TTF/OTF/WOFF2 con licencia y señalar fuenteTitularArchivo y fuenteSubtituloArchivo. Si no, el navegador utilizará fuentes instaladas/fallback; validar visualmente. Si texto no cabe, acortar o ajustar diseño.
- `musica`: null o {"archivo":"fuentes/musica.mp3","db":-17,"duck":[{"inicio":5.3,"fin":30,"db":-18}]}; material expresamente autorizado. El motor no obtiene ni compone música. El editor debe mezclar/respetar guía y validar.
- `efectos`: [{"archivo":"fuentes/pop.wav","en":2.8,"db":-17}] de material autorizado; usar muy discretamente. No trae SFX de otra marca.
- `portada_seg`: segundo del master para portada; acompañar borrador de descripción. La portada se entrega aparte como JPG.
- La plantilla de ficha tiene texto ficticio, no se debe renderizar como reel real sin rellenar.

## Ruta alternativa sin navegador
Si Remotion no puede abrir su navegador por permisos, el usuario puede aprobar el modo **ffmpeg-basico** en la ficha (`"backend":"ffmpeg-basico"`). Usa FFmpeg + OpenCV/Pillow, mantiene cortes, look, retoque con máscara revisada, texto, subtítulos, CTA y audio; sacrifica animaciones y composición avanzada. Rechaza explícitamente tarjetas, comparativos y clientes para no omitir contenido. Si son necesarios, resolver acceso a Remotion u otro editor autorizado antes de aprobar. Las fuentes instaladas/priorizadas pueden variar. No retirar gráficos sin aprobación.
