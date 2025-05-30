import streamlit as st
import speech_recognition as sr
from pydub import AudioSegment
import os

# Set ffmpeg path manually if ffmpeg is not in your system PATH
# If ffmpeg is in your PATH, you don't need this line
AudioSegment.ffmpeg = "C:/ffmpeg/bin/ffmpeg.exe"  # Ensure this is the correct path to ffmpeg on your system

# Function to convert audio file to text
def audio_to_text(audio_file):
    recognizer = sr.Recognizer()

    try:
        # If the uploaded file is not wav, convert it
        if audio_file.type != 'audio/wav':
            audio = AudioSegment.from_file(audio_file)
            audio = audio.set_channels(1).set_frame_rate(16000)
            audio.export("temp_audio.wav", format="wav")
            audio_file_path = "temp_audio.wav"
        else:
            audio_file_path = audio_file

        # Recognize speech using Google's recognition service
        with sr.AudioFile(audio_file_path) as source:
            audio = recognizer.record(source)
            text = recognizer.recognize_google(audio)
            return text
    except sr.UnknownValueError:
        return "Google Speech Recognition could not understand the audio"
    except sr.RequestError:
        return "Could not request results from Google Speech Recognition service"
    except Exception as e:
        return str(e)

# Streamlit UI
st.title('Audio to Text Summarzier')

# File upload
uploaded_audio = st.file_uploader("Upload an audio file", type=["mp3", "wav", "m4a", "flac"])

if uploaded_audio is not None:
    # Display audio file in the Streamlit app
    st.audio(uploaded_audio, format="audio/wav")

    # Convert the audio to text when the button is pressed
    if st.button("Convert to Text"):
        with st.spinner('Converting...'):
            # Call the audio_to_text function
            text_output = audio_to_text(uploaded_audio)

            # Display the converted text or an error message
            st.subheader("Converted Text")
            st.write(text_output)

        # Clean up the temporary file after conversion
        if os.path.exists("temp_audio.wav"):
            os.remove("temp_audio.wav")

#Apologies for the issue with the links! Here are clickable links to the sample MP3 files:

#Simple Speech Sample (MP3):

#Speech Sample 1 (MP3)
#TED Talk Sample (MP3):

#TED Talk Sample (MP3)
#Another Speech Sample (MP3):

#Another Speech Sample (MP3)