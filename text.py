import streamlit as st
from transformers import pipeline
from streamlit.components.v1 import html 

# Load the summarization model using Hugging Face
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

# Streamlit App UI
st.title('Text Summarizer')
st.write('Enter text below, and I will summarize it for you.')

# Text area for input
input_text = st.text_area("Enter text to summarize:")

# Button to trigger summarization
if st.button('Summarize'):
    if input_text:
        try:
            # Summarize the input text using the model
            summary = summarizer(input_text, max_length=100, min_length=50, do_sample=False)

            # Display the summary
            st.subheader("Summary:")
            st.write(summary[0]['summary_text'])

        except Exception as e:
            st.error(f"Unexpected Error: {e}")
    else:
        st.error("Please enter some text to summarize.")
