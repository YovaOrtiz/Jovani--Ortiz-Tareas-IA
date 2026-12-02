"""Integrante B — Pestañas "Mis fotos" y "Portarretrato"."""
import gradio as gr
from PIL import Image

import modelos

TXT_VACIO = "📭 El álbum está vacío. Agrega fotos o crea imágenes con tu voz."


def _galeria(album):
    return [(a["imagen"], f'{"🎤" if a["origen"] == "voz" else "📷"} {a["descripcion"]}')
            for a in (album or [])]


# ------------------------------------------------------------ Mis fotos
def agregar_fotos(archivos, album):
    if not archivos:
        gr.Warning("Sube al menos una foto primero.")
        return album
    album = list(album or [])
    nuevas = 0
    gr.Info("Describiendo fotos con BLIP (la primera vez descarga el modelo)...")
    for ruta in archivos:
        try:
            ruta = getattr(ruta, "name", ruta)
            img = Image.open(ruta).convert("RGB")
            img.thumbnail((768, 768))  # ahorra RAM
            desc = modelos.describir_imagen(img)
            album.append({"imagen": img, "descripcion": desc, "origen": "foto"})
            nuevas += 1
        except Exception as e:  # noqa: BLE001
            gr.Warning(f"No se pudo procesar una de las fotos: {e}")
    if nuevas:
        gr.Info(f"Se agregaron {nuevas} foto(s). Total en el álbum: {len(album)}.")
    return album


def vaciar_album(album):
    if not album:
        gr.Info("El álbum ya está vacío.")
    return []


def _contador(album):
    n = len(album or [])
    return f"**{n}** imagen(es) en el álbum" if n else "Tu álbum está vacío por ahora"


def crear_pestana_fotos(album: gr.State):
    with gr.Tab("📷 Mis fotos"):
        with gr.Row(equal_height=False):
            with gr.Column(scale=4, min_width=320):
                with gr.Group(elem_classes="tarjeta"):
                    gr.Markdown('<span class="paso">1</span>\n### Sube tus fotos\n'
                                "BLIP escribirá una descripción de cada una.")
                    archivos = gr.File(label="Arrastra tus fotos aquí", file_count="multiple",
                                       file_types=["image"], height=200)
                    subir = gr.Button("📥 Describir y agregar al álbum", variant="primary",
                                      elem_classes="btn-grande")
                    vaciar = gr.Button("🗑️ Vaciar álbum", variant="stop")
            with gr.Column(scale=7, min_width=320):
                with gr.Group(elem_classes="tarjeta"):
                    gr.Markdown('<span class="paso">2</span>\n### Tu álbum')
                    cuenta = gr.Markdown(_contador([]), elem_classes="contador")
                    galeria = gr.Gallery(show_label=False, columns=[1, 2, 3], elem_id="galeria",
                                         object_fit="cover", preview=False)
        subir.click(agregar_fotos, [archivos, album], album, api_name="agregar_fotos")
        vaciar.click(vaciar_album, album, album, api_name="vaciar_album")
        album.change(_galeria, album, galeria)
        album.change(_contador, album, cuenta)


# ------------------------------------------------------------ Portarretrato
def _mostrar(album, i):
    if not album:
        return None, TXT_VACIO
    i = i % len(album)
    a = album[i]
    icono = "🎤" if a["origen"] == "voz" else "📷"
    return a["imagen"], f'{icono} **{a["descripcion"]}**  \n_({i + 1} de {len(album)})_'


def _mover(album, i, paso):
    if not album:
        gr.Warning("El álbum está vacío. Agrega fotos primero.")
        return 0, None, TXT_VACIO
    i = (i + paso) % len(album)
    return (i, *_mostrar(album, i))


def tick(album, i, reproduciendo):
    if not album or not reproduciendo:
        return i, *_mostrar(album, i)
    return _mover(album, i, 1)


def anterior(album, i):
    return _mover(album, i, -1)


def siguiente(album, i):
    return _mover(album, i, 1)


def pausar(album, reproduciendo):
    if not album:
        gr.Warning("El álbum está vacío. Agrega fotos primero.")
        return False, "⏸️ Pausar", gr.Timer(active=False)
    reproduciendo = not reproduciendo
    etiqueta = "⏸️ Pausar" if reproduciendo else "▶️ Reanudar"
    return reproduciendo, etiqueta, gr.Timer(active=reproduciendo)


def cambiar_velocidad(segundos):
    return gr.Timer(value=float(segundos))


def refrescar(album, i):
    i = 0 if not album else min(i, len(album) - 1)
    return (i, *_mostrar(album, i))


def crear_pestana_portarretrato(album: gr.State):
    with gr.Tab("🖼️ Portarretrato"):
        indice = gr.State(0)
        reproduciendo = gr.State(True)
        timer = gr.Timer(5.0, active=True)
        with gr.Column(elem_id="marco"):
            imagen = gr.Image(show_label=False, type="pil", interactive=False,
                              elem_id="img-portarretrato", show_download_button=False, show_fullscreen_button=True,
                              container=False)
        descripcion = gr.Markdown(TXT_VACIO, elem_id="leyenda")
        with gr.Group(elem_classes="tarjeta", elem_id="controles"):
            with gr.Row():
                b_ant = gr.Button("⏮️ Anterior", scale=1)
                b_pausa = gr.Button("⏸️ Pausar", variant="primary", scale=1)
                b_sig = gr.Button("Siguiente ⏭️", scale=1)
            velocidad = gr.Slider(2, 15, value=5, step=1, label="⏱️ Segundos por imagen")
        salidas = [indice, imagen, descripcion]
        timer.tick(tick, [album, indice, reproduciendo], salidas, api_name="tick")
        b_ant.click(anterior, [album, indice], salidas, api_name="anterior")
        b_sig.click(siguiente, [album, indice], salidas, api_name="siguiente")
        b_pausa.click(pausar, [album, reproduciendo], [reproduciendo, b_pausa, timer],
                      api_name="pausar")
        velocidad.change(cambiar_velocidad, velocidad, timer, api_name="velocidad")
        album.change(refrescar, [album, indice], salidas)
