import streamlit as st
import torch
from transformers import pipeline
from pydub import AudioSegment
import os
import tempfile
import json
from pathlib import Path
from db_handler import DBHandler

custom_cache = r"C:\Users\mlabecki\OneDrive - Logwin AG\Local_LLM_app\models"
import librosa
import soundfile as sf
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders.youtube import YoutubeLoader, TranscriptFormat
from langchain_text_splitters import RecursiveCharacterTextSplitter
import warnings
import pandas as pd
from docx import Document
import PyPDF2
import time

CONFIG_FILE = "app_config.json"
DEFAULT_MODELS_PATH = os.path.join(os.getcwd(), "models")
DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_KB_DOCS_ROOT = os.path.join(os.getcwd(), "ingest_temp", "docs")
DEFAULT_KB_INDEX_PATH = os.path.join(os.getcwd(), "data", "section_index.jsonl")
DEFAULT_KB_MIN_SCORE = 2.5
DEFAULT_KB_MAX_SECTIONS = 5
DEFAULT_KB_MAX_CHARS = 2400

def load_config():
    """Load configuration from JSON file"""
    defaults = {
        "models_path": DEFAULT_MODELS_PATH,
        "chat_enabled": True,
        "ollama_url": DEFAULT_OLLAMA_URL,
        "db_enabled": True,
        "kb_enabled": False,
        "kb_docs_root": DEFAULT_KB_DOCS_ROOT,
        "kb_index_path": DEFAULT_KB_INDEX_PATH,
        "kb_min_score": DEFAULT_KB_MIN_SCORE,
        "kb_max_sections": DEFAULT_KB_MAX_SECTIONS,
        "kb_max_chars": DEFAULT_KB_MAX_CHARS,
        "kb_vector_fallback": False,
        "kb_mode": "it",
    }
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                loaded = json.load(f)
                defaults.update(loaded)
        except:
            pass
    return defaults

def save_config(
    path,
    chat_enabled,
    ollama_url,
    db_enabled,
    kb_enabled,
    kb_docs_root,
    kb_index_path,
    kb_min_score,
    kb_max_sections,
    kb_max_chars,
    kb_vector_fallback,
    kb_mode,
):
    """Save configuration to JSON file"""
    try:
        config = {
            "models_path": path,
            "chat_enabled": chat_enabled,
            "ollama_url": ollama_url,
            "db_enabled": db_enabled,
            "kb_enabled": kb_enabled,
            "kb_docs_root": kb_docs_root,
            "kb_index_path": kb_index_path,
            "kb_min_score": kb_min_score,
            "kb_max_sections": kb_max_sections,
            "kb_max_chars": kb_max_chars,
            "kb_vector_fallback": kb_vector_fallback,
            "kb_mode": kb_mode,
        }
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f)
        return True
    except Exception as e:
        return False

# Load config at startup
app_config = load_config()
custom_cache = app_config["models_path"]

# Import the chat module
from chat_models_local import ChatInterface
from rag_engine import RAGEngine

# Suppress warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*return_token_timestamps.*")
warnings.filterwarnings("ignore", message=".*SparseEfficiencyWarning.*")

LANGUAGES = {
    "Auto Detect": None,
    "English": "en",
    "Polish": "pl",
    "German": "de"
}

def get_temp_dir():
    """Get a writable temporary directory"""
    return tempfile.gettempdir()

def chunk_audio(audio_path, chunk_length_ms=30000):
    """Split audio file into chunks with simplified progress tracking"""
    audio = AudioSegment.from_file(audio_path)
    chunks = []

    # Calculate total chunks
    total_chunks = len(audio) // chunk_length_ms + (1 if len(audio) % chunk_length_ms > 0 else 0)

    # Simple progress bar for chunking
    chunk_progress = st.progress(0)
    chunk_status = st.empty()

    for i in range(0, len(audio), chunk_length_ms):
        chunk = audio[i:i + chunk_length_ms]
        chunks.append(chunk)

        # Update progress
        progress = (len(chunks) / total_chunks)
        chunk_progress.progress(progress)
        chunk_status.text(f"Creating chunks: {len(chunks)}/{total_chunks}")

    # Export chunks
    chunk_paths = []
    temp_dir = get_temp_dir()

    for i, chunk in enumerate(chunks):
        chunk_path = os.path.join(temp_dir, f"temp_chunk_{i}_{os.getpid()}.wav")
        chunk.export(chunk_path, format="wav")
        chunk_paths.append(chunk_path)

    # Clear progress displays
    chunk_progress.empty()
    chunk_status.empty()

    return chunk_paths, total_chunks

