
import streamlit as st
from deep_translator import MyMemoryTranslator
import streamlit.components.v1 as components
import json

st.set_page_config(
    page_title="Language Translation Tool",
    page_icon="🌍",
    layout="centered"
)

languages = {
    "English": "en-GB",
    "Hindi": "hi-IN",
    "French": "fr-FR",
    "Spanish": "es-ES",
    "German": "de-DE",
    "Japanese": "ja-JP",
    "Chinese": "zh-CN",
    "Arabic": "ar-SA",
    "Russian": "ru-RU",
    "Bengali": "bn-IN",
    "Tamil": "ta-IN",
    "Telugu": "te-IN",
    "Marathi": "mr-IN",
    "Gujarati": "gu-IN",
    "Punjabi": "pa-IN",
    "Urdu": "ur-PK",
    "Portuguese": "pt-PT",
    "Italian": "it-IT",
    "Korean": "ko-KR"
}

# Initialize session state
if "input_text" not in st.session_state:
    st.session_state.input_text = ""

if "translated_text" not in st.session_state:
    st.session_state.translated_text = ""

if "source" not in st.session_state:
    st.session_state.source = "English"

if "target" not in st.session_state:
    st.session_state.target = "Hindi"

if "history" not in st.session_state:
    st.session_state.history = []


# Swap languages
def swap_languages():
    old_source = st.session_state.source
    st.session_state.source = st.session_state.target
    st.session_state.target = old_source
    st.session_state.input_text = st.session_state.translated_text
    st.session_state.translated_text = ""


# Clear all fields
def clear_all():
    st.session_state.input_text = ""
    st.session_state.translated_text = ""


# Application heading
st.title("🌍 Language Translation Tool")
st.write("Translate text from one language to another easily.")

# Text input
text = st.text_area(
    "Enter text to translate:",
    key="input_text",
    placeholder="Type your text here..."
)
# Word and Character Counter
word_count = len(text.split())
character_count = len(text)

st.caption(
    f"📝 Words: {word_count} | Characters: {character_count}"
)

# Language selection
col1, col2, col3 = st.columns([2, 1, 2])

with col1:
    st.selectbox(
        "Translate from:",
        list(languages.keys()),
        key="source"
    )

with col2:
    st.write("")
    st.write("")
    st.button(
        "🔄 Swap",
        on_click=swap_languages,
        use_container_width=True
    )

with col3:
    st.selectbox(
        "Translate to:",
        list(languages.keys()),
        key="target"
    )

# Translate button
if st.button("🌐 Translate", use_container_width=True):

    if not st.session_state.input_text.strip():
        st.warning("Please enter some text first.")

    elif st.session_state.source == st.session_state.target:
        st.warning("Please select two different languages.")

    else:
        try:
            with st.spinner("Translating your text..."):

                translator = MyMemoryTranslator(
                    source=languages[st.session_state.source],
                    target=languages[st.session_state.target]
                )

                result = translator.translate(
                    st.session_state.input_text
                )

                st.session_state.translated_text = result

                # Save translation in history
                st.session_state.history.insert(0, {
                    "source": st.session_state.source,
                    "target": st.session_state.target,
                    "original": st.session_state.input_text,
                    "translated": result
                })

                st.success("Translation completed successfully!")

        except Exception as e:
            st.error(f"Translation failed: {e}")

# Display translated result
if st.session_state.translated_text:

    st.subheader("Translated Text")

    st.info(st.session_state.translated_text)

    # Copy Translation button
    translated_json = json.dumps(
        st.session_state.translated_text
    )

    components.html(
        f"""
        <div>
            <button id="copyBtn" style="
                background-color: #2563eb;
                color: white;
                border: none;
                padding: 12px 22px;
                border-radius: 8px;
                cursor: pointer;
                font-size: 15px;
                font-weight: bold;
                width: 100%;
            ">
                📋 Copy Translation
            </button>

            <p id="status" style="color: green;"></p>
        </div>

        <script>
            const text = {translated_json};

            document.getElementById("copyBtn").onclick = async function() {{
                try {{
                    await navigator.clipboard.writeText(text);

                    document.getElementById("status").innerText =
                        "Copied successfully! Paste using Ctrl + V.";

                }} catch (error) {{

                    const area = document.createElement("textarea");
                    area.value = text;
                    document.body.appendChild(area);
                    area.select();

                    const copied = document.execCommand("copy");
                    area.remove();

                    document.getElementById("status").innerText =
                        copied ? "Copied successfully!" : "Copy failed. Please copy manually.";
                }}
            }};
        </script>
        """,
        height=75
    )
    
    
# Listen to Translation
speech_text = json.dumps(st.session_state.translated_text)
speech_language = json.dumps(languages[st.session_state.target])

components.html(
    f"""
    <button onclick="speakText()" style="
        background-color: #16a34a;
        color: white;
        border: none;
        padding: 12px;
        border-radius: 8px;
        cursor: pointer;
        width: 100%;
        font-size: 15px;
        font-weight: bold;
    ">
        🔊 Listen to Translation
    </button>

    <p id="audioStatus" style="color: white;"></p>

    <script>
        const text = {speech_text};
        const lang = {speech_language};

        function speakText() {{
            window.speechSynthesis.cancel();

            const speech = new SpeechSynthesisUtterance(text);

            const languageMap = {{
                "hi": "hi-IN",
                "en": "en-US",
                "fr": "fr-FR",
                "es": "es-ES",
                "de": "de-DE",
                "ja": "ja-JP",
                "zh-CN": "zh-CN"
            }};

            speech.lang = languageMap[lang] || lang;

            const voices = window.speechSynthesis.getVoices();

            const selectedVoice = voices.find(
                voice => voice.lang.toLowerCase().startsWith(
                    speech.lang.toLowerCase().split("-")[0]
                )
            );

            if (selectedVoice) {{
                speech.voice = selectedVoice;
            }} else {{
                document.getElementById("audioStatus").innerText =
                    "No suitable voice found. Check your browser's language voices.";
                return;
            }}

            speech.rate = 0.9;

            speech.onstart = function() {{
                document.getElementById("audioStatus").innerText =
                    "Playing translation...";
            }};

            speech.onend = function() {{
                document.getElementById("audioStatus").innerText =
                    "Audio finished.";
            }};

            speech.onerror = function(event) {{
                document.getElementById("audioStatus").innerText =
                    "Audio error: " + event.error;
            }};

            window.speechSynthesis.speak(speech);
        }}
    </script>
    """,
    height=100
)

# Download Translation
st.download_button(
    label="⬇️ Download Translation",
    data=st.session_state.translated_text,
    file_name="translated_text.txt",
    mime="text/plain",
    use_container_width=True
)

# Clear button
st.button(
    "🗑️ Clear",
    on_click=clear_all,
    use_container_width=True
)

# Translation History
if st.session_state.history:
    st.divider()
    st.subheader("📜 Translation History")

    for index, item in enumerate(st.session_state.history[:10]):
        with st.expander(
            f"{item['source']} → {item['target']} | Translation {index + 1}"
        ):
            st.write("Original Text:")
            st.write(item["original"])

            st.write("Translated Text:")
            st.write(item["translated"])

            st.caption("Use the copy icon on the translation box to copy the text.")