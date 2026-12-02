"""Tema y CSS compartidos (sin fuentes externas: funciona sin conexión)."""
import gradio as gr

TEMA = gr.themes.Soft(
    primary_hue="violet",
    secondary_hue="indigo",
    neutral_hue="slate",
    radius_size=gr.themes.sizes.radius_lg,
    font=[gr.themes.Font("-apple-system"), gr.themes.Font("BlinkMacSystemFont"),
          gr.themes.Font("Segoe UI"), "sans-serif"],
).set(
    button_primary_background_fill="linear-gradient(135deg,#7c3aed,#4f46e5)",
    button_primary_background_fill_hover="linear-gradient(135deg,#6d28d9,#4338ca)",
    button_primary_text_color="white",
    block_shadow="0 4px 18px rgba(79,70,229,.10)",
    block_border_width="1px",
    block_label_background_fill="transparent",
    block_label_text_color="*neutral_500",
    block_label_border_width="0px",
    block_label_shadow="none",
)

CSS = """
.gradio-container {max-width: 1240px !important; width: 100% !important; margin: auto !important;}
.gradio-container > .main, .gradio-container .main .wrap, .gradio-container .contain {max-width: 100% !important;}
.gradio-container *, .gradio-container *::before, .gradio-container *::after {box-sizing: border-box;}
html, body {overflow-x: hidden;}
#hero {
  background: linear-gradient(135deg,#4f46e5 0%,#7c3aed 55%,#db2777 100%);
  border-radius: 20px; padding: 28px 34px; color: #fff; margin-bottom: 8px;
  box-shadow: 0 10px 30px rgba(79,70,229,.35);
}
#hero h1 {color:#fff; margin:0 0 6px 0; font-size: 2rem; font-weight: 800;}
#hero p {color: rgba(255,255,255,.88); margin: 0; font-size: 1.02rem;}
#hero .chips {margin-top: 14px; display:flex; gap:8px; flex-wrap:wrap;}
#hero .chip {background: rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.3);
  padding: 4px 12px; border-radius: 999px; font-size: .82rem; backdrop-filter: blur(4px);}
.tarjeta {border-radius: 16px !important; padding: 6px 4px;}
.tarjeta h3 {margin-top: 0;}
.paso {display:inline-block; background:#ede9fe; color:#5b21b6; font-weight:700;
  border-radius: 999px; padding: 2px 11px; font-size:.8rem; margin-bottom:4px;}
.dark .paso {background:#3b2a7a; color:#ddd6fe;}
.btn-grande button, button.btn-grande {font-size: 1.02rem !important; padding: 12px 0 !important;
  font-weight: 600 !important;}
#marco {
  background: linear-gradient(145deg,#2b2140,#14101f); padding: 18px; border-radius: 22px;
  box-shadow: 0 18px 50px rgba(20,16,31,.45), inset 0 0 0 2px rgba(255,255,255,.08);
}
#marco .image-container, #marco img {border-radius: 12px;}
#leyenda {text-align:center; font-size: 1.15rem; padding: 10px 18px;}
#leyenda p {margin: 2px 0;}
.contador {text-align:center; opacity:.8;}
footer {display:none !important;}

/* ---- Diseño adaptable: alturas fluidas según la ventana ---- */
#img-gen, #img-gen .image-container, #img-gen .image-frame {height: clamp(240px, 52vh, 520px) !important;}
#img-gen img, #img-portarretrato img {object-fit: contain !important; max-width: 100%;}
#img-portarretrato, #img-portarretrato .image-container {height: clamp(260px, 58vh, 620px) !important;}
#galeria {height: clamp(260px, 52vh, 520px) !important;}
#marco {max-width: 100%; overflow: hidden;}
.gradio-container .row {flex-wrap: wrap;}
.gradio-container .row > .column {min-width: min(100%, 320px) !important;}
#controles .row > button {min-width: 120px !important;}

@media (max-width: 900px) {
  .gradio-container {padding-left: 10px !important; padding-right: 10px !important;}
  #hero {padding: 18px 18px; border-radius: 16px;}
  #hero h1 {font-size: 1.45rem;}
  #hero p {font-size: .93rem;}
  #marco {padding: 8px; border-radius: 16px;}
  #leyenda {font-size: 1rem; padding: 8px;}
}
@media (max-width: 520px) {
  #hero h1 {font-size: 1.2rem;}
  #hero .chip {font-size: .72rem; padding: 3px 9px;}
  .btn-grande button, button.btn-grande {font-size: .95rem !important;}
}
"""

ENCABEZADO = """
<div id="hero">
  <h1>🖼️ Portarretrato Digital con IA</h1>
  <p>Crea imágenes con tu voz, describe tus fotos y míralas en una presentación automática.</p>
  <div class="chips">
    <span class="chip">🎙️ Whisper</span><span class="chip">🎨 SD-Turbo</span>
    <span class="chip">👁️ BLIP</span><span class="chip">💻 100% local · {dispositivo}</span>
  </div>
</div>
"""

CSS += """
.gradio-container [data-testid="block-info"], .gradio-container label > span:first-child,
.gradio-container .label-wrap span {background: transparent !important; color: var(--body-text-color) !important;
  box-shadow: none !important; padding-left: 0 !important; font-weight: 600;}
.gradio-container .block-label, .gradio-container [data-testid="block-label"] {
  background: transparent !important; color: var(--body-text-color-subdued) !important; box-shadow: none !important; border: none !important;}
"""