def transcribe_audio_simplified(chunk_paths, language_code, model_id):
    """Transcribe audio chunks with simplified progress tracking"""

    # Initialize transcriber
    status_text = st.empty()
    status_text.text(f"Loading Whisper model ({model_id})...")

    try:
        transcriber = pipeline(
            "automatic-speech-recognition",
            model=model_id,
            device="cuda" if torch.cuda.is_available() else "cpu",
            model_kwargs={"cache_dir": custom_cache}
        )
    except Exception as e:
        st.error(f"Error loading Whisper model: {str(e)}")
        st.info("Falling back to medium model...")
        transcriber = pipeline(
            "automatic-speech-recognition",
            model="openai/whisper-medium",
            device="cuda" if torch.cuda.is_available() else "cpu",
            model_kwargs={"cache_dir": custom_cache}
        )

    status_text.text("Model loaded successfully!")
    time.sleep(0.5)

    # Simplified progress tracking
    transcription_progress = st.progress(0)
    transcription_status = st.empty()

    transcriptions = []
    total_chunks = len(chunk_paths)
    start_time = time.time()

    for i, chunk_path in enumerate(chunk_paths):
        try:
            result = transcriber(
                chunk_path,
                generate_kwargs={
                    "task": "transcribe",
                    "language": language_code
                }
            )
            transcriptions.append(result['text'])
        except Exception as e:
            st.error(f"Error processing chunk {i + 1}: {str(e)}")
            transcriptions.append(f"[Transcription error for chunk {i + 1}]")

        # Update progress
        progress = (i + 1) / total_chunks
        transcription_progress.progress(progress)

        # Calculate estimated remaining time
        elapsed_time = time.time() - start_time
        if i > 0:
            avg_time_per_chunk = elapsed_time / (i + 1)
            estimated_remaining = avg_time_per_chunk * (total_chunks - i - 1)
            transcription_status.text(f"Chunk {i + 1}/{total_chunks} - Est. remaining: {estimated_remaining:.0f}s")
        else:
            transcription_status.text(f"Chunk {i + 1}/{total_chunks}")

    # Final status
    total_time = time.time() - start_time
    transcription_status.text(f"✅ Transcription completed! Total time: {total_time:.1f}s")
    transcription_progress.progress(1.0)

    return transcriptions

def save_transcription(transcriptions, output_path):
    """Save transcriptions to a single text file"""
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, text in enumerate(transcriptions):
                f.write(f"Chunk {i+1}:\n{text}\n\n")
        return True
    except PermissionError:
        st.error(f"Permission denied writing to {output_path}")
        return False

def process_youtube(url, target_language):
    """Process YouTube video using LangChain loader"""
    try:
        st.info("Loading YouTube transcript...")
        loader = YoutubeLoader.from_youtube_url(
            url,
            add_video_info=False,
            language=["en", "pl", "de"],
            translation=target_language,
            transcript_format=TranscriptFormat.CHUNKS,
            chunk_size_seconds=30,
        )

        # Load the transcript
        transcript_documents = loader.load()

        # Combine all chunks into one text
        full_transcript = "\n\n".join(doc.page_content for doc in transcript_documents)

        return full_transcript
    except Exception as e:
        st.error(f"Error processing YouTube transcript: {str(e)}")
        return None

