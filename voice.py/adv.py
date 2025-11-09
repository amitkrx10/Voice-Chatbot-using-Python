import speech_recognition as sr
import pyttsx3
import requests
import threading

# Initialize recognizer and TTS engine
recognizer = sr.Recognizer()
engine = pyttsx3.init()
engine_lock = threading.Lock()

# Set your Gemini API key and URL here
GEMINI_API_KEY = 'AIzaSyDTbzeKlqU36m11ovY_3HRnUTgt9vgYQmY'
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

# Speak function (thread-safe)
def speak(text):
    with engine_lock:
        print("Bot:", text)
        engine.say(text)
        engine.runAndWait()

# Listen from microphone
def listen():
    with sr.Microphone() as source:
        print("🎤 Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source)
    try:
        text = recognizer.recognize_google(audio)
        print("You said:", text)
        return text
    except sr.UnknownValueError:
        speak("Sorry, I could not understand your speech.")
        return ""
    except sr.RequestError as e:
        speak(f"Speech recognition error: {e}")
        return ""

# Query Gemini API
def ask_gemini(prompt):
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": GEMINI_API_KEY,
    }

    data = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }

    print("Sending request to Gemini API...")
    try:
        response = requests.post(GEMINI_API_URL, headers=headers, json=data)
    except requests.exceptions.RequestException as e:
        return f"Request error: {e}"

    if response.status_code == 200:
        try:
            result = response.json()
            raw_text = result['candidates'][0]['content']['parts'][0]['text']
            cleaned_text = raw_text.replace('\n', ' ').replace("role: model", "").strip()
            return cleaned_text
        except Exception as e:
            return "Sorry, I couldn't understand the response from Gemini."
    else:
        return f"API error {response.status_code}: {response.text}"

# Main loop
def main():
    speak("Hello! I'm ready to talk. Ask me anything.")
    while True:
        query = listen()
        if query:
            answer = ask_gemini(query)
            speak(answer)

if __name__ == "__main__":
    main()
