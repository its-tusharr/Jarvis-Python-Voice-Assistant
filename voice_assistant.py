import speech_recognition as sr
from gtts import gTTS
import pygame
import datetime
import wikipedia
import webbrowser
import os
import pywhatkit

ASSISTANT_NAME = "Jarvis"
WAKE_WORD = "jarvis"

# initialize the audio mixer once at the start to be ready to play sounds.
try:
    pygame.mixer.init()
except Exception as e:
    print(f"FATAL: Could not initialize pygame mixer: {e}")
    exit()

def speak(text):
    """
    Converts a given text string to speech using gTTS and plays it with Pygame.
    
    Args:
        text (str): The text to be spoken.
    """
    print(f"{ASSISTANT_NAME}: {text}")
    try:
        tts = gTTS(text=text, lang='en', tld='co.in')
        audio_file = "speech.mp3"
        tts.save(audio_file)
        
        # Load and play the audio file
        pygame.mixer.music.load(audio_file)
        pygame.mixer.music.play()
        
        # This loop is crucial. It waits for the audio to finish playing
        # before the program continues.
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
        
    except Exception as e:
        print(f"Error in speak function: {e}")
    finally:
        # This 'finally' block ensures the temporary file is always removed,
        # even if an error occurs.
        if 'audio_file' in locals() and os.path.exists(audio_file):
            pygame.mixer.music.unload() # Release the file before deleting
            os.remove(audio_file)

def listen_for_command():
    """
    Listens for audio from the microphone and converts it to text using Google's API.

    Returns:
        str or None: The recognized text in lowercase, or None if recognition fails.
    """
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("\nListening...")
        recognizer.pause_threshold = 1
        recognizer.adjust_for_ambient_noise(source, duration=1)
        try:
            audio = recognizer.listen(source, timeout=6, phrase_time_limit=6)
        except sr.WaitTimeoutError:
            return None # Not an error, just means the user was silent.

    try:
        print("Recognizing...")
        command = recognizer.recognize_google(audio, language='en-in')
        print(f"User said: {command}")
        return command.lower()
    except sr.UnknownValueError:
        print("Sorry, I could not understand the audio.")
        return None
    except sr.RequestError:
        speak("Sorry, I'm having trouble connecting to the speech service.")
        return None

def process_user_command(command):
    """
    Analyzes the user's command and performs the corresponding action.

    Args:
        command (str): The user's voice command.
    
    Returns:
        bool: True to continue the main loop, False to exit.
    """
    if 'play' in command and 'on youtube' in command:
        video = command.replace('play', '').replace('on youtube', '').strip()
        if video:
            speak(f"Playing {video} on YouTube.")
            pywhatkit.playonyt(video)
        else:
            speak("What video would you like to play on YouTube?")

    elif 'play' in command and 'on spotify' in command:
        song = command.replace('play', '').replace('on spotify', '').strip()
        if song:
            speak(f"Opening Spotify to play {song}")
            webbrowser.open(f"https://open.spotify.com/search/{song}")
        else:
            speak("Which song should I play on Spotify?")

    elif 'search on wikipedia' in command:
        query = command.replace("search on wikipedia", "").strip()
        if query:
            speak(f"Searching for {query} on Wikipedia...")
            try:
                results = wikipedia.summary(query, sentences=2)
                speak("According to Wikipedia")
                speak(results)
            except Exception:
                speak(f"Sorry, I couldn't find any reliable results for {query}.")
        else:
            speak("What would you like to search for on Wikipedia?")

    elif 'search on google' in command:
        query = command.replace("search on google", "").strip()
        if query:
            speak(f"Searching for {query} on Google.")
            webbrowser.open(f"https://www.google.com/search?q={query}")
        else:
            speak("What would you like me to search for?")

    elif 'open youtube' in command:
        speak("Opening YouTube...")
        webbrowser.open("https://youtube.com")

    elif 'open google' in command:
        speak("Opening Google...")
        webbrowser.open("https://google.com")

    elif 'open github' in command:
        speak("Opening GitHub...")
        webbrowser.open("https://github.com/")

    elif 'open' in command:
        site = command.replace('open', '').strip().replace(' ', '')
        if site:
            speak(f"Opening {site}...")
            webbrowser.open(f"https://{site}.com")
        else:
            speak("Which website should I open?")

    elif 'time' in command:
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {current_time}")

    elif 'date' in command:
        current_date = datetime.date.today().strftime("%B %d, %Y")
        speak(f"Today's date is {current_date}")

    elif 'thank you' in command:
        speak("It's my pleasure, sir.")

    elif 'stop' in command or 'exit' in command or 'quit' in command:
        speak("Goodbye, sir! Shutting down.")
        return False  # Return False to signal the main loop to exit
        
    else:
        speak("I'm not sure how to do that yet.")
        
    return True # Return True to signal the main loop to continue

def main():
    """
    The main entry point of the script. It handles the initial greeting
    and runs the primary loop to listen for the wake word.
    """
    # Greet the user once on startup.
    hour = datetime.datetime.now().hour
    if 0 <= hour < 12: greeting = "Good Morning!"
    elif 12 <= hour < 18: greeting = "Good Afternoon!"
    else: greeting = "Good Evening!"
    speak(f"{greeting} I am {ASSISTANT_NAME}. Say '{WAKE_WORD}' to activate me.")

    is_running = True
    while is_running:
        print(f"\nSay '{WAKE_WORD}' to activate...")
        command = listen_for_command()

        if command and WAKE_WORD in command:
            speak("At your service, sir. How can I help you?")
            command = listen_for_command()
            if command:
                is_running = process_user_command(command)
            else:
                speak("I didn't hear a command. Going back to sleep.")
        elif command:
            print(f"DEBUG: Ignored command '{command}' because it did not contain the wake word.")

# This standard Python construct ensures that main() is called only when
# the script is executed directly (not when imported as a module).
if __name__ == "__main__":
    main()
