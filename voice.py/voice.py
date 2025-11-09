import speech_recognition as sr
import pyttsx3
import requests

# Initialize recognizer and TTS engine
recognizer = sr.Recognizer()
engine = pyttsx3.init()

# ---- 🔊 Voice Setup: Female, pleasant tone ----
voices = engine.getProperty('voices')
for voice in voices:
    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
        engine.setProperty('voice', voice.id)
        break  # Use the first female voice found

# Optional: Adjust speech tone
engine.setProperty('rate', 175)     # Speaking speed (default ~200)
engine.setProperty('volume', 1.0)   # Max volume (0.0 to 1.0)

# ---- 🔐 Gemini API ----
GEMINI_API_KEY = 'AIzaSyDTbzeKlqU36m11ovY_3HRnUTgt9vgYQmY'
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

def speak(text):
    print("Bot:", text)
    engine.say(text)
    engine.runAndWait()

def listen():
    with sr.Microphone() as source:
        print("🎤 Listening...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)
    try:
        text = recognizer.recognize_google(audio)
        print("You said:", text)
        return text
    except sr.UnknownValueError:
        speak("Sorry, I could not understand your speech.")
        return ""
    except sr.RequestError as e:
        speak(f"Could not request results; {e}")
        return ""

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
    response = requests.post(GEMINI_API_URL, headers=headers, json=data)
    print("Response status:", response.status_code)

    if response.status_code == 200:
        result = response.json()
        try:
            # ✅ Extract and clean the bot's reply
            reply = result['candidates'][0]['content']['parts'][0]['text']
            return reply.strip()
        except Exception as e:
            return f"Error parsing Gemini response: {e}"
    else:
        return f"API request failed: {response.status_code} - {response.text}"

def main():
    while True:
        query = listen()
        if query:
            response = ask_gemini(query)
            speak(response)

if __name__ == "__main__":
    main()
