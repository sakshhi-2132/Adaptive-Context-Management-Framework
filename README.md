
# Adaptive Context Management Framework for Long-Context Generative AI Systems

## 1. Project Overview

This project focuses on developing an Adaptive Context Management Framework for Generative AI systems.

The framework stores important user information, retrieves relevant memories from previous conversations and provides selected context to an AI model to generate meaningful responses.

## 2. Objectives

- Store important information from conversations.
- Retrieve relevant memories when users ask questions.
- Reduce irrelevant context.
- Manage context within a token budget.
- Generate responses using Gemini AI.

## 3. Technologies Used

- Python
- Streamlit
- Google Gemini API
- SQLite
- Scikit-learn
- TF-IDF
- Cosine Similarity

## 4. Main Features

- Continuous chatbot interface.
- Long-term memory storage.
- Context retrieval using similarity.
- Context selection based on relevance and importance.
- AI-generated responses using Gemini.
- Conversation storage using SQLite.

## 5. Project Structure

```text
Adaptive_Context_Management/
│
├── ai_model.py
├── chat_app.py
├── context_manager.py
├── context_retrieval.py
├── context_selector.py
├── conversation_manager.py
├── database.py
├── memory_manager.py
├── streamlit_app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 6. Installation

Clone the repository:

```bash
git clone https://github.com/sakshhi-2132/Adaptive-Context-Management-Framework.git
```

Open the project folder:

```bash
cd Adaptive-Context-Management-Framework
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 7. Gemini API Setup

Create a Gemini API key using Google AI Studio.

Create a `.env` file in the project folder and add:

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload your API key to GitHub.

## 8. Run the Project

Initialize the database:

```bash
python database.py
```

Run the Streamlit application:

```bash
python -m streamlit run streamlit_app.py
```

## 9. GitHub Repository

https://github.com/sakshhi-2132/Adaptive-Context-Management-Framework

## 10. Conclusion

The project demonstrates how adaptive context management can help Generative AI systems store, retrieve and select relevant information from previous conversations to generate more context-aware responses.
