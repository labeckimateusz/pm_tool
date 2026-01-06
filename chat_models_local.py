from pathlib import Path

import streamlit as st
import requests
from langchain_community.chat_models import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from section_index import SectionRouter, retrieve_contexts

class ChatInterface:
    def __init__(
        self,
        cache_dir=None,
        ollama_url="http://localhost:11434",
        enabled=True,
        rag_engine=None,
        kb_config=None,
    ):
        self.ollama_base_url = ollama_url
        self.enabled = enabled
        self.rag_engine = rag_engine
        self.is_connected = False
        self.kb_config = kb_config or {}
        self._section_router = None
        self._section_router_mtime = None
        
        # Initialize session state for chat
        if "messages" not in st.session_state:
            st.session_state.messages = []
        if "chat_context" not in st.session_state:
            st.session_state.chat_context = ""
        if "chat_chunks" not in st.session_state:
            st.session_state.chat_chunks = None
        if "selected_ollama_model" not in st.session_state:
            st.session_state.selected_ollama_model = ""

        # Initial connection check if enabled
        if self.enabled:
            self.check_connection()

    def set_kb_config(self, kb_config):
        self.kb_config = kb_config or {}
        self._section_router = None
        self._section_router_mtime = None

    def _get_section_router(self):
        if not self.kb_config.get("enabled"):
            return None

        docs_root = Path(str(self.kb_config.get("docs_root", ""))).expanduser()
        index_path = Path(str(self.kb_config.get("index_path", ""))).expanduser()

        if not docs_root.exists() or not index_path.exists():
            return None

        try:
            index_mtime = index_path.stat().st_mtime
        except Exception:
            index_mtime = None

        if self._section_router is None or index_mtime != self._section_router_mtime:
            self._section_router = SectionRouter(
                docs_root=docs_root,
                index_path=index_path,
                min_score=float(self.kb_config.get("min_score", 2.5)),
                max_sections=int(self.kb_config.get("max_sections", 5)),
                max_chars=int(self.kb_config.get("max_chars", 2400)),
            )
            self._section_router_mtime = index_mtime

        return self._section_router

    def _format_kb_context(self, contexts):
        sections = []
        for ctx in contexts:
            title = ctx.get("title", "DOC")
            content = ctx.get("content", "").strip()
            if content:
                sections.append(f"[{title}]\n{content}")
        return "\n\n".join(sections)

    def _format_kb_sources(self, contexts):
        lines = []
        for ctx in contexts[:3]:
            doc_id = ctx.get("doc_id") or ctx.get("title", "").replace("DOC: ", "")
            section = ctx.get("section") or ""
            if not doc_id:
                continue
            if section:
                lines.append(f"- {section}\n  {doc_id}")
            else:
                filename = doc_id.split("/")[-1]
                lines.append(f"- {filename}\n  {doc_id}")
        if not lines:
            return ""
        return "Sources:\n" + "\n".join(lines)

    def check_connection(self):
        """Check if Ollama is reachable"""
        try:
            response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=2)
            if response.status_code == 200:
                self.is_connected = True
                return True
        except Exception:
            self.is_connected = False
            return False
        return False

    def get_ollama_models(self):
        """Fetch available models from Ollama API"""
        if not self.enabled or not self.is_connected:
            return []
            
        try:
            response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = [m["name"] for m in response.json().get("models", [])]
                return models
        except Exception:
            return []
        return []

    def render_model_selection(self):
        """Render model selection in sidebar"""
        if not self.enabled:
            st.sidebar.info("Chat disabled in System settings.")
            return

        with st.expander("🤖 Chat Configuration", expanded=True):
            if not self.is_connected:
                # Try one more time in case it just started
                if not self.check_connection():
                    st.error(f"Cannot connect to Ollama at {self.ollama_base_url}")
                    st.caption("Check if Docker is running or disable Chat in System tab.")
                    return

            models = self.get_ollama_models()
            
            if not models:
                st.warning("Connected to Ollama, but no models found.")
                st.caption("Run 'ollama pull llama3' in terminal.")
                return

            # Set default model preference (Bielik is great for PL)
            default_index = 0
            for i, m in enumerate(models):
                if "bielik" in m.lower():
                    default_index = i
                    break
            
            selected_model = st.selectbox(
                "Select LLM Model",
                options=models,
                index=default_index,
                key="ollama_model_select"
            )
            st.session_state.selected_ollama_model = selected_model
            
            if "bielik" in selected_model.lower():
                st.caption("🦅 Bielik detected! Great for Polish context.")

    def set_context(self, context, chunks=None):
        """Set the transcription context and optional RAG chunks for the chat"""
        if self.enabled:
            st.session_state.chat_context = context
            st.session_state.chat_chunks = chunks

    def render_context_preview(self):
        """Show context preview"""
        if not self.enabled:
            return

        mode = st.session_state.get("chat_context_mode", "transcription")
        if mode == "knowledge":
            index_path = self.kb_config.get("index_path", "")
            docs_root = self.kb_config.get("docs_root", "")
            with st.expander("📄 Knowledge Base Settings", expanded=False):
                st.text(f"Docs Root: {docs_root}")
                st.text(f"Index Path: {index_path}")
            return

        if st.session_state.chat_context:
            with st.expander("📄 View Context (Transcription)", expanded=False):
                st.text(st.session_state.chat_context)
        else:
            st.info("⚠️ No transcription loaded yet. Please process a file first.")

    def render_chat_interface(self):
        """Render the main chat interface"""
        if not self.enabled:
            st.info("Chat functionality is disabled. Go to System tab to enable it.")
            return

        # Display chat history
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Chat input
        mode = st.session_state.get("chat_context_mode", "transcription")
        prompt_label = "Ask a question about the transcript..."
        if mode == "knowledge":
            prompt_label = "Ask a question about algorithms or methods..."

        if prompt := st.chat_input(prompt_label):
            if not self.is_connected:
                st.error("Ollama is not connected.")
                return

            if mode != "knowledge" and not st.session_state.chat_context:
                st.error("Please process a file to load context first.")
                return

            if not st.session_state.selected_ollama_model:
                st.error("Please select a model in the sidebar.")
                return

            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            # Generate response
            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                full_response = ""
                
                try:
                    chat = ChatOllama(
                        base_url=self.ollama_base_url,
                        model=st.session_state.selected_ollama_model,
                        temperature=0.3, # Low temp for factual accuracy based on context
                    )

                    context_text = st.session_state.chat_context
                    rag_info = ""
                    sources_text = ""

                    if mode == "knowledge":
                        router = self._get_section_router()
                        if not router or not router.is_ready():
                            st.error("Knowledge base index not found. Build the index and update System settings.")
                            return
                        filters = None
                        kb_mode = self.kb_config.get("mode")
                        if kb_mode and kb_mode != "both":
                            filters = {"mode": kb_mode}
                        contexts, needs_fallback = retrieve_contexts(
                            prompt,
                            router,
                            filters=filters,
                            vector_backend=None,
                            allow_vector_fallback=bool(self.kb_config.get("vector_fallback", False)),
                            top_k=int(self.kb_config.get("max_sections", 5)),
                        )
                        if not contexts:
                            st.error("No relevant knowledge base sections found for this query.")
                            return
                        context_text = self._format_kb_context(contexts)
                        sources_text = self._format_kb_sources(contexts)
                    elif self.rag_engine and st.session_state.get("chat_chunks"):
                        with st.status("🔍 Searching relevant context...", expanded=False) as status:
                            relevant = self.rag_engine.find_relevant_chunks(prompt, st.session_state.chat_chunks)
                            if relevant:
                                context_text = "\n\n...\n\n".join([r['content'] for r in relevant])
                                rag_info = f"\n(RAG: Used {len(relevant)} snippets)"
                                status.update(label=f"Found {len(relevant)} relevant snippets!", state="complete")
                            else:
                                status.update(label="No specific context found, using full text (might be truncated).", state="complete")

                    if mode == "knowledge":
                        system_prompt = (
                            "You are a senior engineer answering algorithm and methods questions. "
                            "Use ONLY the provided context. If the answer is not in context, say you don't know. "
                            "Respond in the language of the question.\n\n"
                            "Required format:\n"
                            "1) Recommendation (top 1-3 algorithms/methods)\n"
                            "2) Why it fits (problem structure, constraints)\n"
                            "3) Tradeoffs (runtime, optimality, robustness)\n"
                            "4) Implementation outline (steps, parameters, pitfalls)\n"
                            "5) Sources (doc -> section)\n\n"
                            f"CONTEXT:\n{context_text}"
                        )
                    else:
                        # Construct the prompt with context
                        system_prompt = (
                            "You are a helpful AI assistant for a Project Manager. "
                            "Answer questions based ONLY on the provided context below. "
                            "If the answer is not in the context, say you don't know. "
                            "Keep answers concise and professional.\n\n"
                            f"CONTEXT:\n{context_text}"
                        )

                    # Build message history
                    messages = [SystemMessage(content=system_prompt)]
                    for msg in st.session_state.messages:
                        if msg["role"] == "user":
                            messages.append(HumanMessage(content=msg["content"]))
                        elif msg["role"] == "assistant":
                            messages.append(AIMessage(content=msg["content"]))

                    # Stream the response
                    for chunk in chat.stream(messages):
                        if chunk.content:
                            full_response += chunk.content
                            message_placeholder.markdown(full_response + "▌")

                    if mode == "knowledge" and sources_text and "Sources:" not in full_response:
                        full_response = f"{full_response.strip()}\n\n{sources_text}"

                    message_placeholder.markdown(full_response)
                    
                    # Save to history
                    st.session_state.messages.append({"role": "assistant", "content": full_response})

                except Exception as e:
                    error_msg = f"Error communicating with Ollama: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
