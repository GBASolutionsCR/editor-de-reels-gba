# Catálogo editable de estilos GBA
Los siguientes son puntos de partida, no LUT universales. El estilo 01 fue definido y validado en el flujo original; los demás son propuestas para calibración, incluidos 02 Cinematic Premium (aún no se considera aprobado para un usuario nuevo). Corregir exposición/balance primero, preservar piel, blancos, sombras y colores corporativos; no alterar pantallas ni clips de terceros. Siempre probar contra el original antes de aprobar. No agregar grano/bloom por defecto.

| Código | Color de imagen | Intención | Uso |
|---|---|---|---|
| 01 clean-crisp | Natural limpio, blancos neutros, contraste y nitidez controlados | Profesional, claridad | Educación, negocios, tutorial |
| 02 cinematic-premium | Contraste selectivo, negro con detalle, altas luces suaves y color contenido | Premium, autoridad, storytelling | Expertos, testimonios, casos |
| 03 warm-editorial | Luz cálida moderada y piel fiel, contraste suave | Cercanía, humano | Marca personal, experiencias |
| 04 cool-modern | Tonos levemente fríos, limpios y equilibrados | Tecnología, precisión | Sistemas, demostraciones |
| 05 soft-neutral | Bajo contraste moderado, altas luces protegidas, color delicado | Natural y calmado | Wellness, explicación, lifestyle |

Ajustes SDR orientativos 01: colorbalance=rs=-0.008:gs=-0.003:bs=0.015:rm=-0.010:gm=-0.003:bm=0.019:rh=-0.012:gh=-0.002:bh=0.020:pl=1; eq=contrast=1.052:brightness=0.008:gamma=1.028:saturation=1.018; unsharp=5:5:0.20:5:5:0. El look nuevo requiere una muestra aprobada.

## Formatos narrativo-visuales
- **Cámara principal:** mantener cámara original; texto grande motivado por palabras, cortes naturales, zooms puntuales 1,05–1,25x si el crudo lo permite. Compatible con casi cualquier toma.
- **1 · Panel arriba:** problema/solución, listas, flujos, pantallas reales; panel superior con borde fundido si hay recorte limpio. Necesita aire sobre cabeza. Si el texto invade cara, mover panel o usar corte a gráfico.
- **2 · Orden y resultado:** antes y después o instrucción/resultado; dos paneles de apoyo con contenido real, no recrear interfaces propietarias. Necesita espacio visual. El motor incluye panel comparativo sin depender de segmentación.
- **3 · Recomendaciones:** 3–5 herramientas, ideas o pasos; tarjetas o B-roll real. Las recomendaciones genéricas admiten lista/resumen cuando sea útil. No usar resumen/cintas en clientes.
- **Prueba social/clientes:** una tarjeta/video grande central de ~796×900; nombre abajo, subtítulo separado; desplazamiento derecha a izquierda ~0,25 s, solo un cliente completo visible. Sin audio original, no congelar clip; usar solo extractos autorizados. Nombrados sincronizados a la voz; otros cuando corresponde. Fondo de cámara real con blur/oscurecimiento suave opcional. No duplicar ni hacer cintas. Si solo hay logo autorizado y usuario lo acepta, utilizarlo como alternativa.
- **Texto detrás de la persona:** si existe una máscara/segmentación válida, comprobar bordes y evitar halos; no obligatorio. El motor base no segmenta cuerpos; usar editor adicional autorizado o reemplazar por titular en espacio libre.
