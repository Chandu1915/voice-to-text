
import os
import tempfile
import streamlit as st
from faster_whisper import WhisperModel

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="SpeakAI | Voice to Text",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- LANGUAGES ----------------
LANGUAGES = {
    "Auto Detect": None,
    "English": "en",
    "Hindi": "hi",
    "Telugu": "te",
    "Tamil": "ta",
    "Bengali": "bn",
    "Marathi": "mr",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Gujarati": "gu",
    "Urdu": "ur",
    "French": "fr",
    "Spanish": "es",
    "German": "de",
    "Japanese": "ja",
}

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

* {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0f172a, #1e1b4b, #312e81);
    color: white;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* HERO */
.hero {
    text-align: center;
    padding: 40px 20px;
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.13);
    border-radius: 25px;
    margin-bottom: 30px;
    backdrop-filter: blur(15px);
}

.hero-icon {
    font-size: 60px;
}

.hero h1 {
    font-size: 43px;
    font-weight: 800;
    color: white;
    margin: 5px 0;
}

.hero h1 span {
    color: #a78bfa;
}

.hero p {
    color: #cbd5e1;
    font-size: 15px;
}

.feature-row {
    display: flex;
    justify-content: center;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 20px;
}

.feature {
    background: rgba(167,139,250,0.15);
    color: #ddd6fe;
    padding: 8px 16px;
    border-radius: 25px;
    border: 1px solid rgba(167,139,250,0.25);
    font-size: 12px;
}

/* TITLES */
.section-title {
    color: #ddd6fe;
    font-size: 23px;
    font-weight: 700;
    margin: 25px 0 15px;
}

h1, h2, h3 {
    color: white !important;
}

label, .stMarkdown p {
    color: #e2e8f0 !important;
}

/* CARDS */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.13);
    border-radius: 18px;
    padding: 18px;
}

/* SELECT BOX */
.stSelectbox div[data-baseweb="select"] > div {
    background: #111827;
    color: white;
    border: 1px solid #6366f1;
    border-radius: 10px;
}

/* RADIO */
.stRadio label {
    color: white !important;
}

/* TEXT AREA */
.stTextArea textarea {
    background: #111827 !important;
    color: white !important;
    border: 1px solid #6366f1 !important;
    border-radius: 12px !important;
    font-size: 14px !important;
}

