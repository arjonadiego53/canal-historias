# Afiliados: plan por fases (de $0 a pagar poco)

Idea: usar el mismo pipeline de videos para promocionar productos con link de afiliado. Se empieza con lo que ya existe (los libros y juegos de cada historia) y después se abren cuentas de productos de cualquier tipo.

Etiquetas: **[dato]** comprobado · **[verificar]** confírmalo en la página oficial al registrarte.

## Fase 0: hoy, $0 y pocos tokens

| # | Qué | Quién | Tiempo |
| --- | --- | --- | --- |
| 1 | Registrarte en **Amazon Afiliados México** (afiliados.amazon.com.mx). Como sitio pon tu canal de YouTube o TikTok. Pide 3 ventas en los primeros 180 días o cierra la cuenta [verificar]. Para **cobrar** pide RFC, CLABE y factura: el registro puede ser hoy, pero el alta en el SAT (tarea en pausa en Todoist) se necesita antes del primer pago | Tú | 15 min |
| 2 | Registrarte en **Afiliados de Mercado Libre** (te da links cortos y comisiones por categoría) [verificar requisitos] | Tú | 10 min |
| 3 | Crear un link en bio gratis (Linktree, Beacons o similar) con "Libros de las historias" | Tú | 10 min |
| 4 | Llenar `afiliados/links.json`: un link por historia (libro o juego). Pídele a Claude: *"llena estas urls en afiliados/links.json"* y pega solo los links | Tú + Claude | 10 min |

Desde el paso 4, el pipeline pone solo el `🛒 link` y el aviso de afiliado en la descripción de cada video (`con_afiliado()` en `pipeline/make_video.py`). Si la historia no tiene url, no agrega nada.

## Fase 1: con el lanzamiento del 21-dic ($0 extra)

- **YouTube**: los links en la descripción se pueden pulsar desde el primer video. Ahí es donde se gana al inicio.
- **TikTok**: el texto del video no tiene links que se puedan pulsar. Pon "link en mi perfil 📖". Las cuentas son personales (no de empresa), y el link en el perfil puede pedir 1,000 seguidores [verificar].
- **Instagram**: link en la bio desde el inicio.
- Comentario fijado en cada video: "📖 El libro está en el link de mi perfil".
- Aviso de publicidad en cada video con link. Ya va automático. Amazon además pide una frase de afiliado visible en el perfil o la bio [verificar el texto exacto].

## Fase 2: cuando ya haya ingresos o datos (pagar poco)

| Qué | Cuándo | Costo |
| --- | --- | --- |
| **TikTok Shop afiliados** (productos de cualquier tipo con carrito dentro del video) | Cuando la cuenta cumpla los requisitos de seguidores y edad [verificar el mínimo en México] | $0 |
| **Canal de productos** (ya planeado en `plan-productos-animados.md`, fuera de este repo): su fase 0 (abrir cuentas y Mercado Libre Afiliados) se hace hoy. Producir con el mismo pipeline cuando ese plan lo marque | Según ese plan | ~$220–500 MXN/mes, igual que otra cuenta |
| Productos digitales (Hotmart y similares, comisiones más altas) | Si una audiencia pide cursos o guías del nicho | $0 |
| Metricool Starter para programar más posts | Cuando el plan gratis se quede corto | ~US$25/mes [verificar] |

## Reglas

- Solo promocionar lo que tenga que ver con el video (el libro, el juego, el producto mostrado). No usar spam de links.
- No comprar con tus propios links ni pedir clics: Amazon cierra la cuenta por eso [dato].
- Aviso de afiliado siempre visible.
- Ninguna llave ni contraseña en el repo (el repo es público). Los links de afiliado sí pueden ir, porque son públicos de todos modos.

## Usar Claude Code gastando pocos tokens

- Pedidos concretos y de un solo archivo: *"agrega estos 5 links a afiliados/links.json"*, *"escribe la descripción del video 07 con su link"*.
- Para lo rutinario (llenar links, descripciones), usa un modelo más barato (`/model` → Sonnet o Haiku). Deja Opus para planear o arreglar el pipeline.
- Usa `/clear` entre temas distintos, para que no se cargue la conversación vieja.
- Reutiliza el pipeline. Todo lo de afiliados son 2 archivos: `afiliados/links.json` y `con_afiliado()`.
