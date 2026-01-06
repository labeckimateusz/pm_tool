# 🎙️ Local PM Transcription Tool

A privacy-focused, offline transcription and document processing application built with **Streamlit** and **OpenAI Whisper**. Designed for Project Managers and professionals who need high-quality transcription without sending sensitive data to the cloud.

## 🚀 Key Features

- **100% Local & Private**: All processing happens on your machine. No data is sent to external APIs (except for downloading YouTube captions).
- **Advanced Transcription**: Uses the state-of-the-art **Whisper Large-v3-Turbo** model for unmatched accuracy in Polish, English, and German.
- **Flexible Performance**: Choose your model size:
    - **Large v3 Turbo**: Best quality, ideal for difficult audio.
    - **Medium**: Good balance.
    - **Small**: Fastest (4-5x faster), for clear audio.
- **Smart Language Detection**: Supports explicit language selection (PL/EN/DE) or **Auto-Detection** for mixed-language meetings.
- **Multi-Source Support**:
    - 📁 Audio files (WAV, MP3, M4A, OGG).
    - 📺 YouTube URLs (extracts transcripts).
    - 📄 Documents (PDF, DOCX, XLSX, TXT) - extracts text for analysis.
- **System Configuration**: Custom "System" tab to define where hefty AI models are stored (e.g., on an external drive).

## 🛠️ Installation

### Prerequisites
- Python 3.10 or higher
- [FFmpeg](https://ffmpeg.org/) (Required for audio processing)

### Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/pm-transcription-tool.git
   cd pm-transcription-tool
   ```

2. **Create a Conda environment (recommended):**
   ```bash
   conda create -n pmtool python=3.10
   conda activate pmtool
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install FFmpeg (Linux/Ubuntu):**
   ```bash
   sudo apt update && sudo apt install ffmpeg
   ```

## ▶️ Usage

Run the application with Streamlit:

```bash
streamlit run PM_transcription_app.py
```

The app will open in your default browser (usually at `http://localhost:8501`).

### How to use:
1. **Select Input Source**: Choose between Audio, YouTube, or Documents tabs in the sidebar.
2. **Configure**: 
   - Select Language (or use Auto Detect).
   - Select Model Size (Large/Medium/Small).
3. **Upload/Paste**: Upload your file or paste a URL.
4. **Process**: Click the Transcribe/Process button.
5. **Edit & Save**: Use the editor at the bottom to correct text and download the result as `.txt`.

## ⚙️ Configuration

**Model Storage Path:**
By default, models are stored in a `models/` directory within the project. You can change this path in the **System** tab in the sidebar. 
- Useful if you want to store 5GB+ of models on a different drive.
- Settings are saved to `app_config.json`.

## 📚 Section Index (Algorithms & Methods)

This repo includes a deterministic section index for knowledge-base routing (metadata first, vector fallback optional).

Build the index from the local docs:

```bash
python build_section_index.py --docs-root ingest_temp/docs --output data/section_index.jsonl
```

Build the index from the picker_optimization docs (external knowledge base):

```bash
python build_section_index.py --docs-root /home/mateusz-labecki/programowanie/picker_optimization/docs --output data/section_index.jsonl
```

Query routing locally:

```bash
python query_section_index.py --query "routing algorithm constraints" --top-k 3 --open
```

Enable in chat:
- Go to **System → Knowledge Base (Section Index)** and set docs root + index path.
- In **Chat with Content**, choose **Knowledge Base (Section Index)** as context source.

## 🖥️ Hardware Requirements

- **CPU Mode**: Works on modern CPUs. Real-time factor is approx 1:1 for the Large model (1 hour audio takes ~1 hour to process).
- **GPU Mode (Optional)**: Automatically detected. Requires NVIDIA GPU + CUDA toolkit installed. Speeds up processing significantly.

## 🔒 Privacy Note

Unlike Microsoft Teams or Cloud APIs, this tool runs entirely on your hardware. 
- **No audio upload.**
- **No data retention policy.**
- **Safe for confidential/NDA content.**

## 📄 License

MIT License
