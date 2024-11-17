import streamlit as st
import os
import pickle
import joblib

from langchain.chat_models import ChatOpenAI
from langchain.chains import ConversationChain

# Set OpenAI API key (Replace 'your-api-key' with the actual key when you have one)
openai_api_key = os.getenv("OPENAI_API_KEY", "your-api-key")

# Initialize LangChain for OpenAI
llm = ChatOpenAI(model="gpt-3.5-turbo", openai_api_key=openai_api_key)
conversation = ConversationChain(llm=llm)


@st.cache_resource
def load_model():
    modelfilename = 'trained_model.sav'
    vectorizerfilename = 'tfidf_vectorizer.pkl'

    # Test model
    with open(modelfilename, 'rb') as model_file:
        model = pickle.load(model_file)
    print("Model loaded successfully.")

    # Test vectorizer
    with open(vectorizerfilename, 'rb') as vectorizer_file:
        vectorizer = joblib.load(vectorizer_file)
    print("Vectorizer loaded successfully.")

    return model, vectorizer

import pickle


model, vectorizer = load_model()

# Chat UI
st.title("Twitter Sentiment Analysis Bot")
st.write("Analyze the sentiment of tweets with a friendly chatbot.")

# Create a floating chat icon
if st.button("🤖 Chat with Bot", key="open_chat"):
    if "chat_open" not in st.session_state:
        st.session_state.chat_open = False
    st.session_state.chat_open = not st.session_state.chat_open

# Display the chat window if the chat is open
if st.session_state.get("chat_open", False):
    st.write("### Twitter Sentiment Chatbot")
    st.info("Hello! Type in any tweet, and I'll tell you if it's positive or negative.")

    # User input for tweet sentiment analysis
    user_message = st.text_input("Enter tweet text:")
    if user_message:
        # Use your model for sentiment analysis
        user_message_vectorized = vectorizer.transform([user_message])
        sentiment = model.predict(user_message_vectorized)[0]

        # Map sentiment to positive/negative
        sentiment_label = "positive" if sentiment == 1 else "negative"

        # Using LangChain to generate a response
        response = f"This tweet is {sentiment_label}."
        st.write(f"**You:** {user_message}")
        st.write(f"**Bot:** {response}")
