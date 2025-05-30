import streamlit as st
import re
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, VideoUnavailable
from transformers import pipeline

# Function to extract video ID from YouTube URL
def extract_video_id(youtube_url):
    video_id = None
    youtube_url = youtube_url.strip()
    
    # Check for common YouTube URL patterns
    if "youtu.be" in youtube_url:
        video_id = youtube_url.split("/")[-1]
    elif "youtube.com" in youtube_url:
        video_id_match = re.search(r"v=([a-zA-Z0-9_-]+)", youtube_url)
        if video_id_match:
            video_id = video_id_match.group(1)
    return video_id

# Function to get YouTube video transcript
def get_video_transcript(youtube_url):
    try:
        # Extract video ID from the URL
        video_id = extract_video_id(youtube_url)
        if not video_id:
            return "Invalid YouTube URL. Could not extract video ID."

        # Attempt to get the transcript using the YouTube Transcript API
        transcript = YouTubeTranscriptApi.get_transcript(video_id)
        
        # Combine the transcript into a single string
        full_transcript = " ".join([item['text'] for item in transcript])
        return full_transcript

    except TranscriptsDisabled:
        return f"Transcripts are disabled for the video: {youtube_url}"
    
    except VideoUnavailable:
        return f"The video is unavailable: {youtube_url}"

    except Exception as e:
        return f"An error occurred: {str(e)}"

# Function to summarize the transcript using a pre-trained transformer model
def summarize_text(text):
    try:
        # Split the text into chunks if it's too long
        max_input_length = 1024  # Adjust if needed, based on token length (BART's max token limit)
        if len(text.split()) > max_input_length:
            chunks = [text[i:i + max_input_length] for i in range(0, len(text), max_input_length)]
        else:
            chunks = [text]

        # Load a pre-trained summarization model
        summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

        summary = ""
        for chunk in chunks:
            # Summarize each chunk
            chunk_summary = summarizer(chunk, max_length=150, min_length=50, do_sample=False)
            summary += chunk_summary[0]['summary_text'] + " "

        # Convert the summary into pointwise format (splitting sentences or sections)
        summary_points = summary.split(". ")
        pointwise_summary = "\n".join([f"{i+1}. {point.strip()}" for i, point in enumerate(summary_points)])

        return pointwise_summary.strip()

    except Exception as e:
        print("Summarization failed:", e)
        return f"Error in summarization: {str(e)}"

# Function to generate pointwise notes from the transcript
def generate_notes(text):
    try:
        if not text:
            return "No transcript text available."

        # Split the transcript into sentences or paragraphs
        sentences = text.split('. ')  # Adjust this split logic for paragraphs or more specific delimiters

        # Create pointwise notes (one point for each sentence or paragraph)
        points = [f"{i + 1}. {sentence.strip()}" for i, sentence in enumerate(sentences) if sentence.strip()]

        # Return the points as a string
        return "\n".join(points)

    except Exception as e:
        return f"Error generating notes: {str(e)}"

# Streamlit app layout
def main():
    st.title("video  to Text Summarzier")
    st.write("Enter YouTube video link below to fetch its transcript, summary, or notes.")
    
    # Input field for the YouTube video URL
    youtube_url = st.text_input("Enter YouTube Video URL:")

    if youtube_url:
        # Fetch the transcript
        transcript = get_video_transcript(youtube_url)
        
        # If the transcript was fetched successfully, show it and summarize or generate notes
        if isinstance(transcript, str) and "Invalid" in transcript:
            st.error(transcript)
        else:
            st.subheader("Transcript:")
            st.write(transcript)

            # Summarize the transcript
            summary = summarize_text(transcript)

            # If summarization fails, generate detailed notes
            if "Error in summarization" in summary:
                st.subheader("Detailed Notes:")
                notes = generate_notes(transcript)
                st.write(notes)
            else:
                st.subheader("Pointwise Summary:")
                st.write(summary)

# Run the Streamlit app
if __name__ == "__main__":
    main()
