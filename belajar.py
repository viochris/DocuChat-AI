# ==============================================================================
# 0. REQUIRED LIBRARIES & DEPENDENCIES
# ==============================================================================
# Standard library for execution timing
import time

# Web framework and Google GenAI SDK for multimodal document processing
import streamlit as st
from google import genai
from google.genai import types


# ==============================================================================
# 1. SESSION STATE MANAGEMENT
# ==============================================================================
# Callback function to clear chat history and reset the active session
def reset_state():
    """Clear chat history to start a fresh conversation session."""
    st.session_state["message"] = []

# Initialize default session state keys if not already present
if "api_key" not in st.session_state:
    st.session_state["api_key"] = ""
if "message" not in st.session_state:
    st.session_state["message"] = []
if "document" not in st.session_state:
    st.session_state["document"] = None


# ==============================================================================
# 2. PAGE CONFIGURATION & HEADER
# ==============================================================================
# Configure page layout, title, and introductory description
st.set_page_config(page_title="DocuChat AI", page_icon="📚", layout="wide")
st.title("🤖 DocuChat: Chat with your Documents")
st.markdown(
    """
    **Unlock knowledge from your files.** Upload PDFs, Text files, or Markdown notes sidebar to start analyzing.
    """
)


# ==============================================================================
# 3. SIDEBAR CONFIGURATION & KNOWLEDGE BASE CONTROLS
# ==============================================================================
with st.sidebar:
    st.header("⚙️ System Configuration")

    # Securely capture the Google Gemini API key
    google_api_key = st.text_input("🔑 Enter Google API Key", type="password")
    st.session_state["api_key"] = google_api_key

    # Language selection widget for enforcing the AI's output language
    target_language = st.selectbox(
        "🌐 Response Language",
        options=["English", "Indonesian"],
        index=0,
        help="The AI will answer your questions in this selected language, regardless of the document's language."
    )

    # Button to clear conversation history
    st.button("🔄 Clear Conversation", on_click=reset_state)

    st.divider()

    # Multi-file uploader widget for supported document formats
    uploaded_files = st.file_uploader(
        label="📂 Upload Knowledge Base",
        type=["pdf", "txt", "md"],
        accept_multiple_files=True,
        help="Supported formats: PDF, TXT, MD. The AI will analyze text content from these files."
    )

    # Display upload status feedback
    if uploaded_files:
        st.success(f"✅ {len(uploaded_files)} File(s) Ready for Analysis")
    else:
        st.info("ℹ️ Please upload files to begin.")

    st.divider()

    # --------------------------------------------------------------------------
    # DOCUMENTATION & HELP EXPANDERS
    # --------------------------------------------------------------------------
    # Step-by-step usage guide
    with st.expander("📖 How to Use"):
        st.markdown(
            """
            **Step 1: System Setup**
            Get your API Key from Google AI Studio and enter it securely above.

            **Step 2: Upload Documents**
            Upload PDF, TXT, or MD files.   
            *Tip: You can upload multiple files to create a comprehensive knowledge base.*  
            *⚠️ Recommendation: Upload 1-5 files at a time to ensure optimal speed and avoid timeouts. Exceeding this limit may cause the application to freeze or fail to process the request, rapidly drain your token quota, and confuse the LLM (especially if the topics are different). Stick to focused batches of documents.*

            **Step 3: Select Language**
            Choose "Indonesian" or "English" for the AI's response language.
            
            **Step 4: Start Chatting**
            Ask questions about specific details, summaries, or comparisons between files.
            
            **Step 5: Switching Topics (Crucial!)**
            When moving to a new subject (e.g., from Law to Biology):
            1. Remove old files (click 'x' on file).
            2. **Click 'Reset Conversation'**.
            3. Upload new files.
              
            *Why Reset?* Deleting files is not enough. The AI still remembers the **Chat History**. If you don't reset, it will hallucinate information from the deleted files.  
            *Why Start Fresh?* Mixing unrelated files (e.g., Law + Math) confuses the model, wastes tokens/energy, and slows down the app.

            **💡 Pro Tips:**
            - *Specific:* "Summarize the methodology in the PDF."
            - *Comparative:* "What is the difference between file A and file B?"
            - *Study Aid:* "Generate 10 practice questions with answers to test my understanding."
            - *Clean Slate:* Always click **Reset Conversation** when switching topics!
            """
        )

    # Frequently Asked Questions
    with st.expander("❓ FAQ"):
        st.markdown(
            """
            **Q: What is an LLM?**  
            A: LLM (Large Language Model) is an AI trained on massive amounts of text to understand and generate human-like language. This app uses Google's **Gemini 2.5 Flash** model to analyze your documents.

            **Q: Why does it discuss old/deleted files?**  
            A: The AI remembers the *entire conversation history*. If you upload new files but don't clear the history, the AI might still refer to the old context.
            **Solution:** Always click the **"🔄 Clear Conversation"** button when starting a new topic or switching files.

            **Q: Is my API Key safe?**  
            A: Yes. It is processed in temporary session memory and is never stored on any server/database.

            **Q: Why is it sometimes slow?**  
            A: This app uses a "Full Context" method. It re-reads every page of your documents for *every* question to ensure maximum accuracy (no hallucination).

            **Q: Can I upload scanned PDFs?**  
            A: Yes, Gemini 2.5 Flash has Vision capabilities and can read text from images/scans.

            **Q: What is the file size limit?**  
            A: Streamlit defaults to 200MB per file, which is sufficient for most large e-books or reports.
            """
        )