def process_document(file, file_type):
    """Process different document types and return text content"""
    try:
        if file_type == 'xlsx':
            df = pd.read_excel(file)
            return df.to_string()

        elif file_type == 'csv':
            df = pd.read_csv(file)
            return df.to_string()

        elif file_type == 'docx':
            doc = Document(file)
            return '\n'.join([paragraph.text for paragraph in doc.paragraphs])

        elif file_type == 'txt':
            return file.getvalue().decode('utf-8')

        elif file_type == 'pdf':
            pdf_reader = PyPDF2.PdfReader(file)
            text = ''
            for page in pdf_reader.pages:
                text += page.extract_text() + '\n'
            return text

        return None
    except Exception as e:
        st.error(f"Error processing document: {str(e)}")
        return None

def display_audio_info(uploaded_file):
    """Display audio file information using temporary file in system temp directory"""
    if uploaded_file:
        # Create temporary file in system temp directory
        temp_dir = get_temp_dir()
        temp_path = os.path.join(temp_dir, f"temp_analysis_{os.getpid()}.wav")

        try:
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.read())

            audio = AudioSegment.from_file(temp_path)
            duration_seconds = len(audio) / 1000
            duration_minutes = duration_seconds / 60

            # Estimate chunks
            chunk_length_ms = 30000  # 30 seconds
            estimated_chunks = len(audio) // chunk_length_ms + (1 if len(audio) % chunk_length_ms > 0 else 0)

            # Display info
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Duration", f"{duration_minutes:.1f} min")
            with col2:
                st.metric("Est. Chunks", estimated_chunks)
            with col3:
                st.metric("Est. Time", f"{estimated_chunks * 2:.0f}s")

            os.remove(temp_path)
            return True
        except PermissionError as e:
            st.error(f"Permission denied creating temporary file: {str(e)}")
            st.info("Please ensure the application has write permissions to the temp directory.")
            return False
        except Exception as e:
            st.error(f"Error analyzing audio file: {str(e)}")
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except:
                    pass
            return False

def cleanup_temp_files(file_paths):
    """Clean up temporary files"""
    for file_path in file_paths:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            st.warning(f"Could not clean up temporary file {file_path}: {str(e)}")

