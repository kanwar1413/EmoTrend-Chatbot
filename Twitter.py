import streamlit as st
import os
import pickle
import joblib
from dotenv import load_dotenv
import google.generativeai as genai

st.set_page_config(page_title="Sentiment Analysis and Q&A Bot")

# Load the environment variables
load_dotenv()


# Load the trained sentiment analysis model and vectorizer
@st.cache_resource
def load_model():
    modelfilename = 'trained_model.sav'
    vectorizerfilename = 'tfidf_vectorizer.pkl'

    # Load the sentiment analysis model
    with open(modelfilename, 'rb') as model_file:
        model = pickle.load(model_file)
    print("Model loaded successfully.")

    # Load the vectorizer
    with open(vectorizerfilename, 'rb') as vectorizer_file:
        vectorizer = joblib.load(vectorizer_file)
    print("Vectorizer loaded successfully.")

    return model, vectorizer


model, vectorizer = load_model()

# Configure Google Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Initialize Gemini chat
gemini_model = genai.GenerativeModel("gemini-pro")
chat = gemini_model.start_chat(history=[])


# Function to get Gemini response
def get_gemini_response(question):
    response = chat.send_message(question, stream=True)
    return response


# Streamlit UI

st.title("Sentiment Analysis and AI Chatbot")
st.write("Analyze the sentiment of tweets and ask questions to the Gemini AI.")

# Selectbox for navigating between pages (Chat or Chat History)
page = st.selectbox("Choose a page", ["Chat", "Chat History"])

if 'chat_history' not in st.session_state:
    st.session_state['chat_history'] = []

# Chat Page
if page == "Chat":
    st.write("### Twitter Sentiment Analysis Bot")
    st.info(
        "Hello! Type in any tweet, and I'll tell you if it's positive or negative and recommend some hashtags that you can use. Or ask me a question!")

    # User input for tweet sentiment analysis
    user_input = st.text_input("Enter tweet text or ask a question:")

    if user_input:
        # Check if the input is a tweet for sentiment analysis
        if user_input.startswith("Tweet:"):
            # Perform sentiment analysis on the tweet
            tweet_message = user_input[6:].strip()  # Remove "Tweet:" prefix
            tweet_vectorized = vectorizer.transform([tweet_message])
            sentiment = model.predict(tweet_vectorized)[0]

            # Map sentiment to positive/negative
            sentiment_label = "positive" if sentiment == 1 else "negative"

            # Respond with sentiment analysis
            sentiment_response = f"This tweet is {sentiment_label}."
            st.subheader("Response :")
            st.write(f"**You:** {tweet_message}")
            st.write(f"**Bot:** {sentiment_response}")
            st.session_state['chat_history'].append(("You", user_input))
            st.session_state['chat_history'].append(("Bot", sentiment_response))
        else:
            # Process general questions with Gemini AI
            response = get_gemini_response(user_input)

            # Add user input and response to chat history
            st.session_state['chat_history'].append(("You", user_input))

            st.subheader("Response :")
            for chunk in response:
                st.write(chunk.text)
                st.session_state['chat_history'].append(("Bot", chunk.text))



# Chat History Page
elif page == "Chat History":
    st.subheader("Chat History: ")

    if len(st.session_state['chat_history']) == 0:
        st.write("No chat history yet.")
    else:
        for role, text in st.session_state['chat_history']:
            st.write(f"{role}: {text}")

    # Button to clear history
    if st.button("🗑️ Clear Chat History"):
        del st.session_state['chat_history']
        st.write("Chat history has been cleared.")
        st.rerun()  # Reload to update the UI after clearing history
