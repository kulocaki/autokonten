import streamlit as st
import yt_dlp
import os
import whisper
from groq import Groq

# --- KONFIGURASI APLIKASI ---
st.set_page_config(page_title="Auto Konten Creator", page_icon="🎙️")
st.title("🎙️ Auto Content Creator (Groq Version)")

# --- MANAJEMEN API KEY ---
if 'api_key' not in st.session_state:
    st.session_state.api_key = ""

st.sidebar.subheader("Konfigurasi API")
api_input = st.sidebar.text_input("Masukkan Groq API Key", type="password", value=st.session_state.api_key)
if st.sidebar.button("Simpan API Key"):
    st.session_state.api_key = api_input
    st.sidebar.success("API Key disimpan!")

model_ver = st.sidebar.selectbox("Pilih Model:", ["llama3-8b-8192", "mixtral-8x7b-32768"])

@st.cache_resource
def load_whisper():
    return whisper.load_model("base")

model_whisper = load_whisper()

def download_audio(url):
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}],
        'outtmpl': 'input_audio.%(ext)s',
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'noplaylist': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return "input_audio.mp3"

def transkripsi_audio(audio_path):
    result = model_whisper.transcribe(audio_path, language="id")
    return result["text"]

def transform_konten(transkrip, target_format, api_key, model_ver):
    client = Groq(api_key=api_key)
    prompt = f"Ubah teks berikut menjadi format {target_format} yang menarik dan viral:\n\n{transkrip}"
    
    chat_completion = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model=model_ver,
    )
    return chat_completion.choices[0].message.content

# --- ANTARMUKA ---
url = st.text_input("Masukkan URL YouTube/TikTok:")
format_konten = st.selectbox("Pilih Format:", ["Artikel", "Thread Twitter", "Caption Instagram", "Naskah Video"])

if st.button("Proses Konten"):
    if not st.session_state.api_key:
        st.error("Mohon masukkan dan simpan API Key terlebih dahulu!")
    elif url:
        with st.spinner("Sedang memproses..."):
            try:
                audio_file = download_audio(url)
                teks = transkripsi_audio(audio_file)
                st.text_area("Hasil Transkrip:", teks, height=200)
                
                hasil = transform_konten(teks, format_konten, st.session_state.api_key, model_ver)
                st.subheader("Hasil Konten Baru:")
                st.markdown(hasil)
                
                st.download_button("Download Hasil", hasil, file_name="konten.txt")
                if os.path.exists(audio_file): os.remove(audio_file)
            except Exception as e:
                st.error(f"Error: {e}")