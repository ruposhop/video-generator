# Video Generator · tu estudio de vídeo con Claude Code

Un estudio de vídeo local que maneja **Claude Code**: le das un guion terminado y te devuelve un vídeo con tu marca, narrado, subtitulado y masterizado. Reels **9:16**, vídeos **16:9**, carruseles **4:5**, cuadrados… el formato que necesites: cada composición define su propio tamaño.

> ### 🎓 Aprende a montarlo (y a construir tu propio producto) con Claude
> Este estudio sale del **Claude Code Workshop de Rupgo**: de cero a un proyecto publicado con Claude, paso a paso, en español. Incluye un módulo entero de **Vídeos con Claude** y otro de **proyectos locales** como este estudio.
>
> 👉 **[Apúntate en rupgo.com](https://rupgo.com)**

---

## Qué hace

Guion → (verificación de datos opcional) → narración con tiempos por palabra → logos y fotos reales con licencia + planos de IA para las metáforas → motion graphics en Remotion → música y efectos → masterizado (−14 LUFS) → revisión con un crítico por acto y una página de revisión.

- **Multimarca:** cada proyecto es una marca (`brands/<slug>/`: colores, tipografías, logo, voz, tarjeta final). Cambias de marca con un comando y todo el estudio se viste con ella.
- **Aprende de cada vídeo:** el `playbook/` recoge las reglas y lecciones; después de cada ronda de comentarios Claude lo actualiza.
- **Números, gráficos y texto siempre en código**, nunca dibujados por una IA. Cada llamada de pago queda apuntada en `costs/ledger.jsonl`.
- Funciona en **Mac y Windows**.

## Lo que necesitas

| | |
|---|---|
| **Claude** | Claude Desktop con plan de pago (Max recomendado: un vídeo lanza varios agentes a la vez) |
| **ElevenLabs** | Plan de pago (Creator basta): narración, música y efectos |
| **fal.ai** | Créditos prepago (con 20 $ empiezas): imágenes y clips de IA |

Coste por vídeo terminado de 2–3 minutos: unos 2–8 $, casi todo en clips de IA. El render es local y gratis.

## Empezar

```bash
git clone https://github.com/ruposhop/video-generator.git
```

1. Abre la carpeta en la pestaña **Code** de Claude Desktop.
2. Pega esto:
   > Monta esta carpeta como mi estudio de vídeo: lee SETUP.md y síguelo fase a fase. Mira qué herramientas me faltan e instálalas (enséñame la lista antes), ayúdame a poner mis claves en .env sin imprimirlas nunca, crea conmigo la guía de mi marca antes de hacer ningún vídeo y termina con un vídeo de prueba corto.
3. Contesta a sus preguntas. Detalles en [START-HERE.md](START-HERE.md) y [SETUP.md](SETUP.md).

**Nunca pegues tus claves en el chat:** van en `.env` (está en `.gitignore`), a partir de [.env.example](.env.example).

## Estructura

| | |
|---|---|
| `brands/` | Una carpeta por marca; `_template/` es el punto de partida (`python -m pipeline.brand new <slug>`) |
| `pipeline/` | Herramientas en Python: narración, planos, medios con licencia, masterizado, QA |
| `studio/` | Proyecto Remotion: componentes, tokens de marca, tiempos anclados a palabras |
| `playbook/` | Reglas, lecciones y prompts que Claude sigue en cada vídeo |
| `.claude/skills/` | `brand-setup`, `make-reel`, `reel-retro` |
| `work/act1/` | El acto plantilla: una demo neutra (guion, specs de ejemplo y página de revisión) |

## Créditos y licencias

- El playbook nace del estudio de un amigo ([Wall Street Easy](https://www.instagram.com/wallstreeteasy), un canal de finanzas en español), usado con su permiso y ampliado aquí a varias marcas. Sus vídeos de ejemplo no se incluyen; las etiquetas de lecciones como `fed28` o `hsbc` se refieren a ellos.
- **Remotion** es gratis para particulares y empresas de hasta 3 personas; las más grandes necesitan licencia en [remotion.pro](https://remotion.pro).
- Código bajo licencia [MIT](LICENSE). Los logos y fotos que descargues tienen su propia licencia (queda registrada por vídeo con `pipeline.media`).
