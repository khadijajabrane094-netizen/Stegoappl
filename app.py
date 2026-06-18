# app.py
from PIL import Image
import streamlit as st
import streamlit.components.v1 as components
import time

# --- إعدادات الصفحة ---
st.set_page_config(
    page_title="🛡️ StegoApp",
    page_icon="🔒",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# --- إخفاء عناصر Streamlit الافتراضية ---
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stApp {background: transparent;}
</style>
""", unsafe_allow_html=True)

# --- دوال الستيغانوغرافيا ---
def text_to_binary(text):
    return ''.join(format(ord(char), '08b') for char in text)

def binary_to_text(binary_data):
    parts = [binary_data[i:i+8] for i in range(0, len(binary_data), 8)]
    text = ""
    for part in parts:
        if len(part) == 8:
            text += chr(int(part, 2))
    return text

def encode_image(pil_img, secret_text):
    img = pil_img.convert('RGB')
    pixels = img.load()
    binary_secret = text_to_binary(secret_text + "$$$")
    data_index = 0
    data_len = len(binary_secret)
    width, height = img.size
    
    max_chars = (width * height * 3) // 8 - 3
    if len(secret_text) > max_chars:
        raise ValueError(f"⚠️ Message trop long! Max: {max_chars} caractères")
    
    for x in range(width):
        for y in range(height):
            r, g, b = pixels[x, y]
            if data_index < data_len:
                r = (r & 254) | int(binary_secret[data_index])
                data_index += 1
            if data_index < data_len:
                g = (g & 254) | int(binary_secret[data_index])
                data_index += 1
            if data_index < data_len:
                b = (b & 254) | int(binary_secret[data_index])
                data_index += 1
            pixels[x, y] = (r, g, b)
            if data_index >= data_len: break
        if data_index >= data_len: break
    return img

def decode_image(pil_img):
    pixels = pil_img.load()
    binary_data = ""
    width, height = pil_img.size
    for x in range(width):
        for y in range(height):
            r, g, b = pixels[x, y]
            binary_data += str(r & 1)
            binary_data += str(g & 1)
            binary_data += str(b & 1)
    full_text = binary_to_text(binary_data)
    if "$$$" in full_text:
        return full_text.split("$$$")[0]
    return None

# --- CSS ---
try:
    with open("style.css", "r", encoding="utf-8") as css_file:
        css_content = css_file.read()
    with open("script.js", "r", encoding="utf-8") as js_file:
        js_content = js_file.read()
    
    html_template = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>{css_content}</style>
    </head>
    <body>
        <div class="phone-frame">
            <div class="app-header">
                <div class="logo">
                    <div class="logo-icon">🛡️</div>
                    <span class="logo-text">StegoApp</span>
                </div>
            </div>
            <div class="main-content">
                <div class="card">
                    <div class="card-title">⚡ Système de Stéganographie LSB</div>
                    <p style="color: rgba(255,255,255,0.6); font-size: 13px; margin-top: 4px;">
                        Cachez et extrayez des messages dans les images
                    </p>
                    <button class="btn-primary" id="btn-interactif" style="margin-top: 12px;">
                        🔒 Initialiser le Protocol
                    </button>
                </div>
            </div>
        </div>
        <script>{js_content}</script>
    </body>
    </html>
    """
    components.html(html_template, height=350)
except FileNotFoundError:
    st.error("⚠️ Fichiers style.css ou script.js introuvables!")

# --- Interface ---
st.markdown("---")

tab1, tab2 = st.tabs(["🔒 Cacher un Message", "🔓 Extraire un Message"])

with tab1:
    st.markdown("### 📤 Téléchargez votre image")
    fichier = st.file_uploader("", type=["jpg", "jpeg", "png"], key="enc", label_visibility="collapsed")
    
    if fichier:
        img = Image.open(fichier)
        col1, col2 = st.columns([1, 1])
        with col1:
            st.image(img, width=200)
        with col2:
            st.markdown(f"**📐 Dimensions:** {img.size[0]} x {img.size[1]}")
            max_car = (img.size[0] * img.size[1] * 3) // 8 - 3
            st.markdown(f"**✏️ Capacité max:** {max_car} caractères")
        
        texte = st.text_area("💬 Message secret:", placeholder="Tapez votre message ici...")
        
        if st.button("🔒 Cacher le message", use_container_width=True):
            if texte:
                try:
                    with st.spinner("⏳ Encodage en cours..."):
                        img_encoded = encode_image(img, texte)
                        img_encoded.save("stego_output.png", "PNG")
                    st.success("✅ Message caché avec succès!")
                    with open("stego_output.png", "rb") as f:
                        st.download_button(
                            "📥 Télécharger l'image",
                            data=f,
                            file_name="stego_image.png",
                            mime="image/png",
                            use_container_width=True
                        )
                except Exception as e:
                    st.error(str(e))
            else:
                st.warning("⚠️ Entrez un message!")

with tab2:
    st.markdown("### 📥 Téléchargez l'image stéganographiée")
    fichier_stego = st.file_uploader("", type=["png"], key="dec", label_visibility="collapsed")
    
    if fichier_stego:
        img_stego = Image.open(fichier_stego)
        st.image(img_stego, width=200)
        
        if st.button("🔓 Extraire le message", use_container_width=True):
            with st.spinner("⏳ Extraction..."):
                time.sleep(0.5)
                result = decode_image(img_stego)
                if result:
                    st.success(f"📩 Message: **{result}**")
                else:
                    st.error("❌ Aucun message caché trouvé!")

# --- Footer ---
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: rgba(255,255,255,0.2); font-size: 12px; padding: 10px;">
    🛡️ StegoApp v2.0 — Projet de Soutenance 2026
</div>
""", unsafe_allow_html=True)