"""Integrante A — Pestaña "Crear con tu voz".

Micrófono / audio subido / texto  ->  transcripción (ES) + prompt (EN) -> imagen (SD-Turbo)
-> botón "Agregar al álbum".
"""
from math import gcd

import gradio as gr
import numpy as np
from scipy.signal import resample_poly

import modelos

# Estilos: se añaden palabras clave en inglés al prompt para mejorar la calidad
ESTILOS = {
    "📷 Foto realista": "photorealistic, highly detailed, sharp focus, natural lighting, "
                        "high quality photo",
    "🎨 Arte digital": "digital art, highly detailed, vibrant colors, dramatic lighting, "
                       "concept art, artstation, masterpiece",
    "🖌️ Pintura al óleo": "oil painting, rich textures, visible brush strokes, "
                          "museum quality, masterpiece",
    "🌸 Anime": "anime style, studio ghibli, detailed illustration, vivid colors, clean lines",
    "🧊 Render 3D": "3d render, pixar style, octane render, soft lighting, highly detailed",
    "✏️ Sin estilo": "",
}
ESTILO_DEFECTO = "📷 Foto realista"


def preparar_audio(audio) -> np.ndarray:
    """(sr, ndarray de Gradio) -> mono float32 a 16 kHz, sin ffmpeg."""
    sr, datos = audio
    datos = np.asarray(datos)
    if np.issubdtype(datos.dtype, np.integer):
        datos = datos.astype(np.float32) / max(abs(np.iinfo(datos.dtype).min), np.iinfo(datos.dtype).max)
    else:
        datos = datos.astype(np.float32)
    if datos.ndim > 1:  # estéreo -> mono
        datos = datos.mean(axis=1)
    if sr != 16000:
        g = gcd(int(sr), 16000)
        datos = resample_poly(datos, 16000 // g, int(sr) // g).astype(np.float32)
    return np.ascontiguousarray(datos, dtype=np.float32)


def _generar(es, en, pasos, estilo):
    """Genera la imagen con SD-Turbo. Devuelve (es, prompt_final, imagen)."""
    extra = ESTILOS.get(estilo, "")
    prompt = f"{en}, {extra}" if extra else en
    try:
        gr.Info("Generando imagen con SD-Turbo (la primera vez descarga el modelo)...")
        return es, prompt, modelos.generar_imagen(prompt, pasos)
    except Exception as e:  # noqa: BLE001
        gr.Warning(f"No se pudo generar la imagen: {e}")
        return es, prompt, None


def desde_audio(audio, pasos, estilo):
    """Audio -> transcripción (ES) -> traducción fiel (EN) -> imagen."""
    if audio is None or len(audio[1]) == 0:
        gr.Warning("Graba o sube un audio antes de generar.")
        return "", "", None
    try:
        audio_16k = preparar_audio(audio)
        if len(audio_16k) < 1600:
            gr.Warning("El audio es demasiado corto. Intenta de nuevo.")
            return "", "", None
        gr.Info("Transcribiendo con Whisper (la primera vez descarga el modelo)...")
        es = modelos.transcribir_audio(audio_16k, traducir_a_ingles=False)
        # Whisper (task="translate") como respaldo; el traductor dedicado es más fiel
        en_whisper = modelos.transcribir_audio(audio_16k, traducir_a_ingles=True)
    except Exception as e:  # noqa: BLE001
        gr.Warning(f"No se pudo procesar el audio: {e}")
        return "", "", None
    if not es:
        gr.Warning("No se entendió nada en el audio. Habla más cerca del micrófono.")
        return "", "", None
    en = modelos.traducir_es_en(es)
    if en == es:  # el traductor falló -> usa la traducción de Whisper
        en = en_whisper or es
    return _generar(es, en, pasos, estilo)


def desde_texto(texto, idioma, pasos, estilo):
    """Texto escrito -> (traducción si está en español) -> imagen."""
    texto = (texto or "").strip()
    if not texto:
        gr.Warning("Escribe una idea antes de generar.")
        return "", "", None
    en = modelos.traducir_es_en(texto) if idioma == "Español" else texto
    return _generar(texto, en, pasos, estilo)


def agregar_al_album(album, imagen, transcripcion):
    if imagen is None:
        gr.Warning("Primero genera una imagen para poder agregarla al álbum.")
        return album
    album = list(album or [])
    album.append({"imagen": imagen, "descripcion": transcripcion or "Imagen generada con IA",
                  "origen": "voz"})
    gr.Info(f"¡Imagen agregada al álbum! Ahora tienes {len(album)} imagen(es).")
    return album


def crear_pestana(album: gr.State):
    """Construye la pestaña dentro de un gr.Blocks activo. `album` es el gr.State compartido."""
    with gr.Tab("🎤 Crear imágenes"):
        with gr.Row(equal_height=False):
            with gr.Column(scale=5, min_width=320):
                with gr.Group(elem_classes="tarjeta"):
                    gr.Markdown('<span class="paso">1</span>\n### Dime qué quieres ver')
                    with gr.Tabs():
                        with gr.Tab("🎙️ Con tu voz"):
                            audio = gr.Audio(sources=["microphone", "upload"], type="numpy",
                                             label="Graba o sube un audio en español")
                            b_audio = gr.Button("🎙️ Generar desde el audio", variant="primary",
                                                elem_classes="btn-grande")
                        with gr.Tab("✍️ Con texto"):
                            texto = gr.Textbox(label="Escribe tu idea", lines=3,
                                               placeholder="Ej.: un gato astronauta caminando "
                                                           "sobre la luna")
                            idioma = gr.Radio(["Español", "Inglés"], value="Español",
                                              label="Idioma del texto",
                                              info="Si escribes en español se traduce automáticamente")
                            b_texto = gr.Button("✍️ Generar desde el texto", variant="primary",
                                                elem_classes="btn-grande")
                    estilo = gr.Dropdown(list(ESTILOS), value=ESTILO_DEFECTO, label="🎨 Estilo de dibujo")
                    pasos = gr.Slider(1, 4, value=4, step=1, label="Calidad (pasos de generación)",
                                      info="Más pasos = más detalle, pero más lento")
                with gr.Group(elem_classes="tarjeta"):
                    gr.Markdown("### Lo que entendió la IA")
                    transcripcion = gr.Textbox(label="📝 Transcripción (español)", interactive=False)
                    prompt = gr.Textbox(label="🌐 Prompt final en inglés (traducción + estilo)", interactive=False)
            with gr.Column(scale=6, min_width=320):
                with gr.Group(elem_classes="tarjeta"):
                    gr.Markdown('<span class="paso">2</span>\n### Tu imagen')
                    imagen = gr.Image(show_label=False, type="pil", interactive=False,
                                      show_download_button=True, elem_id="img-gen")
                    agregar = gr.Button("➕ Agregar al álbum", variant="secondary",
                                        elem_classes="btn-grande")
        salidas = [transcripcion, prompt, imagen]
        b_audio.click(desde_audio, [audio, pasos, estilo], salidas, api_name="generar_desde_voz")
        texto.submit(desde_texto, [texto, idioma, pasos, estilo], salidas, api_name=False)
        b_texto.click(desde_texto, [texto, idioma, pasos, estilo], salidas, api_name="generar_desde_texto")
        agregar.click(agregar_al_album, [album, imagen, transcripcion], album,
                      api_name="agregar_voz_al_album")
