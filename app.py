import streamlit as st
import os
from groq import Groq
from dotenv import load_dotenv
from database import init_db, save_message, get_history
from gtts import gTTS

# Učitavanje okruženja
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Inicijalizacija baze
init_db()

# Podešavanje izgleda
st.set_page_config(layout="wide")
st.title("🇩🇪 Nemački Asistent (A1 - C2)")

# --- SIDEBAR: Nivoi i Plan ---
level = st.sidebar.selectbox("Izaberi svoj nivo:", ["A1", "A2", "B1", "B2", "C1", "C2"])
st.sidebar.markdown("---")
st.sidebar.title(f"Plan za nivo {level}")
planovi = {
    "A1": ["Predstavljanje", "Hrana i piće", "Porodica"],
    "A2": ["Opisivanje dana", "U gradu", "Hobi"],
    "B1": ["Prošlost i planovi", "Izražavanje mišljenja", "Putovanja"],
    "B2": ["Debata", "Poslovni nemački", "Kultura"],
    "C1": ["Analiza tekstova", "Složeni dijalog", "Argumentacija"],
    "C2": ["Filozofske teme", "Napredna debata", "Akademski stil"]
}
for tema in planovi.get(level, ["Opšta konverzacija"]):
    st.sidebar.checkbox(tema)

# --- LOGIKA: Definisanje prompta prema nivou ---
system_prompt = f"""
Ti si strog ali ljubazan učitelj nemačkog jezika. Učenik je na nivou {level}.
Pravila:
- A1/A2: Budi jednostavan, koristi osnovne reči.
- B1/B2: Koristi složenije rečenice, ispravljaj nijanse.
- C1/C2: Razgovaraj kao sa izvornim govornikom, koristi napredan stil.
Tvoj zadatak:
1. Ispravi gramatiku i vokabular u korisnikovoj rečenici.
2. Odgovori na korisnikovu poruku da bi se dijalog nastavio.
3. Ako je nivo visok, postavi izazovno pitanje.
"""

# --- GLAVNI DEO: Audio unos ---
audio_value = st.audio_input("Klikni mikrofon i reci nešto na nemačkom")

if audio_value:
    with st.spinner('Prepoznajem govor...'):
        transcription = client.audio.transcriptions.create(
            file=("audio.wav", audio_value.read()),
            model="whisper-large-v3"
        )
        user_text = transcription.text
        st.write(f"**Ti si rekao:** {user_text}")

    with st.spinner('Učitelj analizira...'):
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": system_prompt}] 
                     + get_history() 
                     + [{"role": "user", "content": user_text}]
        )
        msg = response.choices[0].message.content
        
        save_message("user", user_text)
        save_message("assistant", msg)
        
        # Audio odgovor
        tts = gTTS(text=msg, lang='de')
        tts.save("odgovor.mp3")
        st.audio("odgovor.mp3")
        st.markdown("### 📝 Ispravka i odgovor:")
        st.write(msg)
