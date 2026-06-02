import streamlit as st
import yt_dlp
import os
import whisper
import google.generativeai as genai

# --- KONFIGURASI APLIKASI ---
st.set_page_config(page_title="Auto Konten Creator", page_icon="🎙️")

st.title("🎙️ Auto Content Creator")
st.write("Masukkan URL video untuk transkrip dan ubah menjadi konten baru.")

# --- KONFIGURASI API ---
api_key = st.sidebar.text_input("Masukkan Google Gemini API Key", type="password")
model_gemini_ver = st.sidebar.selectbox("Pilih Model AI:", ["gemini-1.5-flash", "gemini-1.5-pro"])

@st.cache_resource
def load_whisper():
    return whisper.load_model("base")

model_whisper = load_whisper()

def download_audio(url):
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}],
        'outtmpl': 'input_audio.%(ext)s',
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return "input_audio.mp3"

def transkripsi_audio(audio_path, language):
    # Jika pilih 'auto', Whisper akan mendeteksi bahasa sendiri
    lang_param = None if language == "Auto" else language
    result = model_whisper.transcribe(audio_path, language=lang_param)
    return result["text"]

def transform_konten(transkrip, target_format, api_key, model_ver):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_ver)
    prompt = f"Ubah teks berikut menjadi format {target_format} yang menarik, informatif, dan memiliki potensi viral tinggi:\n\n{transkrip}"
    response = model.generate_content(prompt)
    return response.text

# --- ANTARMUKA APLIKASI ---
url = st.text_input("Masukkan URL YouTube/TikTok:")
lang_opt = st.selectbox("Bahasa Video:", ["Auto", "id", "en"])
format_konten = st.selectbox("Pilih Format:", ["Artikel", "Thread Twitter", "Caption Instagram", "Naskah Video"])

if st.button("Proses Konten"):
    if not api_key:
        st.error("Mohon masukkan API Key terlebih dahulu!")
    elif url:
        with st.spinner("Sedang memproses..."):
            try:
                audio_file = download_audio(url)
                st.write("✅ Audio berhasil diunduh.")
                
                teks = transkripsi_audio(audio_file, lang_opt)
                st.text_area("Hasil Transkrip:", teks, height=200)
                
                hasil = transform_konten(teks, format_konten, api_key, model_gemini_ver)
                st.subheader("Hasil Konten Baru:")
                st.markdown(hasil)
                
                st.download_button(
                    label="Download Hasil Konten",
                    data=hasil,
                    file_name=f"konten_{format_konten.lower().replace(' ', '_')}.txt",
                    mime="text/plain"
                )
                
                if os.path.exists(audio_file):
                    os.remove(audio_file)
            except Exception as e:
                st.error(f"Terjadi kesalahan: {e}")
    else:
        st.warning("Masukkan URL terlebih dahulu.")

st.sidebar.markdown("---")
st.sidebar.write("### Panduan:")
st.sidebar.write("1. Pastikan `ffmpeg` terinstal.")
st.sidebar.write("2. Jalankan: `streamlit run transkrip_konten.py`")