import streamlit as st
import requests
from langchain_community.chat_models import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

class ChatInterface:
    def __init__(self, cache_dir=None, ollama_url="http://localhost:11434", enabled=True):
        self.ollama_base_url = ollama_url
        self.enabled = enabled
        self.is_connected = False
        
        # Initialize session state for chat
        if "messages" not in st.session_state:
            st.session_state.messages = []
        if "chat_context" not in st.session_state:
            st.session_state.chat_context = ""
        if "selected_ollama_model" not in st.session_state:
            st.session_state.selected_ollama_model = ""

        # Initial connection check if enabled
        if self.enabled:
            self.check_connection()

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

    def set_context(self, context):
        """Set the transcription context for the chat"""
        if self.enabled:
            st.session_state.chat_context = context

    def render_context_preview(self):
        """Show context preview"""
        if not self.enabled:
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
        if prompt := st.chat_input("Ask a question about the transcript..."):
            if not self.is_connected:
                st.error("Ollama is not connected.")
                return

            if not st.session_state.chat_context:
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

                    # Construct the prompt with context
                    system_prompt = (
                        "You are a helpful AI assistant for a Project Manager. "
                        "Answer questions based ONLY on the provided context below. "
                        "If the answer is not in the context, say you don't know. "
                        "Keep answers concise and professional.\n\n"
                        f"CONTEXT:\n{st.session_state.chat_context}"
                    )

                    messages = [
                        SystemMessage(content=system_prompt),
                        HumanMessage(content=prompt)
                    ]

                    # Stream the response
                    for chunk in chat.stream(messages):
                        if chunk.content:
                            full_response += chunk.content
                            message_placeholder.markdown(full_response + "▌")
                    
                    message_placeholder.markdown(full_response)
                    
                    # Save to history
                    st.session_state.messages.append({"role": "assistant", "content": full_response})

                except Exception as e:
                    error_msg = f"Error communicating with Ollama: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})