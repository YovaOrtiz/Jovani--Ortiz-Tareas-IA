"""Portarretrato Digital con IA — une las pestañas y lanza la app."""
import gradio as gr

import album_portarretrato
import estilos
import modelos
import voz_a_imagen


def construir_app() -> gr.Blocks:
    with gr.Blocks(title="Portarretrato Digital con IA", theme=estilos.TEMA, fill_width=True,
                   css=estilos.CSS) as demo:
        gr.HTML(estilos.ENCABEZADO.replace("{dispositivo}", modelos.DISPOSITIVO.upper()))
        # Contrato compartido: lista de {"imagen": PIL, "descripcion": str, "origen": "voz"|"foto"}
        album = gr.State([])
        voz_a_imagen.crear_pestana(album)
        album_portarretrato.crear_pestana_fotos(album)
        album_portarretrato.crear_pestana_portarretrato(album)
    return demo


if __name__ == "__main__":
    construir_app().launch()
