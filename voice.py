import time
from deep_translator import GoogleTranslator
from deep_translator.exceptions import TooManyRequests
import speech_recognition as sr

# Instantiate translators once instead of recreating them repeatedly
translators = {
    "Hindi": GoogleTranslator(source="en", target="hi"),
    "Spanish": GoogleTranslator(source="en", target="es"),
    "French": GoogleTranslator(source="en", target="fr"),
}

def safe_translate(text, target_name):
    """Translates text with a short delay and retry handling for HTTP 429."""
    if not text.strip():
        return ""
    for attempt in range(3):
        try:
            result = translators[target_name].translate(text)
            time.sleep(1.0)  # Space out requests to avoid triggering 429
            return result
        except TooManyRequests:
            wait_time = (attempt + 1) * 3
            print(f"Rate limited on {target_name}. Retrying in {wait_time}s...")
            time.sleep(wait_time)
    return "[Translation skipped: rate limit exceeded]"

user_input = input("Enter something: ")
if user_input.strip():
    print("Hindi:", safe_translate(user_input, "Hindi"))

# Initialize recognizer
recognizer = sr.Recognizer()

with sr.Microphone() as source:
    print("Please say something:")
    recognizer.adjust_for_ambient_noise(source, duration=0.5)
    audio = recognizer.listen(source)

try:
    user_input = recognizer.recognize_google(audio)
    print("You said:", user_input)
except sr.UnknownValueError:
    print("Sorry, could not understand the audio.")
    user_input = ""
except sr.RequestError as e:
    print(f"Could not request results; {e}")
    user_input = ""

if user_input:
    for lang in ["Hindi", "Spanish", "French"]:
        print(f"{lang}:", safe_translate(user_input, lang))
