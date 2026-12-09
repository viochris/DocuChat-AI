# 📚 Gemini Long-Context Chat (DocuChat AI)

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Gemini%203.5%20Flash-8E75B2?logo=google&logoColor=white)
![Status](https://img.shields.io/badge/Status-Stable-brightgreen)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://gemini-long-context-chat-app.streamlit.app/)

## 📌 Overview
**DocuChat AI** is a document analysis chat application built with Streamlit and Google's Gemini API. You upload PDF, TXT, or Markdown files in the sidebar, ask questions in a chat box, and the AI answers using the content of those files. It can summarize a document, compare several files, explain a concept from the text, or turn the material into practice questions.

What makes it different is how it reads your documents. Traditional **RAG (Retrieval-Augmented Generation)** systems split documents into small chunks, store them in a vector database, and retrieve only the few chunks that look relevant to each question. DocuChat AI takes a **"Full Context" approach** instead. For every question it sends the *entire* content of your uploaded documents, together with the conversation so far, directly to **Gemini 3.5 Flash**. The model has a very large context window, which is the amount of text it can read in a single request. According to Google's model documentation, the input limit of Gemini 3.5 Flash is 1,048,576 tokens, which is about one million tokens. A token is a small piece of text, roughly a short word or part of a longer word.

**Why this approach?**
* **No Chunking Loss:** Nothing is cut out or filtered before the model reads your documents, so the answer does not depend on a retrieval step finding the right pieces of text.
* **Global Reasoning:** The AI sees the document as a whole, so it can connect information from Page 1 to Page 100.
* **Simplicity:** No Vector Databases (Pinecone/Chroma) or Embedding models are required.

> 🔗 **Try it live:** [DocuChat AI on Streamlit Cloud](https://gemini-long-context-chat-app.streamlit.app/). You will need your own Google Gemini API key.

### ✨ At a Glance
* 📂 **Upload and ask.** Drop in PDF, TXT, or MD files and chat with them in natural language.
* 🧠 **Full context.** The whole document set and the chat history are sent with every question.
* 🌐 **Answer in your language.** Choose English or Indonesian, and the AI answers in that language even when the documents are in another one.
* 📊 **Token visibility.** The app shows how many input tokens each question uses.
* 🛡️ **Grounded answers.** The AI is instructed to answer only from your files and to say so when the answer is not there.

---

## ✨ Key Features

### 🧠 Full Context "Brute Force"
Leveraging Gemini's ability to handle a very large amount of text, the app sends the **entire dataset** plus the **conversation history** with every prompt. This gives the model everything it needs to answer complex questions that involve multiple parts of a document. "Brute force" here means the app does not try to be selective about what the model reads. It simply gives the model all of it each time.
* **Documents are re-sent for every question.** The app does not remember the files on the model side. Every question builds a fresh request that contains the files again.
* **History is sent as text.** Earlier messages are added to the request as a block that starts with "PREVIOUS CONVERSATION HISTORY", followed by one line per message labelled "User" or "AI". The current question is added last under "CURRENT USER QUESTION".

### 🌐 Strict Language Enforcement
Standard chatbots often "slip" into the language of the document. DocuChat AI adds a **System Instruction Override** to prevent this. A system instruction is a set of rules that the model receives before the user's message. Users can choose between **English** and **Indonesian** in the sidebar, and the instruction tells the model to ignore the language of the question and the language of the documents. It must write its thinking and final answer in the selected language. For example, a question written in Indonesian can be answered in English, as the gallery below shows.

### 🎯 Grounded and Cited Answers
The system instruction also sets the working rules of the assistant:
* **Grounding:** Answer using only the information found in the provided documents.
* **Citation:** Mention the source file name to back up claims.
* **Limitation:** If the answer is not in the documents, say "I cannot find that information in the provided documents" instead of guessing.
* **Tone:** Professional, technical, and concise.
* **Context:** Use the conversation history to understand follow-up questions.

The temperature is set to `0.3`. Temperature controls how much randomness the model uses when it writes, and a low value keeps answers closer to the source text.

### 📂 Multi-Format Support
* **PDFs:** Sent to Gemini as binary data (the raw bytes of the file) with the PDF type, so Gemini reads the PDF itself and the app does not extract the text first.
* **Text & Markdown:** The app reads the file as text and wraps it with clear boundary markers (`=== START OF FILE: name ===` and `=== END OF FILE ===`) so the AI can tell where each file begins and ends.
* **Multiple files:** Several files can be uploaded at once and are all sent together.

### 📊 Token Awareness
Since this method is token-heavy, the app includes a built-in **Token Counter**. Before the answer is generated, the app asks Gemini to count the input tokens of the request and shows the result as "Input Tokens: N tokens sent to model" for every message. The count covers the uploaded documents, the conversation history, and the current question. It does not include the system instruction, so the real total is slightly higher. The counting is a separate request to the API, made just before the answer is generated.

### ⚡ Professional UX
* **Real-time Streaming:** The answer is displayed piece by piece as it arrives, with a typing cursor (▌) at the end of the text until it is finished.
* **Built-in Help Center:** Collapsible **"📖 How to Use"** and **"❓ FAQ"** sections in the sidebar give instant guidance on workflows and troubleshooting without leaving the app.
* **Status Indicators:** A status panel shows every background step while a question is processed: parsing the documents, synchronizing the conversation memory, contextualizing the question, analyzing token usage, and finally waiting for Gemini.
* **Safety Rails:** The four adjustable safety categories (harassment, hate speech, sexually explicit content, and dangerous content) are set to `BLOCK_ONLY_HIGH`, so content in those categories is blocked only when it is rated as highly likely to be unsafe. This reduces the chance that valid documents are blocked by over-sensitive filters.
* **Friendly Error Messages:** The app has dedicated messages for an exhausted quota, an invalid API key, safety restrictions, and corrupt or unsupported files, and it shows any other error together with its details.

---

## 🎯 Context & Problem Statement

DocuChat AI is built around a common situation: you have documents full of information, but you need a specific answer, a summary, or a comparison and you do not want to read every page. Several things make that harder than it needs to be. Each one below describes a real friction point that the app is designed around, and the sections after it explain how the app answers each of them.

### 📚 The Problems
1. **Finding information in long documents is slow.** Looking for one clause in a contract, one method in a paper, or the differences between two reports means reading and re-reading many pages.
2. **Retrieval-based chatbots can miss context.** In a RAG system, the quality of an answer depends on how the document was chunked and on whether the retrieval step picks the right chunks. If the needed information is split across chunks or spread over distant pages, the answer can be incomplete.
3. **Documents are not always in the language you prefer.** A reader who is more comfortable in Indonesian, for example, may still have to work with English journals.
4. **General chatbots do not always stay inside your files.** A chatbot may mix in general knowledge, which makes it hard to know whether a statement really comes from your document.
5. **Using a lot of text is costly, and the cost is often invisible.** Sending whole documents with every question uses many tokens, and without any feedback it is easy to burn through an API quota without noticing.

### 💡 The Solution
Each of them maps onto a part of the application:
1. 📂 **Addressing slow reading.** The user uploads the files and asks questions in plain language. The model reads the files and returns a summary, a comparison, or a specific answer.
2. 🧠 **Addressing missed context.** The app skips chunking and retrieval. The full documents and the conversation history are sent with every question, so the model can reason over the whole text.
3. 🌐 **Addressing the language gap.** A language selector and a strict system instruction make the AI answer in English or Indonesian, whatever the language of the question or the documents.
4. 🎯 **Addressing answers that drift away from the files.** The system instruction tells the model to use only the provided documents, to cite the source file name, and to say clearly when the answer cannot be found.
5. 📊 **Addressing hidden cost.** The token counter shows the size of every request, so users can see how much each question uses.

### 🧩 Problem, Solution, and Where It Lives in the Code

| Problem | How DocuChat AI addresses it | Where to find it in `belajar.py` |
| :--- | :--- | :--- |
| Slow reading of long documents | Upload files, then ask questions in a chat | File uploader in the sidebar and the chat input section |
| Context lost by chunking and retrieval | Full documents and chat history sent with every question | Step 1 (document ingestion) and Step 2 (conversation memory) of the AI workflow |
| Documents in another language | Language selector plus a strict language rule in the system instruction | `target_language` selector and `system_instruction` |
| Answers not tied to the files | Grounding, citation, and "cannot find" rules | `system_instruction` |
| Invisible token cost | Token count shown before every answer | Step 4 (token calculation) using `count_tokens` |

### 🧭 Why This App Was Built
The idea behind DocuChat AI is that, for a small set of documents, a simple and direct approach can work very well: let the model read everything. The tagline of the project says it best: *"Sometimes, the best retrieval strategy is to just read everything."* The app removes the need for a vector database and an embedding model, keeps the setup simple, and gives the user clear feedback about what is happening and how many tokens are used.

It is also meant to be honest about the trade-off. Reading everything gives the model the most complete view, but it costs more tokens and more time than retrieval. That is why the app includes a token counter, recommends small batches of files, and explains the limitations below.

---

## 🛠️ Tech Stack
* **Engine:** Google Gemini 3.5 Flash (model name `gemini-3.5-flash`, via the `google-genai` SDK).
* **Interface:** Streamlit.
* **Language:** Python.

### 🧩 Component Roles
The table below lists each part of the app, the tool used for it, and what that tool is responsible for.

| Layer | Tool | Role |
| :--- | :--- | :--- |
| **Frontend & state** | Streamlit (`st.session_state`, sidebar, chat UI, status panel) | Page layout, API key input, language selector, file upload, chat display, and the in-session conversation history |
| **File intake** | `st.file_uploader` and `types.Part.from_bytes` | Accepts PDF, TXT, and MD files, sends PDFs as binary data, and wraps text files with start and end markers |
| **Model client** | `google-genai` (`genai.Client`) | Connects the app to the Gemini API using the user's API key |
| **Token counting** | `client.models.count_tokens` | Counts the input tokens of the request before the answer is generated |
| **Generation** | `client.models.generate_content_stream` with Gemini 3.5 Flash | Sends the request and receives the answer in pieces |
| **Instructions** | `system_instruction` | Sets the grounding, citation, tone, context, and language rules |
| **Safety** | `types.SafetySetting` with `BLOCK_ONLY_HIGH` | Blocks content in four categories only when it is rated as highly likely to be unsafe |
| **Memory** | `st.session_state["message"]` | Keeps the chat history for the open browser tab and turns it into text for each request |

---

## 🚀 How It Works
1.  **Setup:** The user enters a Google API Key and selects the response language.
2.  **Upload:** The user uploads PDF, TXT, or MD files.
3.  **Ask:** The user types a question in the chat box.
4.  **Build the request:** The app combines the files, the chat history, and the question.
5.  **Count tokens:** The app counts the input tokens and shows the result.
6.  **Generate:** Gemini 3.5 Flash writes the answer, and the app streams it to the screen and saves it in the chat history.

### 🔎 The Workflow in Detail
When a question is submitted, the app shows a status panel called "🚀 Orchestrating AI Workflow..." and runs five steps in order:
1.  **Parsing and digitizing document content.** Each uploaded file is checked by its extension. PDFs are attached as binary data. TXT and MD files are decoded as UTF-8 text and wrapped with `=== START OF FILE: name ===` and `=== END OF FILE ===` markers. The app then waits half a second so that the step is visible.
2.  **Synchronizing conversation memory.** The earlier messages in the chat, without the question that was just asked, are turned into a text block that starts with "PREVIOUS CONVERSATION HISTORY". Another half second pause follows.
3.  **Contextualizing user query.** The current question is added as "CURRENT USER QUESTION".
4.  **Analyzing token usage.** The app asks Gemini to count the input tokens of everything collected so far and displays the number in an info box.
5.  **Gemini 3.5 Flash is thinking.** The app builds the system instruction with the selected language, sets the safety thresholds and the temperature, and creates the streaming request. It then marks the status panel as complete and starts displaying the answer as it arrives.

After the answer is finished, it is saved in the chat history so that the next question can use it as context.

### 🔄 Application Flowchart

```mermaid
flowchart TD
    A["User enters Google API Key and selects response language (sidebar)"] --> B["Upload PDF, TXT, or MD files"]
    B --> C["User types a question in the chat box"]
    C --> D["Parse files: PDFs as binary data, TXT and MD as marked text"]
    D --> E["Add chat history and current question"]
    E --> F["Count input tokens and show the result"]
    F --> G["Create streaming request: Gemini 3.5 Flash with system instruction, safety settings, and temperature 0.3"]
    G --> H["Status panel marked complete"]
    H --> I["Answer streamed to the chat, piece by piece"]
    I --> J["Answer saved in the chat history"]
    J --> C
```

### 🧭 Interface Walkthrough
The page uses a wide layout with a sidebar for settings and a main area for the chat. The browser tab is titled "DocuChat AI" and the page heading reads "🤖 DocuChat: Chat with your Documents".

**Sidebar (⚙️ System Configuration)**
* **🔑 Enter Google API Key:** A password field for the Gemini API key.
* **🌐 Response Language:** A drop-down with English (the default) and Indonesian. Its help text explains that the AI answers in the selected language regardless of the document's language.
* **🔄 Clear Conversation:** Clears the stored chat history. It does not remove the uploaded files.
* **📂 Upload Knowledge Base:** A drag-and-drop uploader that accepts several PDF, TXT, or MD files at once. Below it, a green message shows how many files are ready, or a blue message asks the user to upload files.
* **📖 How to Use and ❓ FAQ:** Two collapsible panels. How to Use explains setup, uploading, language, chatting, and switching topics. The FAQ answers six questions: what an LLM is, why old or deleted files are still discussed, whether the API key is safe, why the app can be slow, whether scanned PDFs work, and what the file size limit is.

**Main area**
* **Warning banner:** While no API key is entered, a warning says "Access Denied: Please provide a valid Google API Key in the sidebar."
* **Chat history:** Earlier questions and answers, shown as chat bubbles.
* **Chat box:** "Ask specific questions about your documents..." at the bottom of the page.
* **Status panel and answer:** After a question is sent, the status panel shows the workflow steps and the token count, and the answer is streamed below it.

### 🔁 Session Behavior Worth Knowing
* The chat history lives in Streamlit session state, which is the temporary memory that Streamlit keeps for one open browser tab. Refreshing the page wipes it.
* The uploaded files are read again on every question. Removing a file from the uploader means it is no longer sent with new questions.
* The conversation history is sent as text with every question, including earlier answers. This is why information from a removed file can still appear if the chat is not cleared (see the Ghost Context explanation below).
* The API key is kept only in session state and is not saved by the app.

---

## 📦 Installation & Usage

### 📋 Prerequisites
* **Python** 3.11 or newer. At the time of writing, the latest releases of Streamlit and `google-genai` require it.
* **Package Manager** pip
* A **Google Gemini API Key** (subject to the quota limits of your Google account or plan)
* An internet connection, since the app calls the Gemini API

### 🛠️ Setup

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/viochris/DocuChat-AI.git
    cd DocuChat-AI
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the Application**
    ```bash
    streamlit run belajar.py
    ```

> 💡 **Tip:** A virtual environment is recommended to avoid dependency conflicts (`python -m venv venv`, then activate it before running `pip install`).

### 🗂️ Project Structure

```text
DocuChat-AI/
├── belajar.py            # Main Streamlit app: UI, file parsing, token count, streaming chat
├── requirements.txt      # Python dependencies
├── assets/               # Screenshots used in this README
│   ├── 01_initial_state.png
│   ├── 02_main_chat_ui.png
│   ├── 03_process_running.png
│   └── 04_process_complete.png
└── README.md
```

### 🚀 Usage Guide

1.  **Get API Key:** Obtain your free API Key from [Google AI Studio](https://aistudio.google.com/).
2.  **System Setup:** Enter the key and select your preferred **Response Language** (English/Indonesian) in the sidebar.
3.  **Upload:** Drag and drop your PDF, TXT, or MD files.
    * *Recommendation:* Upload **1-5 files** at a time.
    * *Why?* Exceeding this limit may cause the application to **freeze** or hit a **connection timeout**, can **confuse the AI** (reducing accuracy and increasing hallucinations), and **rapidly drains your Token Quota**.
4.  **Chat:** Ask questions like:
    * *"Summarize the methodology in the PDF"*
    * *"Compare the conclusions of these two text files"*
    * *"Buatkan soal latihan dari materi ini"* (Indonesian for "Create practice questions from this material")
5.  **Switching Topics (Important):**
    When changing subjects (for example, from Biology to Law), first remove the old files, then click **"🔄 Clear Conversation"**, and then upload the new files. This prevents "Ghost Context" (answers based on previously deleted files).

---

## 💡 Best Practices & FAQ
The application includes a built-in **Help Center (How to Use & FAQ)** at the bottom of the sidebar for quick reference. Here are the deeper technical details:

* **The "Ghost Context" Phenomenon (Why does it answer about File A when I ask about File B?):**
    You might upload a new document (File B), but the AI still answers using information from the previous document (File A).
    * *Why?* Removing a file from the upload widget only stops that file from being sent with new questions. The app also keeps the chat history in session state and sends it with every request. Earlier answers in that history may contain details from File A, so the model can still use them.
    * *Solution:* Click the **"🔄 Clear Conversation"** button to empty the stored chat history before starting a new topic.

* **File Quantity & Model Confusion:**
    * *Why limit files?* Even though Gemini has a large context window, uploading too many files (for example, more than 10 heavy PDFs) may lead to connection timeouts through Streamlit. This approach also **consumes a large number of tokens** and can **confuse the model**, especially when the topics are mixed.
    * *Result:* The model may struggle to find specific details because of the "noise" from irrelevant documents. Keep your context focused.

* **Creative Prompting:**
    Beyond summarization, try using the AI as a study aid.
    * *Prompt:* "Generate 10 multiple-choice questions with answers based on this PDF."
    * *Prompt:* "Explain the concept of 'X' from the document as if I were 5 years old."

---

## 📷 Gallery

This gallery walks through one full use of the app in four screenshots, from the empty starting screen to a finished answer. Each image has a short explanation of what it shows, what it is for, and what is happening in it.

### 1. Initial State & Security
![Initial State](assets/01_initial_state.png)
This is the screen right after the app opens, before an API key is entered and before any file is uploaded. In the sidebar, the **Enter Google API Key** field is empty, **Response Language** is set to English, and the **Upload Knowledge Base** box is waiting for files with the limit of 200MB per file for PDF, TXT, and MD. A blue message says "Please upload files to begin," and the **How to Use** and **FAQ** panels are collapsed at the bottom. In the main area, a yellow warning reads "Access Denied: Please provide a valid Google API Key in the sidebar." The chat box is still visible, but a question sent without a valid API key cannot be answered.

### 2. Interactive Document Chat
![Main Chat UI](assets/02_main_chat_ui.png)
This screenshot shows a normal conversation after the key and a file are provided. The API key field is filled, and the sidebar lists one uploaded file of 274.1KB with the green message "1 File(s) Ready for Analysis." The user asked, in Indonesian, for a detailed explanation of the contents of the document, and the finished status panel is collapsed above the answer. The AI answered in English, which matches the selected **Response Language**, even though the question was in Indonesian. This shows the language rule at work. The answer is organized into numbered sections and ends its points with source tags such as "[Source: file.pdf]". The tag shows a generic name, most likely because PDF files are sent to the model as raw data without their file names, so the model cannot read the real name of a PDF (see the limitations below).

### 3. AI Orchestration (In-Progress)
![Processing Step](assets/03_process_running.png)
This screenshot captures the status panel "🚀 Orchestrating AI Workflow..." while a question is being processed. The panel is expanded and lists the steps completed so far: parsing and digitizing the document content, synchronizing the conversation memory, contextualizing the user query, and analyzing token usage. It lets the user see that the app is working and which stage it has reached.

### 4. Completion & Token Analysis
![Process Complete](assets/04_process_complete.png)
This screenshot shows the status panel after the workflow finished. The label has changed to "✅ Insight Generated! Streaming response..." with a check mark, and the panel now also shows the blue info box "Input Tokens: 935 tokens sent to model," followed by the last line "Gemini 3.5 Flash is thinking...", which names the model that is working on the answer. The input token count gives users full visibility into how large the request was. In normal use, the panel collapses by itself once it is complete. Here it has been expanded by hand so that all the details are visible.

---

## ⚠️ System Limitations

### 🏗️ Architectural Limitations
* **Token usage.** Sending entire documents again and again consumes a high number of tokens. The longer the chat, the more history is added to every request.
* **Latency.** Response times increase with the size of the uploaded documents, because the model has to read all of them for every question.
* **Best use case.** The app is ideal for focused tasks such as analyzing 1-5 papers or contracts. It is not meant for querying large libraries (1000+ books), where a retrieval-based system fits better.
* **The answer can appear after the status already says it is complete.** In some runs, the status panel turns to "✅ Insight Generated! Streaming response..." but the answer does not show up right away, and the answer bubble stays empty for a while. This happens because of the order of the steps in the code. The `generate_content_stream` call of the `google-genai` SDK is lazy, which means it only prepares the request and does not send it until the app starts reading the answer pieces. In `belajar.py`, the status panel is marked complete right after this call, and the loop that reads the pieces runs afterwards, outside the status panel. So the real waiting time, which is the model reading all the documents and the history before it can write the first words, happens after the status already says "Insight Generated". The larger the documents, the longer this gap. The answer itself is not affected, but the status label says "complete" earlier than the request actually starts. This conclusion comes from reading the code and the SDK, and the exact length of the wait also depends on the model and on Google's servers. For the same reason, a problem that only appears at generation time, such as a rate limit, can show up after the status already says complete.
* **Session-only memory.** The chat history lives in Streamlit session state, so refreshing the page erases it and the files have to be uploaded again.
* **Bring your own API key.** The app uses the user's own Gemini key and its quota. When the quota is used up, the user has to wait before sending another question.
* **Input size limit.** The model can read about one million tokens in a single request. If the uploaded files and the history together are larger than that, the request fails.
* **Text files must be UTF-8.** TXT and MD files are decoded as UTF-8. A file saved with a different encoding can fail to load, and the app then shows an error message.
* **Real PDF names are not passed to the model.** Only TXT and MD files carry their names in the text markers. PDFs are sent as raw data, so source tags for PDFs may show a generic name such as "file.pdf" instead of the real file name.
* **The token count is slightly lower than the real total.** The count does not include the system instruction.

### 🔬 Model & Domain Limitations
* **Answers are not guaranteed to be correct.** The system instruction tells the model to stay inside the documents and not to hallucinate, but a language model can still make mistakes. Check important facts, numbers, and quotes against the original document.
* **Mixed topics reduce accuracy.** Uploading many files about unrelated subjects can confuse the model and lead to wrong details.
* **Language enforcement is instruction-based.** The language rule is part of the system instruction. It worked in the example shown in the gallery, but it guides the model and is not a technical filter.
* **Old context can leak into new topics.** If the chat history is not cleared when switching topics, earlier answers can influence new ones.

---

## 🚀 Future Work
* **Match the status label to the real progress.** Mark the status panel as complete only after the first piece of the answer arrives, or show a loading indicator while waiting for it.
* **Pass PDF file names to the model.** Add a short text label with the file name before each PDF so that source tags can show the real names.
* **Show the complete token usage.** Include the system instruction in the count, and display the usage information returned by the API after the answer.
* **Context caching.** Reuse the uploaded documents between questions with Gemini's context caching, so that repeated questions about the same files cost less.
* **Model selection in the UI.** Let users choose the Gemini model from the sidebar instead of keeping the model name fixed in the code.
* **More file formats.** Support formats such as DOCX and CSV in addition to PDF, TXT, and MD.
* **Chat export.** Let users download the conversation, and optionally keep it beyond a single session.
* **Hybrid mode for large libraries.** Combine retrieval with full context so that the app can handle far more documents than the current 1-5 file recommendation.

---
**Author:** [Silvio Christian, Joe](https://www.linkedin.com/in/silvio-christian-joe)
*"Sometimes, the best retrieval strategy is to just read everything."*
