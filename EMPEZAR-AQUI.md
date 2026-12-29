# Editor de Reels GBA
**Paquete de instalación y operación · v1.0 · 28 dic 2026**

Un editor adaptable a marcas distintas, basado en el flujo GBA. Incluye guía conversacional, ficha de estilo propia, metodología de edición y un motor local de renderizado con FFmpeg, Python y Remotion. No contiene cuentas, música, imágenes, videos ni clientes de otra persona.

## 1. Instalación recomendada: un proyecto de ChatGPT propio
1. Descargá y descomprimí este paquete en una carpeta que puedas conservar. No hace falta acceder a las conversaciones del creador.
2. En ChatGPT creá un proyecto nuevo llamado **Editor de Reels GBA**. No compartás tus contraseñas.
3. En el menú del proyecto, abrí sus instrucciones y pegá íntegro el contenido de `INSTRUCCIONES-PROYECTO.txt`. Adjuntá `guia/FLUJO-GBA.md`, `guia/CONFIGURACION-INICIAL.md`, `guia/ESTILOS-Y-FORMATOS.md` y `config/perfil-marca.json` como archivos del proyecto. Podés adjuntar también este ZIP como referencia si tu cuenta acepta el formato; si no lo acepta, adjuntá los archivos de texto individualmente. 
4. Abrí una conversación dentro del proyecto y escribí: **Configurar mi Editor de Reels GBA desde cero. Guiame paso a paso y pedime mis reels de referencia.**
5. Completá la entrevista, compartí entre 2 y 5 URLs reales de referencia y, si no pueden verse, subí capturas o extractos que tengas derecho a compartir. Elegí las muestras y aprobá tu perfil de marca. Guardá el perfil final en el proyecto para futuros reels.
6. Para los nuevos videos, abrí un chat en ese mismo proyecto y escribí: **Editá este reel siguiendo mi perfil GBA. Primero analizá el crudo y mostrame el guion y la propuesta.** Adjuntá el original.

## 2. Activar edición y renderizado real
La guía y un proyecto funcionan en ChatGPT, pero el renderizado técnico depende de la cuenta, el dispositivo y las herramientas disponibles. El proyecto no instala automáticamente FFmpeg, Remotion ni programas del equipo. Para editar realmente y entregar MP4 con el motor de este paquete:
- Abrí la carpeta descomprimida en un entorno de ChatGPT/Codex con acceso autorizado a archivos locales y terminal.
- Usá `guia/MOTOR-LOCAL.md` para que el agente compruebe los requisitos, prepare localmente el entorno y ejecute la prueba de arranque. No hace falta que el usuario escriba código si el agente puede ejecutar comandos. Si no tiene estas herramientas, el agente prepara guion, ficha, subtítulos, propuesta y plan; **no finge haber renderizado**.
- No otorgués acceso innecesario a otras carpetas ni cuentas. Los videos originales quedan intactos.
- La instalación en cada equipo depende de las versiones y permisos del propietario. El motor está pensado para SDR; el HDR/HLG/PQ se convierte primero con una prueba aprobada. Para efectos de recorte de persona real, se requieren máscaras o herramientas de segmentación adicionales.

## 3. Compartir dentro de un equipo
Si preferís que todos usen un proyecto en común, el propietario puede usar **Compartir** e invitar a los usuarios con el acceso adecuado. Compartir un proyecto revela sus archivos, chats e instrucciones a los miembros. Para usuarios independientes conviene la instalación del punto 1.
En espacios elegibles se puede convertir esta metodología en una Skill o plugin de equipo. Consultá la opción disponible en tu cuenta: https://help.openai.com/en/articles/20001066-skills-in-chatgpt y https://help.openai.com/en/articles/20001256-plugins-in-chatgpt. No se requiere un GPT personalizado.

## 4. Guía de primeros pasos y referencias
La entrevista no termina hasta que haya un perfil confirmado. Ejemplos de campos (reemplazá los ID por enlaces reales):
- Ritmo y cortes: https://www.instagram.com/reel/ID_REAL_1/ — me gustan los cambios de plano suaves.
- Subtítulos: https://www.instagram.com/reel/ID_REAL_2/ — me gusta el tamaño, pero prefiero un color distinto.
- Color y ambiente: https://www.tiktok.com/@CUENTA/video/ID_REAL_3 — me gusta la iluminación y el contraste.
- Recursos gráficos: https://www.youtube.com/shorts/ID_REAL_4 — me gusta el uso de pantallas reales.
Son formatos ilustrativos, no videos publicados ni referencias verificadas. El usuario debe pegar sus propios enlaces. La edición GBA extrae preferencias generales, no clona videos ni descarga contenido protegido.

## Qué vas a encontrar
- `INSTRUCCIONES-PROYECTO.txt`: instrucciones que activan el editor conversacional.
- `guia/`: asistente de configuración, flujo, formatos, paleta de estilos, motor y pruebas.
- `config/`: perfil de marca y ficha de reel reutilizable (vacíos/ejemplos ficticios).
- `motor/`: componentes reutilizables y scripts, sin recursos privados.

## 5. Opción de Skill (cuentas compatibles)
La carpeta `instalacion-opcional/` contiene una Skill portable preparada para cargar en una cuenta con la opción Skills habilitada. Leé primero su LEEME.md. La Skill no está instalada en la otra cuenta y no reemplaza la instalación técnica del motor. Si la cuenta no ofrece esta opción, no es un impedimento: usá el proyecto propio de los puntos 1 y 2.
