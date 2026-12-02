"""Detección de dispositivo y carga perezosa de los 3 modelos de IA.

Cada modelo se descarga/carga SOLO la primera vez que se usa, para no
agotar los 8 GB de RAM de una Mac M2.
"""
import re
import threading

import numpy as np
import torch

_candado = threading.Lock()
_cache = {}

ID_WHISPER = "openai/whisper-base"
ID_SD = "stabilityai/sd-turbo"
ID_BLIP = "Salesforce/blip-image-captioning-base"
ID_TRADUCTOR = "Helsinki-NLP/opus-mt-es-en"  # auxiliar ligero (~300 MB) para traducir texto


def obtener_dispositivo() -> str:
    """'mps' si está disponible (Apple Silicon), si no 'cpu'."""
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


DISPOSITIVO = obtener_dispositivo()


def _liberar_cache():
    if DISPOSITIVO == "mps":
        torch.mps.empty_cache()


# ---------------------------------------------------------------- Whisper
def obtener_whisper():
    """openai/whisper-base (pipeline de reconocimiento de voz)."""
    with _candado:
        if "whisper" not in _cache:
            from transformers import pipeline

            _cache["whisper"] = pipeline(
                "automatic-speech-recognition",
                model=ID_WHISPER,
                device=DISPOSITIVO,
                dtype=torch.float32,
            )
        return _cache["whisper"]


def transcribir_audio(audio_16k: np.ndarray, traducir_a_ingles: bool = False) -> str:
    """Whisper sobre audio mono float32 a 16 kHz.

    traducir_a_ingles=False -> transcribe en español.
    traducir_a_ingles=True  -> task="translate" (español -> inglés).
    """
    asr = obtener_whisper()
    kwargs = {"task": "translate" if traducir_a_ingles else "transcribe",
              "language": "spanish"}
    resultado = asr(
        {"raw": audio_16k, "sampling_rate": 16000},
        chunk_length_s=30,
        generate_kwargs=kwargs,
    )
    return resultado["text"].strip()


# ---------------------------------------------------------------- Traductor ES->EN
def obtener_traductor():
    """Modelo auxiliar ligero para traducir texto español -> inglés fielmente."""
    with _candado:
        if "mt" not in _cache:
            from transformers import MarianMTModel, MarianTokenizer

            tok = MarianTokenizer.from_pretrained(ID_TRADUCTOR)
            mod = MarianMTModel.from_pretrained(ID_TRADUCTOR).to(DISPOSITIVO).eval()
            _cache["mt"] = (tok, mod)
        return _cache["mt"]


_ORDEN = re.compile(
    r"^\s*(por favor[, ]*)?((puedes|podrías|podrias|quiero que)\s+)?"
    r"(dibuja(me|r)?|dibújame|genera(me|r)?|crea(me|r)?|haz(me)?|hacer|pinta(me|r)?|"
    r"muestra(me)?|muéstrame|imagina|quiero ver|quiero)\s+"
    r"((una|un)\s+(imagen|dibujo|foto|ilustración|ilustracion|pintura)\s+(de|del)\s+)?",
    re.IGNORECASE)


def limpiar_orden(texto: str) -> str:
    """Quita verbos de orden ('dibuja un avión' -> 'un avión') para que no se traduzcan."""
    limpio = _ORDEN.sub("", texto).strip(" .,")
    return limpio or texto


def traducir_es_en(texto: str) -> str:
    """Traduce texto en español a inglés. Si falla, devuelve el texto original."""
    texto = limpiar_orden(texto)
    try:
        tok, mod = obtener_traductor()
        ent = tok([texto], return_tensors="pt", truncation=True, max_length=128).to(DISPOSITIVO)
        with torch.inference_mode():
            sal = mod.generate(**ent, max_new_tokens=96, num_beams=4)
        return tok.decode(sal[0], skip_special_tokens=True).strip() or texto
    except Exception as e:  # noqa: BLE001
        print(f"[modelos] Traducción falló ({e}); se usa el texto original.")
        return texto


# ---------------------------------------------------------------- SD-Turbo
def _imagen_valida(imagen) -> bool:
    a = np.asarray(imagen, dtype=np.float32)
    return bool(np.isfinite(a).all() and a.std() > 1.0)


def obtener_sd_turbo():
    """stabilityai/sd-turbo. En mps intenta float16; si falla usa float32."""
    with _candado:
        if "sd" in _cache:
            return _cache["sd"]
        from diffusers import AutoPipelineForText2Image

        intentos = [torch.float16, torch.float32] if DISPOSITIVO == "mps" else [torch.float32]
        ultimo_error = None
        for dtype in intentos:
            pipe = None
            try:
                pipe = AutoPipelineForText2Image.from_pretrained(
                    ID_SD, torch_dtype=dtype, variant="fp16" if dtype == torch.float16 else None
                )
                pipe = pipe.to(DISPOSITIVO)
                pipe.enable_attention_slicing()
                pipe.set_progress_bar_config(disable=True)
                if dtype == torch.float16:
                    # Prueba rápida: fp16 en mps a veces produce imágenes negras/NaN
                    prueba = pipe("a red apple", num_inference_steps=1, guidance_scale=0.0,
                                  height=256, width=256).images[0]
                    if not _imagen_valida(prueba):
                        raise RuntimeError("float16 produjo una imagen inválida")
                _cache["sd"] = pipe
                _cache["sd_dtype"] = str(dtype)
                return pipe
            except Exception as e:  # noqa: BLE001
                ultimo_error = e
                print(f"[modelos] SD-Turbo con {dtype} falló ({e}); probando alternativa...")
                del pipe
                _liberar_cache()
        raise RuntimeError(f"No se pudo cargar SD-Turbo: {ultimo_error}")


def mejorar_nitidez(imagen, tam: int = 1024):
    """Escala con Lanczos y afina ligeramente (la generación nativa es 512x512)."""
    from PIL import Image, ImageFilter

    grande = imagen.resize((tam, tam), Image.LANCZOS)
    return grande.filter(ImageFilter.UnsharpMask(radius=2, percent=35, threshold=2))


def generar_imagen(prompt: str, pasos: int = 4, mejorar: bool = True):
    """Texto (inglés) -> imagen PIL con SD-Turbo (512x512; 1024 si mejorar=True)."""
    pipe = obtener_sd_turbo()
    pasos = int(max(1, min(4, pasos)))
    with torch.inference_mode():
        imagen = pipe(prompt, num_inference_steps=pasos, guidance_scale=0.0,
                      height=512, width=512).images[0]
    _liberar_cache()
    return mejorar_nitidez(imagen) if mejorar else imagen


# ---------------------------------------------------------------- BLIP
def obtener_blip():
    """Salesforce/blip-image-captioning-base -> (procesador, modelo)."""
    with _candado:
        if "blip" not in _cache:
            from transformers import BlipForConditionalGeneration, BlipProcessor

            proc = BlipProcessor.from_pretrained(ID_BLIP)
            modelo = BlipForConditionalGeneration.from_pretrained(
                ID_BLIP, dtype=torch.float32
            ).to(DISPOSITIVO)
            modelo.eval()
            _cache["blip"] = (proc, modelo)
        return _cache["blip"]


def describir_imagen(imagen) -> str:
    """Descripción (en inglés) de una imagen PIL con BLIP."""
    proc, modelo = obtener_blip()
    entradas = proc(images=imagen.convert("RGB"), return_tensors="pt").to(DISPOSITIVO)
    with torch.inference_mode():
        salida = modelo.generate(**entradas, max_new_tokens=40, num_beams=3)
    return proc.decode(salida[0], skip_special_tokens=True).strip()
