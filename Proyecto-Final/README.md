# 🖼️ Portarretrato Digital con IA

Aplicación en Python + Gradio que corre **100 % local** (sin API keys) y está pensada para una
Mac M2 con 8 GB de RAM. Usa `mps` si está disponible y, si no, `cpu`. Los modelos se cargan de
forma **perezosa**: solo se descargan y cargan la primera vez que se usan.

## Instalación

Requiere Python 3.12.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python app.py
```

Abre la URL que aparece en la terminal (normalmente http://127.0.0.1:7860).
La primera vez que uses cada función se descargan los modelos de Hugging Face (~2.9 GB en total);
después funciona sin conexión. No necesita ffmpeg.

## Qué hace cada modelo

| Modelo | Uso |
|---|---|
| `openai/whisper-base` | Transcribe tu audio en español y lo traduce al inglés (`task="translate"`) para usarlo como prompt. |
| `stabilityai/sd-turbo` | Genera la imagen 512×512 a partir del prompt en inglés (1-4 pasos, `guidance_scale=0.0`). En mps usa float16 y, si falla, float32. |
| `Salesforce/blip-image-captioning-base` | Escribe una descripción de cada foto que subes (en inglés). |
| `Helsinki-NLP/opus-mt-es-en` *(auxiliar, ~300 MB)* | Traduce fielmente al inglés el texto/transcripción para el prompt. La traducción de Whisper (`task="translate"`) se calcula también y se usa como respaldo. |

## Pestañas

1. **Crear con tu voz**: graba/sube audio (o escribe texto) → transcripción en español, prompt en
   inglés e imagen generada → "Agregar al álbum". Elige un **estilo de dibujo** (foto realista, arte digital, óleo, anime, 3D) que añade
   palabras clave de calidad. Si escribes en español, el texto se traduce automáticamente. La
   imagen se genera a 512×512 y se escala a 1024×1024 con un ligero afinado.
2. **Mis fotos**: sube varias fotos; BLIP las describe y se agregan al álbum.
3. **Portarretrato**: presentación automática (`gr.Timer`), slider de 2-15 s, botones
   anterior / siguiente / pausa, con la descripción bajo la imagen.

## Contrato compartido

El álbum es un `gr.State` con una lista de diccionarios:

```python
{"imagen": PIL.Image, "descripcion": str, "origen": "voz" | "foto"}
```

## Estructura y responsables

| Archivo | Responsable |
|---|---|
| `modelos.py` | Compartido: detección de dispositivo y carga perezosa de los 3 modelos |
| `voz_a_imagen.py` | **Integrante A**: pestaña "Crear con tu voz" (audio numpy → mono float32 16 kHz con scipy, Whisper, SD-Turbo, agregar al álbum) |
| `album_portarretrato.py` | **Integrante B**: pestañas "Mis fotos" (BLIP) y "Portarretrato" (Timer, slider, controles) |
| `app.py` | Une las pestañas en un `gr.Blocks` y lanza la app |

**Equipo:** Jovani Ortiz y Luis Montoya.
