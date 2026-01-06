import os
import time
from db_handler import DBHandler
from rag_engine import RAGEngine

# Configuration
SOURCE_DIR = "ingest_temp/docs"
ALLOWED_EXTENSIONS = {'.md', '.txt', '.py', '.rst'}

def ingest_directory():
    print(f"🚀 Starting batch ingestion from: {SOURCE_DIR}")
    
    # Initialize components
    db = DBHandler()
    rag = RAGEngine()
    
    if not rag.model:
        print("❌ RAG Engine failed to initialize. Aborting.")
        return

    files_processed = 0
    
    for root, _, files in os.walk(SOURCE_DIR):
        for file in files:
            file_path = os.path.join(root, file)
            ext = os.path.splitext(file)[1].lower()
            
            if ext not in ALLOWED_EXTENSIONS:
                continue
                
            print(f"📄 Processing: {file}...")
            
            try:
                # Read content
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if not content.strip():
                    print("   ⚠️ Empty file, skipping.")
                    continue

                # 1. Save Transcription metadata (Document level)
                # We store the relative path as the filename for clarity
                rel_path = os.path.relpath(file_path, "ingest_temp")
                transcription_id = db.save_transcription(
                    filename=f"DOC: {rel_path}",
                    content=content,
                    source_type="codebase",
                    tags="picker_opt_docs"
                )
                
                if transcription_id:
                    # 2. Generate Chunks & Embeddings (RAG level)
                    chunks = rag.chunk_text(content, chunk_size=800, chunk_overlap=100)
                    if chunks:
                        embeddings = rag.generate_embeddings(chunks)
                        
                        # 3. Save Chunks to DB
                        if db.save_chunks(transcription_id, chunks, embeddings):
                            print(f"   ✅ Saved {len(chunks)} chunks.")
                            files_processed += 1
                        else:
                            print("   ❌ Failed to save chunks.")
                    else:
                        print("   ⚠️ No chunks generated (text too short?).")
                else:
                    print("   ❌ Failed to save document metadata.")
                    
            except Exception as e:
                print(f"   ❌ Error processing file: {e}")

    print(f"\n🎉 Ingestion complete! Processed {files_processed} files.")

if __name__ == "__main__":
    ingest_directory()