/* BUTTON */
.stButton button {
    width: 100%;
    height: 48px;
    background: linear-gradient(90deg, #7c3aed, #4f46e5);
    color: white;
    border: none;
    border-radius: 12px;
    font-size: 15px;
    font-weight: 700;
    transition: 0.3s;
}

.stButton button:hover {
    background: linear-gradient(90deg, #6d28d9, #4338ca);
    color: white;
    transform: translateY(-2px);
    border: none;
}

/* DOWNLOAD */
.stDownloadButton button {
    width: 100%;
    background: #059669;
    color: white;
    border: none;
    border-radius: 12px;
    height: 45px;
    font-weight: 600;
}

.stDownloadButton button:hover {
    background: #047857;
    color: white;
    border: none;
}

/* TABS */
.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
    background: rgba(255,255,255,0.06);
    padding: 10px;
    border-radius: 12px;
}

.stTabs [data-baseweb="tab"] {
    color: #ddd6fe;
    border-radius: 8px;
}

.stTabs [aria-selected="true"] {
    background: #6d28d9;
    color: white;
}

/* RESULT */
.result-card {
    background: rgba(124,58,237,0.15);
    border: 1px solid rgba(167,139,250,0.3);
    border-radius: 16px;
    padding: 20px;
    margin: 12px 0;
}

.result-label {
    color: #c4b5fd;
    font-size: 13px;
}

.result-value {
    color: white;
    font-size: 22px;
    font-weight: 700;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background: #111827;
}

[data-testid="stSidebar"] * {
    color: white;
}

/* FOOTER */
.footer {
    text-align: center;
    padding: 30px 0 5px;
    color: #94a3b8;
    font-size: 12px;
}

hr {
    border-color: rgba(255,255,255,0.15);
}

.stAlert {
    border-radius: 12px;
}

/* MOBILE */
@media(max-width: 600px) {
    .hero h1 {
        font-size: 32px;
    }

    .hero-icon {
        font-size: 45px;
    }

    .block-container {
        padding: 1rem;
    }
}
</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------
if "widget_key" not in st.session_state:
    st.session_state.widget_key = 0

if "result" not in st.session_state:
    st.session_state.result = None


def clear_audio():
    st.session_state.widget_key += 1
    st.session_state.result = None


# ---------------- LOAD WHISPER MODEL ----------------
@st.cache_resource(
    show_spinner="Downloading or loading Whisper model..."
)
def load_model(size):
    return WhisperModel(
        size,
        device="cpu",
        compute_type="int8"
    )


# ---------------- TIME FORMAT ----------------
def fmt_time(seconds):
    h, rem = divmod(int(seconds), 3600)
    m, s = divmod(rem, 60)
    ms = int((seconds - int(seconds)) * 1000)

    return f"{h:02}:{m:02}:{s:02},{ms:03}"


# ---------------- SRT CONVERSION ----------------
def to_srt(segments):
    lines = []

    for i, seg in enumerate(segments, 1):
        lines.append(
            f"{i}\n"
            f"{fmt_time(seg['start'])} --> "
            f"{fmt_time(seg['end'])}\n"
            f"{seg['text']}\n"
        )

    return "\n".join(lines)


# ---------------- SIDEBAR ----------------
with st.sidebar:

    st.markdown("## ⚙️ Settings")
    st.markdown("---")

    size = st.selectbox(
        "🧠 Whisper Model",
        ["tiny", "base", "small", "medium"],
        index=1,
        help="Larger models generally provide better accuracy but require more resources."
    )

    lang_name = st.selectbox(
        "🌐 Select Language",
        list(LANGUAGES.keys())
    )

    task = st.radio(
        "📝 Processing Mode",
        ["Transcribe", "Translate to English"]
    )

    st.markdown("---")

    st.markdown("### 💡 Model Information")

    st.info("""
    **Whisper AI**

    - Automatic speech recognition
    - Multiple languages
    - Speech translation
    - Timestamp generation
    """)

    st.markdown("---")

    st.caption("Powered by Faster-Whisper")
    st.caption("No API key required")


# ---------------- HERO SECTION ----------------
st.markdown("""
<div class="hero">
    <div class="hero-icon">🎙️</div>
    <h1>Speak<span>AI</span></h1>
    <p>Transform your voice into accurate text using Artificial Intelligence.</p>

    <div class="feature-row">
        <span class="feature">🌍 90+ Languages</span>
        <span class="feature">🎤 Live Recording</span>
        <span class="feature">🧠 Whisper AI</span>
        <span class="feature">📄 SRT Export</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ---------------- INPUT SECTION ----------------
st.markdown(
    '<div class="section-title">📤 Upload or Record Audio</div>',
    unsafe_allow_html=True
)

key = st.session_state.widget_key

tab_upload, tab_record = st.tabs([
    "📁 Upload Audio",
    "🎤 Record Voice"
])

audio = None

with tab_upload:

    with st.container(border=True):

        uploaded_audio = st.file_uploader(
            "Choose an audio file",
            type=["mp3", "wav", "m4a", "ogg", "flac", "webm", "mp4"],
            key=f"upload_{key}"
        )

        if uploaded_audio:
            audio = uploaded_audio


with tab_record:

    with st.container(border=True):

        recorded_audio = st.audio_input(
            "Click below to record your voice",
            key=f"record_{key}"
        )

        if recorded_audio:
            audio = recorded_audio


# ---------------- AUDIO PROCESSING ----------------
if audio is not None:

    audio_id = f"{getattr(audio, 'name', 'recording')}_{audio.size}"

    st.markdown(
        '<div class="section-title">🎧 Audio Preview</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.audio(audio)

        st.caption(f"Audio size: {audio.size / 1024:.2f} KB")

        col1, col2 = st.columns(2)

        convert = col1.button(
            "📝 Convert to Text",
            type="primary",
            use_container_width=True
        )

        col2.button(
            "🗑️ Clear / New Audio",
            on_click=clear_audio,
            use_container_width=True
        )

    # ---------------- TRANSCRIPTION ----------------
    if convert:

        suffix = os.path.splitext(
            getattr(audio, "name", "") or ""
        )[1] or ".wav"

        path = None

        try:
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=suffix
            ) as tmp:

                tmp.write(audio.getvalue())
                path = tmp.name

            model = load_model(size)

            with st.spinner(
                "🎧 AI is processing your audio... Please wait."
            ):

                segments_iter, info = model.transcribe(
                    path,
                    language=LANGUAGES[lang_name],
                    task=(
                        "translate"
                        if task.startswith("Translate")
                        else "transcribe"
                    ),
                    beam_size=5,
                    vad_filter=True
                )

                segments = [
                    {
                        "start": s.start,
                        "end": s.end,
                        "text": s.text.strip()
                    }
                    for s in segments_iter
                ]

            st.session_state.result = {
                "audio_id": audio_id,
                "text": " ".join(
                    s["text"] for s in segments
                ),
                "segments": segments,
                "language": info.language,
                "prob": info.language_probability,
                "duration": info.duration,
                "task": task
            }

            if not segments:
                st.warning("No speech was detected in this audio.")

            else:
                st.success("Speech successfully converted into text!")

        except Exception as e:

            st.session_state.result = None

            st.error(
                f"Transcription failed: {e}. "
                "Please check the audio format and try again."
            )

        finally:
            if path and os.path.exists(path):
                os.remove(path)


    # ---------------- SHOW RESULTS ----------------
    result = st.session_state.result

    if result and result["audio_id"] == audio_id:

        st.markdown(
            '<div class="section-title">📊 Recognition Results</div>',
            unsafe_allow_html=True
        )

        with st.container(border=True):

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "🌐 Detected Language",
                result["language"].upper()
            )

            col2.metric(
                "🎯 Language Confidence",
                f"{result['prob'] * 100:.1f}%"
            )

            col3.metric(
                "⏱️ Duration",
                f"{result['duration']:.1f}s"
            )

        # ---------------- TRANSCRIPT ----------------
        st.markdown(
            '<div class="section-title">📝 Your Transcript</div>',
            unsafe_allow_html=True
        )

        with st.container(border=True):

            st.markdown("### 📄 Recognized Text")

            st.text_area(
                "Transcript",
                result["text"],
                height=220,
                key=f"transcript_{key}_{audio_id}"
            )

            st.caption(
                f"Total characters: {len(result['text'])}"
            )

        # ---------------- TIMESTAMPS ----------------
        st.markdown(
            '<div class="section-title">⏱️ Audio Timestamps</div>',
            unsafe_allow_html=True
        )

        with st.expander("View timestamp details"):

            for segment in result["segments"]:

                st.write(
                    f"`[{segment['start']:6.1f}s → "
                    f"{segment['end']:6.1f}s]` "
                    f"{segment['text']}"
                )

        # ---------------- DOWNLOAD ----------------
        st.markdown(
            '<div class="section-title">⬇️ Download Your Files</div>',
            unsafe_allow_html=True
        )

        with st.container(border=True):

            col1, col2 = st.columns(2)

            col1.download_button(
                "📄 Download TXT",
                data=result["text"],
                file_name="transcript.txt",
                mime="text/plain",
                use_container_width=True
            )

            col2.download_button(
                "🎬 Download SRT",
                data=to_srt(result["segments"]),
                file_name="subtitles.srt",
                mime="text/plain",
                use_container_width=True
            )

else:

    st.info(
        "👆 Upload an audio file or record your voice to get started."
    )


# ---------------- FOOTER ----------------
st.markdown("""
<hr>
<div class="footer">
    <p>🎙️ SpeakAI - Voice to Text Converter</p>
    <p>Built with ❤️ using Python, Streamlit & Faster-Whisper</p>
    <p>© 2026 SpeakAI | All Rights Reserved</p>
</div>
""", unsafe_allow_html=True)