# Global guard warning when the API key is missing
if not st.session_state["api_key"]:
    st.warning("⚠️ Access Denied: Please provide a valid Google API Key in the sidebar.")


# ==============================================================================
# 4. CHAT HISTORY RENDERING
# ==============================================================================
# Iterate through session state and display previous conversation messages
for msg in st.session_state["message"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg['content'])


# ==============================================================================
# 5. MAIN CHAT INPUT & AI PROCESSING WORKFLOW
# ==============================================================================
# Capture user query from the chat input bar
prompt_text = st.chat_input(placeholder="Ask specific questions about your documents...")

if prompt_text:
    # Append and render the user's message immediately
    st.session_state["message"].append({"role": "human", "content": prompt_text})
    with st.chat_message("human"):
        st.markdown(prompt_text)

    # Execute the document analysis and generation pipeline
    try:
        # Status container to display backend orchestration progress
        with st.status("🚀 Orchestrating AI Workflow...", expanded=True) as status:
            
            # Initialize the Google GenAI client
            client = genai.Client(api_key=st.session_state["api_key"])
            content_parts = []

            # ------------------------------------------------------------------
            # STEP 1: DOCUMENT INGESTION
            # Convert uploaded files into binary parts or delimited text blocks
            # ------------------------------------------------------------------
            st.write("📂 Parsing and digitizing document content...")
            
            if uploaded_files:
                for uploaded_file in uploaded_files:
                    filename = uploaded_file.name.lower()
                    
                    if filename.endswith('.pdf'):
                        # Attach PDF files directly as binary blobs
                        content_parts.append(
                            types.Part.from_bytes(
                                data=uploaded_file.getvalue(),
                                mime_type='application/pdf',
                            )
                        )
                    elif filename.endswith(".txt") or filename.endswith('.md'):
                        # Decode plain text and markdown files with explicit file boundary markers
                        text_data = uploaded_file.getvalue().decode("utf-8")
                        
                        text_part = f"""
                        === START OF FILE: {uploaded_file.name} ===
                        {text_data}
                        === END OF FILE ===
                        """
                        content_parts.append(text_part)
            
            time.sleep(0.5)

            # ------------------------------------------------------------------
            # STEP 2: CONTEXT RETRIEVAL
            # Inject prior conversation history excluding the current prompt
            # ------------------------------------------------------------------
            st.write("🧠 Synchronizing conversation memory...")
            
            history_context = "PREVIOUS CONVERSATION HISTORY:\n"
            for msg in st.session_state['message'][:-1]:
                role = "User" if msg["role"] == "human" else "AI"
                history_context += f"{role}: {msg['content']}\n"
            
            content_parts.append(history_context)
            time.sleep(0.5)

            # ------------------------------------------------------------------
            # STEP 3: QUERY INTEGRATION
            # Append the active user question to the payload
            # ------------------------------------------------------------------
            st.write("🔗 Contextualizing user query...")
            current_query = f"CURRENT USER QUESTION: {prompt_text}"
            content_parts.append(current_query)

            # ------------------------------------------------------------------
            # STEP 4: TOKEN CALCULATION
            # Compute total input tokens prior to model invocation
            # ------------------------------------------------------------------
            st.write("📊 Analyzing token usage...")
            count_resp = client.models.count_tokens(
                model="gemini-3.5-flash",
                contents=content_parts
            )
            token_count = count_resp.total_tokens
            st.info(f"ℹ️ Input Tokens: {token_count:,} tokens sent to model.")

            # ------------------------------------------------------------------
            # STEP 5: GENERATION & STREAMING
            # Configure system instructions, safety thresholds, and stream response
            # ------------------------------------------------------------------
            st.write("⚡ Gemini 2.5 Flash is thinking...")
            
            # System instruction enforcing grounding, citation, and target language
            system_instruction = f"""
            You are a highly capable Document Analysis AI.
            
            CORE INSTRUCTIONS:
            1. GROUNDING: Answer the user's question using ONLY the information found in the provided documents.
            2. CITATION: Always mention the source file name (e.g.,) to back up your claims.
            3. LIMITATION: If the answer is NOT in the documents, explicitly state: "I cannot find that information in the provided documents." Do not hallucinate.
            4. TONE: Professional, technical, and concise.
            5. CONTEXT: Use the 'Conversation History' to understand follow-up questions.
            
            6. ***CRITICAL LANGUAGE RULE***: 
            The user explicitly selected to receive answers in: **{target_language}**.
            - **IGNORE** the language of the user's question.
            - **IGNORE** the language of the provided documents.
            - You MUST translate your thought process and final answer entirely into **{target_language}**.
            - Example: If the user asks in English but {target_language} is 'Indonesian', you MUST answer in Indonesian.
            """

            # Configure safety settings to minimize false-positive content blocks
            safety_settings = [
                types.SafetySetting(
                    category="HARM_CATEGORY_HARASSMENT",
                    threshold="BLOCK_ONLY_HIGH"
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_HATE_SPEECH",
                    threshold="BLOCK_ONLY_HIGH"
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    threshold="BLOCK_ONLY_HIGH"
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_DANGEROUS_CONTENT",
                    threshold="BLOCK_ONLY_HIGH"
                ),
            ]

            # Assemble generation configuration with low temperature for factual grounding
            generate_config = types.GenerateContentConfig(
                temperature=0.3,
                system_instruction=system_instruction,
                safety_settings=safety_settings
            )

            # Initiate the streaming content generation request
            response_stream = client.models.generate_content_stream(
                model="gemini-3.5-flash",
                contents=content_parts,
                config=generate_config
            )

            # Mark orchestration status as complete before streaming output
            status.update(label="✅ Insight Generated! Streaming response...", state="complete", expanded=False)
        
        # ----------------------------------------------------------------------
        # STREAMING RESPONSE RENDERING
        # ----------------------------------------------------------------------
        with st.chat_message("ai"):
            placeholder = st.empty()
            full_text = ""

            # Iteratively render incoming text chunks with a typing cursor
            for chunk in response_stream:
                try:
                    if chunk.text:
                        full_text += chunk.text
                        placeholder.markdown(full_text + "▌") 
                except Exception:
                    # Silently bypass empty or safety-filtered chunks
                    pass

            # Render final output without the cursor
            placeholder.markdown(full_text)
            answer = full_text
                
    # ==========================================================================
    # 6. EXCEPTION HANDLING & ERROR ROUTING
    # ==========================================================================
    except Exception as e:
        error_msg = str(e)

        # Update status container to error state if initialized
        try:
            status.update(label="❌ Process Failed", state="error", expanded=True)
        except:
            pass

        # Handle API quota and rate limit errors (HTTP 429)
        if "429" in error_msg or "Quota exceeded" in error_msg or "Resource exhausted" in error_msg:
            answer = "🚨 **API Quota Exceeded**\n\nI cannot complete this request because the Google Gemini API limit has been reached.\n\n**Solution:** Please wait a minute before trying again."
            st.error(answer)

        # Handle invalid API key or permission errors (HTTP 400/403)
        elif "API key not valid" in error_msg or "403" in error_msg or "Permission denied" in error_msg:
            answer = "🔑 **Invalid API Key**\n\nAccess denied. Please check if the Google API Key entered in the sidebar is correct."
            st.error(answer)

        # Handle safety filter rejections
        elif "finish_reason" in error_msg and "SAFETY" in error_msg:
            answer = "🛡️ **Safety Restriction**\n\nThe AI refused to generate a response because the content (either the PDF or the Question) triggered Google's safety filters."
            st.warning(answer)
        
        # Handle corrupt or unsupported file payload errors
        elif "image bytes" in error_msg or "mime_type" in error_msg:
            answer = "📂 **File Error**\n\nOne of the uploaded files appears to be corrupted or has an unsupported format. Please try uploading a standard PDF or Text file."
            st.error(answer)

        # Handle all other unexpected system errors
        else:
            answer = f"❌ **System Error Occurred**\n\n**Details:** `{error_msg}`"
            st.error(answer)

    # Persist the AI response in session state history
    st.session_state["message"].append({"role": "ai", "content": answer})
