import fitz  # PyMuPDF
import streamlit as st
from transformers import pipeline, BartTokenizer
from PIL import Image
import os
import io


# Function to extract text from PDF
def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    full_text = ""
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text("text")
        full_text += text + "\n"
    return full_text


# Clean extracted text to remove unwanted parts like page numbers, headers, footers
def clean_text(text):
    lines = text.split('\n')
    cleaned_lines = []
    
    # Filter out lines that are too short or contain only page numbers, footers, etc.
    for line in lines:
        if len(line.strip()) > 5 and not line.strip().isdigit():
            cleaned_lines.append(line.strip())
    
    return '\n'.join(cleaned_lines)


# Function to split text into smaller chunks for summarization
def split_text(text, max_chunk_size=1024):
    words = text.split()
    chunks = []
    current_chunk = []
    
    for word in words:
        current_chunk.append(word)
        if len(' '.join(current_chunk)) > max_chunk_size:
            chunks.append(' '.join(current_chunk[:-1]))  # add the current chunk
            current_chunk = [word]  # start a new chunk
    if current_chunk:
        chunks.append(' '.join(current_chunk))
    
    return chunks


# Function to summarize text
def summarize_text(text, model_name="facebook/bart-large-cnn", max_length=200, min_length=50):
    summarizer = pipeline("summarization", model=model_name)
    
    # Split the text into smaller chunks if necessary
    chunks = split_text(text)
    summaries = []
    
    for chunk in chunks:
        summary = summarizer(chunk, max_length=max_length, min_length=min_length, do_sample=False)
        summaries.append(summary[0]['summary_text'])
    
    return ' '.join(summaries)


# Streamlit app to upload PDF and summarize
def pdf_summarizer_app():
    st.title("PDF Summarizer")

    # Upload PDF file
    uploaded_file = st.file_uploader("Upload a PDF file", type="pdf")
    
    if uploaded_file:
        with open("temp.pdf", "wb") as f:
            f.write(uploaded_file.read())

        # Extract text from the uploaded PDF
        extracted_text = extract_text_from_pdf("temp.pdf")
        cleaned_text = clean_text(extracted_text)

        # Display the cleaned text
        st.subheader("Cleaned Text:")
        st.text_area("Cleaned Text", cleaned_text, height=300)

        # Generate a summary of the cleaned text
        st.subheader("Summary:")
        summary = summarize_text(cleaned_text, max_length=200, min_length=50)
        st.write(summary)


# Run the Streamlit app
if __name__ == "__main__":
    pdf_summarizer_app()