def main():
    # Set page config
    st.set_page_config(
        page_title="Enhanced Transcription Tool",
        page_icon="🎙️",
        layout="wide"
    )

    # Initialize DB Handler
    if 'db' not in st.session_state:
        st.session_state.db = DBHandler(enabled=app_config.get("db_enabled", True))

    # Initialize RAG Engine
    if 'rag_engine' not in st.session_state:
        st.session_state.rag_engine = RAGEngine()

    # Initialize chat interface in session state
    if 'chat_interface' not in st.session_state:
        #custom_cache = "C:\Users\mlabecki\OneDrive - Logwin AG\Local_LLM_app\models"
        kb_config = {
            "enabled": app_config.get("kb_enabled", False),
            "docs_root": app_config.get("kb_docs_root", DEFAULT_KB_DOCS_ROOT),
            "index_path": app_config.get("kb_index_path", DEFAULT_KB_INDEX_PATH),
            "min_score": app_config.get("kb_min_score", DEFAULT_KB_MIN_SCORE),
            "max_sections": app_config.get("kb_max_sections", DEFAULT_KB_MAX_SECTIONS),
            "max_chars": app_config.get("kb_max_chars", DEFAULT_KB_MAX_CHARS),
            "vector_fallback": app_config.get("kb_vector_fallback", False),
            "mode": app_config.get("kb_mode", "it"),
        }
        st.session_state.chat_interface = ChatInterface(
            cache_dir=custom_cache,
            ollama_url=app_config.get("ollama_url", DEFAULT_OLLAMA_URL),
            enabled=app_config.get("chat_enabled", True),
            rag_engine=st.session_state.rag_engine,
            kb_config=kb_config,
        )  # MODIFY this line

    # Set up the sidebar
    with st.sidebar:
        st.title("Processing Controls")

        # Create tabs for different processing types
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "Audio",
            "YouTube",
            "Documents",
            "Chat Config",
            "System",
            "📚 Library"
        ])

        with tab1:
            # Audio Processing
            with st.expander("Audio Processing", expanded=True):
                selected_language = st.selectbox(
                    "Select Audio Language",
                    options=list(LANGUAGES.keys()),
                    index=0,
                    key='audio_language'
                )
                
                model_options = {
                    "Large v3 Turbo (Best Quality)": "openai/whisper-large-v3-turbo",
                    "Medium (Good Balance)": "openai/whisper-medium",
                    "Small (Fastest)": "openai/whisper-small"
                }
                
                selected_model_name = st.selectbox(
                    "Select Model Size",
                    options=list(model_options.keys()),
                    index=0,
                    help="Small is fast but less accurate. Large is slow but very accurate."
                )
                selected_model_id = model_options[selected_model_name]

                uploaded_file = st.file_uploader(
                    "Upload an audio file",
                    type=['wav', 'mp3', 'm4a', 'ogg', 'flac'],
                    key='audio_file'
                )

                if uploaded_file:
                    st.info(f"📁 File: {uploaded_file.name}")
                    file_size_mb = uploaded_file.size / (1024 * 1024)
                    st.info(f"📊 Size: {file_size_mb:.1f} MB")

                    # Reset file position for analysis
                    uploaded_file.seek(0)

                    # Show audio file information
                    if display_audio_info(uploaded_file):
                        st.success("✅ File analyzed successfully")

                    # Reset file position for processing
                    uploaded_file.seek(0)

                transcribe_button = st.button(
                    "🎤 Transcribe Audio",
                    disabled=not uploaded_file,
                    key='audio_button'
                )

        with tab2:
            # YouTube Processing
            with st.expander("YouTube Processing", expanded=True):
                selected_language_yt = st.selectbox(
                    "Select Video Language",
                    options=list(LANGUAGES.keys()),
                    index=0,
                    key='yt_language'
                )

                youtube_url = st.text_input(
                    "YouTube URL",
                    placeholder="Paste YouTube URL here..."
                )

                if youtube_url:
                    st.info("🔗 URL detected")

                transcribe_yt_button = st.button(
                    "📺 Transcribe YouTube Audio",
                    disabled=not youtube_url,
                    key='yt_button'
                )

        with tab3:
            # Document Processing - FIXED TO INCLUDE TXT FILES
            with st.expander("Document Processing", expanded=True):
                doc_type = st.selectbox(
                    "Select Document Type",
                    ["Text (txt)", "Excel (xlsx)", "Word (docx)", "CSV", "PDF"],
                    key='doc_type'
                )

                file_types = {
                    "Excel (xlsx)": ["xlsx"],
                    "Word (docx)": ["docx"],
                    "CSV": ["csv"],
                    "Text (txt)": ["txt"],  # FIXED: Added txt support
                    "PDF": ["pdf"]
                }

                uploaded_doc = st.file_uploader(
                    "Upload a document",
                    type=file_types[doc_type],
                    key='doc_file'
                )

                if uploaded_doc:
                    st.info(f"📄 File: {uploaded_doc.name}")

                process_doc_button = st.button(
                    "📋 Process Document",
                    disabled=not uploaded_doc,
                    key='doc_button'
                )

        with tab4:
            # Chat Configuration
            st.session_state.chat_interface.render_model_selection()
            # st.info("Chat functionality is disabled.")

        with tab5:
            # System Configuration
            with st.expander("System Settings", expanded=True):
                st.subheader("📁 Storage")
                
                current_path = st.text_input(
                    "Models Cache Directory",
                    value=custom_cache,
                    help="Path where Whisper models will be stored."
                )
                
                st.divider()
                st.subheader("🤖 AI Chat (Ollama)")
                
                chat_enabled_toggle = st.checkbox(
                    "Enable AI Chat Interface",
                    value=app_config.get("chat_enabled", True),
                    help="Uncheck if you don't have Ollama/Docker running."
                )
                
                ollama_url_input = st.text_input(
                    "Ollama API URL",
                    value=app_config.get("ollama_url", DEFAULT_OLLAMA_URL),
                    disabled=not chat_enabled_toggle,
                    help="Default is http://localhost:11434"
                )

                st.divider()
                st.subheader("📚 Knowledge Base (Section Index)")

                kb_enabled_toggle = st.checkbox(
                    "Enable Knowledge Base Routing",
                    value=app_config.get("kb_enabled", False),
                    help="Use section metadata routing for algorithm/methods questions."
                )

                kb_docs_root_input = st.text_input(
                    "Knowledge Base Docs Root",
                    value=app_config.get("kb_docs_root", DEFAULT_KB_DOCS_ROOT),
                    disabled=not kb_enabled_toggle,
                    help="Root folder with markdown docs (can be external)."
                )

                kb_index_path_input = st.text_input(
                    "Section Index Path",
                    value=app_config.get("kb_index_path", DEFAULT_KB_INDEX_PATH),
                    disabled=not kb_enabled_toggle,
                    help="Path to data/section_index.jsonl built by build_section_index.py."
                )

                kb_mode_input = st.selectbox(
                    "Knowledge Base Mode",
                    options=["it", "user", "both"],
                    index=["it", "user", "both"].index(app_config.get("kb_mode", "it")),
                    disabled=not kb_enabled_toggle,
                    help="Filter sections by mode metadata."
                )

                kb_min_score_input = st.number_input(
                    "Routing Min Score",
                    value=float(app_config.get("kb_min_score", DEFAULT_KB_MIN_SCORE)),
                    min_value=0.0,
                    max_value=50.0,
                    step=0.5,
                    disabled=not kb_enabled_toggle
                )

                kb_max_sections_input = st.number_input(
                    "Max Sections",
                    value=int(app_config.get("kb_max_sections", DEFAULT_KB_MAX_SECTIONS)),
                    min_value=1,
                    max_value=10,
                    step=1,
                    disabled=not kb_enabled_toggle
                )

                kb_max_chars_input = st.number_input(
                    "Max Section Chars",
                    value=int(app_config.get("kb_max_chars", DEFAULT_KB_MAX_CHARS)),
                    min_value=200,
                    max_value=4000,
                    step=100,
                    disabled=not kb_enabled_toggle
                )

                kb_vector_fallback_toggle = st.checkbox(
                    "Enable Vector Fallback",
                    value=app_config.get("kb_vector_fallback", False),
                    disabled=not kb_enabled_toggle,
                    help="Optional fallback to vector search (disabled by default)."
                )
                
                st.divider()
                st.subheader("📚 History Library (DuckDB)")
                
                db_enabled_toggle = st.checkbox(
                    "Enable History Library",
                    value=app_config.get("db_enabled", True),
                    help="Uncheck to disable database features (useful if DuckDB is not installed)."
                )

                if not st.session_state.db.is_available():
                     st.warning("⚠️ DuckDB library not found in python environment. Library forced DISABLED.")
                
                if st.button("💾 Save Settings"):
                    if os.path.isdir(current_path) or not os.path.exists(current_path):
                        if save_config(
                            current_path,
                            chat_enabled_toggle,
                            ollama_url_input,
                            db_enabled_toggle,
                            kb_enabled_toggle,
                            kb_docs_root_input,
                            kb_index_path_input,
                            float(kb_min_score_input),
                            int(kb_max_sections_input),
                            int(kb_max_chars_input),
                            kb_vector_fallback_toggle,
                            kb_mode_input,
                        ):
                            st.success("Settings saved! Please restart the app to apply changes.")
                        else:
                            st.error("Failed to save settings.")
                    else:
                        st.error("Invalid path provided.")

                st.info(f"Active Models Path: {custom_cache}")
                st.info(f"Chat Enabled: {app_config.get('chat_enabled', True)}")

        with tab6:
            st.subheader("📚 Transcription History (DuckDB)")
            
            if not st.session_state.db.enabled:
                st.info("Library functionality is disabled in System settings.")
            else:
                # Load history
                try:
                    history_df = st.session_state.db.get_all_transcriptions()
                    
                    if not history_df.empty:
                        # Format date for better readability
                        history_df['created_at'] = pd.to_datetime(history_df['created_at']).dt.strftime('%Y-%m-%d %H:%M')
                        
                        # Display as dataframe/table
                        st.dataframe(
                            history_df, 
                            column_config={
                                "id": None, # Hide ID
                                "filename": "Name",
                                "created_at": "Date",
                                "source_type": "Type"
                            },
                            hide_index=True,
                            use_container_width=True
                        )
                        
                        st.divider()
                        
                        # Load selection logic
                        col_sel1, col_sel2 = st.columns([3, 1])
                        with col_sel1:
                            selected_id = st.selectbox(
                                "Select a transcription to load into Chat:",
                                options=history_df['id'].tolist(),
                                format_func=lambda x: f"{history_df[history_df['id'] == x]['filename'].values[0]} ({history_df[history_df['id'] == x]['created_at'].values[0]})"
                            )
                        
                        col_h1, col_h2 = st.columns(2)
                        with col_h1:
                            if st.button("📂 Load to Chat Context"):
                                content, filename = st.session_state.db.get_transcription_content(selected_id)
                                if content:
                                    st.session_state.transcription = content
                                    st.session_state.source_filename = filename
                                    
                                    # RAG Handling
                                    chunks_data = st.session_state.db.get_transcription_chunks(selected_id)
                                    if not chunks_data and st.session_state.rag_engine:
                                        with st.spinner("🧠 Generating vector embeddings for RAG..."):
                                            chunks = st.session_state.rag_engine.chunk_text(content)
                                            embeddings = st.session_state.rag_engine.generate_embeddings(chunks)
                                            st.session_state.db.save_chunks(selected_id, chunks, embeddings)
                                            chunks_data = st.session_state.db.get_transcription_chunks(selected_id)
                                            st.toast("✅ Embeddings generated!")

                                    # Update chat context automatically
                                    st.session_state.chat_interface.set_context(content, chunks_data)
                                    st.success(f"Loaded '{filename}' into Chat!")
                                    
                        with col_h2:
                            if st.button("🗑️ Delete from DB"):
                                if st.session_state.db.delete_transcription(selected_id):
                                    st.warning("Deleted!")
                                    st.rerun()
                    else:
                        st.info("Library is empty. Process some files first!")
                except Exception as e:
                    st.error(f"Error loading database: {str(e)}")

    # Main panel - FIXED LAYOUT
    st.title("🎙️ Enhanced Transcription Workspace")

    # Display system info
    with st.expander("ℹ️ System Information", expanded=False):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.info(f"**Temp Directory:** {get_temp_dir()}")
        with col2:
            st.info(f"**PyTorch CUDA:** {torch.cuda.is_available()}")
        with col3:
            st.info(f"**Working Directory:** {os.getcwd()}")

    # Initialize session state for transcription
    if 'transcription' not in st.session_state:
        st.session_state.transcription = None
    
    if 'source_filename' not in st.session_state:
        st.session_state.source_filename = "transcription"

    # Process audio if button clicked
    if uploaded_file and transcribe_button:
        temp_dir = get_temp_dir()
        temp_audio_path = os.path.join(temp_dir, f"temp_audio_{os.getpid()}.wav")
        chunk_paths = []

        try:
            # Save uploaded file
            with open(temp_audio_path, "wb") as f:
                f.write(uploaded_file.read())

            # Store filename without extension
            st.session_state.source_filename = os.path.splitext(uploaded_file.name)[0]

            # Get language code
            language_code = LANGUAGES[selected_language]

            st.subheader("🔄 Audio Processing Progress")

            # Process audio with simplified progress tracking
            chunk_paths, total_chunks = chunk_audio(temp_audio_path)

            st.success(f"✅ Audio split into {total_chunks} chunks successfully!")

            # Transcribe with simplified progress tracking
            st.subheader("🎯 Transcription Progress")
            transcriptions = transcribe_audio_simplified(chunk_paths, language_code, selected_model_id)

            # Save and store transcription
            output_path = os.path.join(temp_dir, f"transcription_{os.getpid()}.txt")
            
            # Save to DuckDB
            if st.session_state.db.save_transcription(
                filename=st.session_state.source_filename,
                content="\n\n".join(transcriptions),
                source_type="audio"
            ):
                st.toast("Saved to History Library!")

            if save_transcription(transcriptions, output_path):
                with open(output_path, 'r', encoding='utf-8') as f:
                    st.session_state.transcription = f.read()

                # Clean up output file
                try:
                    os.remove(output_path)
                except:
                    pass
            else:
                # If file save failed, store in session state directly
                st.session_state.transcription = "\n\n".join([f"Chunk {i+1}:\n{text}" for i, text in enumerate(transcriptions)])

            # FIXED: Set transcription as chat context
            st.session_state.chat_interface.set_context(st.session_state.transcription)

            st.balloons()  # Celebration animation
            st.success("🎉 Transcription completed successfully!")

        except PermissionError as e:
            st.error(f"❌ Permission denied: {str(e)}")
            st.info("Please ensure the application has write permissions to the temporary directory.")
        except Exception as e:
            st.error(f"❌ An error occurred: {str(e)}")
        finally:
            # Cleanup
            cleanup_temp_files([temp_audio_path] + chunk_paths)

    # Process YouTube if button clicked
    if youtube_url and transcribe_yt_button:
        try:
            with st.spinner("Processing YouTube video..."):
                # Get language code
                lang_selection = LANGUAGES[selected_language_yt]
                language_code = lang_selection.lower() if lang_selection else "en" # Default to EN for YouTube if Auto
                
                if not lang_selection:
                    st.warning("YouTube translation requires a target language. Defaulting to English.")

                # Process YouTube transcript
                transcript = process_youtube(youtube_url, language_code)

                if transcript:
                    st.session_state.transcription = transcript
                    # Set default filename for YouTube
                    st.session_state.source_filename = "youtube_transcript"
                    
                    # Save to DuckDB
                    st.session_state.db.save_transcription(
                        filename=st.session_state.source_filename,
                        content=transcript,
                        source_type="youtube"
                    )
                    st.toast("Saved to History Library!")

                    # FIXED: Set transcription as chat context
                    st.session_state.chat_interface.set_context(transcript)
                    st.success("✅ YouTube transcript processed successfully!")

        except Exception as e:
            st.error(f"❌ Error processing YouTube video: {str(e)}")

    # Process document if button clicked
    if uploaded_doc and process_doc_button:
        try:
            with st.spinner("Processing document..."):
                file_type = uploaded_doc.name.split('.')[-1].lower()
                text_content = process_document(uploaded_doc, file_type)
                if text_content:
                    st.session_state.transcription = text_content
                    # Store filename without extension
                    st.session_state.source_filename = os.path.splitext(uploaded_doc.name)[0]
                    
                    # Save to DuckDB
                    st.session_state.db.save_transcription(
                        filename=st.session_state.source_filename,
                        content=text_content,
                        source_type=f"document ({file_type})"
                    )
                    st.toast("Saved to History Library!")

                    # FIXED: Set document content as chat context
                    st.session_state.chat_interface.set_context(text_content)
                    st.success("✅ Document processed successfully!")
        except Exception as e:
            st.error(f"❌ Error processing document: {str(e)}")

    # FIXED LAYOUT: Use tabs for better space management
    if st.session_state.transcription:
        st.divider()
        
        # Create tabs for transcription and chat
        trans_tab, chat_tab = st.tabs(["📝 Transcription Editor", "💬 Chat with Content"])
        
        with trans_tab:
            st.subheader("📝 Transcription Text")
            transcription_area = st.text_area(
                "Edit transcription if needed",
                value=st.session_state.transcription,
                height=500,  # Increased height
                key="transcription_editor"
            )

            # Update session state if edited
            if transcription_area != st.session_state.transcription:
                st.session_state.transcription = transcription_area
                # Update chat context if transcription is edited
                st.session_state.chat_interface.set_context(transcription_area)

            # Download and clear buttons
            st.divider()
            col_fn, col_dl, col_ctx, col_clr = st.columns([2, 1, 1, 1])
            
            with col_fn:
                file_name_input = st.text_input(
                    "File Name (without .txt)", 
                    value=st.session_state.source_filename,
                    key="filename_input"
                )

            with col_dl:
                st.write("") # Spacer
                st.write("") # Spacer
                st.download_button(
                    label="💾 Download .txt",
                    data=transcription_area,
                    file_name=f"{file_name_input}.txt",
                    mime="text/plain"
                )

            with col_ctx:
                st.write("") # Spacer
                st.write("") # Spacer
                if st.button("🔄 Update Context"):
                    st.session_state.chat_interface.set_context(transcription_area)
                    # st.info("Context update disabled.")

            with col_clr:
                st.write("") # Spacer
                st.write("") # Spacer
                if st.button("🗑️ Clear All"):
                    st.session_state.transcription = None
                    st.session_state.chat_context = ""
                    st.rerun()
        
        with chat_tab:
            st.subheader("💬 Chat Workspace")
            
            # Context Source Selection
            with st.expander("📂 Context Settings (Source)", expanded=True):
                col_src1, col_src2 = st.columns([1, 2])
                
                with col_src1:
                    source_mode = st.radio(
                        "Context Source:",
                        ["Current Transcription", "Upload Specific File", "Knowledge Base (Section Index)"],
                        help="Choose whether to chat with the audio transcription or upload a separate document."
                    )

                with col_src2:
                    if source_mode == "Knowledge Base (Section Index)":
                        st.session_state.chat_context_mode = "knowledge"
                        kb_config = {
                            "enabled": app_config.get("kb_enabled", False),
                            "docs_root": app_config.get("kb_docs_root", DEFAULT_KB_DOCS_ROOT),
                            "index_path": app_config.get("kb_index_path", DEFAULT_KB_INDEX_PATH),
                            "min_score": app_config.get("kb_min_score", DEFAULT_KB_MIN_SCORE),
                            "max_sections": app_config.get("kb_max_sections", DEFAULT_KB_MAX_SECTIONS),
                            "max_chars": app_config.get("kb_max_chars", DEFAULT_KB_MAX_CHARS),
                            "vector_fallback": app_config.get("kb_vector_fallback", False),
                            "mode": app_config.get("kb_mode", "it"),
                        }
                        st.session_state.chat_interface.set_kb_config(kb_config)
                        if not kb_config["enabled"]:
                            st.warning("Knowledge base routing is disabled in System settings.")
                        if not os.path.exists(kb_config["index_path"]):
                            st.warning("Section index not found. Build it with build_section_index.py.")
                        st.info("Docs root must match the root used when building the section index.")
                    elif source_mode == "Upload Specific File":
                        st.session_state.chat_context_mode = "upload"
                        chat_file = st.file_uploader(
                            "Upload document for chat (PDF, DOCX, TXT)", 
                            type=['pdf', 'docx', 'txt', 'csv', 'xlsx'],
                            key="chat_file_uploader"
                        )
                        
                        if chat_file:
                            # Process the uploaded chat file
                            file_ext = chat_file.name.split('.')[-1].lower()
                            with st.spinner("Reading file..."):
                                content = process_document(chat_file, file_ext)
                                if content:
                                    st.session_state.chat_interface.set_context(content)
                                    st.success(f"✅ Loaded: {chat_file.name}")
                    
                    else:
                        st.session_state.chat_context_mode = "transcription"
                        # Logic for "Current Transcription"
                        st.info("Using content from the Transcription Editor tab.")
                        if st.button("🔄 Force Sync with Transcription"):
                            if st.session_state.transcription:
                                st.session_state.chat_interface.set_context(st.session_state.transcription)
                                st.success("Context synced!")
                            else:
                                st.warning("No transcription available to sync.")

            st.divider()
            
            # Show context preview
            st.session_state.chat_interface.render_context_preview()
            
            # Chat interface with proper model checking
            st.session_state.chat_interface.render_chat_interface()
    
    else:
        st.info("No transcription available. Please process an audio file, YouTube video, or document first.")

if __name__ == "__main__":
    main()
