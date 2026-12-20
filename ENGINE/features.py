# ===================== IMPORTS =====================
import sqlite3                      # local database (apps, web links, contacts)
import subprocess                   # run shell commands (used to launch WhatsApp)
import webbrowser                   # open URLs in the default browser
import pygame                       # plays the assistant start sound
import os                           # file paths, starting apps, running system commands
import time
import eel                          # connects this Python code to the HTML/JS front end
import sys
import wikipedia                    # short summaries for search results
import struct                       # converts raw microphone bytes to numbers
import time                         # (duplicate import, already imported above)
import sys                          # (duplicate import, already imported above)
import pyaudiowpatch                # Windows-friendly audio input library
sys.modules["pyaudio"] = pyaudiowpatch  # makes libraries that import "pyaudio" use pyaudiowpatch instead
import pvporcupine                  # offline wake-word ("hotword") detection
import pywhatkit as kit             # Google search and YouTube helpers
import pyautogui as autogui         # simulates keyboard presses
from urllib.parse import quote      # encodes text so it is safe inside a URL

from ENGINE.helper import  remove_words   # strips filler words from a command
from hugchat import hugchat                # (imported but not used in this file)
from google import genai                   # Google Gemini API client

# Add the parent folder to Python's import path so the ENGINE package can be found
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Settings and keys kept in a separate config file
from ENGINE.config import ASSISTANT_NAME, MASTER_TUHIN , PICOVOICE_ACCESS_KEY ,GEMINI_CLIENT_API_KEY
# Text-to-speech and speech-to-text helpers
from ENGINE.command import speak, speakwithout, takecommand



# ===================== DATABASE =====================
# Opens "<ASSISTANT_NAME>.db". It holds the tables sys_command (app paths),
# web_command (website URLs) and contacts (names and phone numbers).
con = sqlite3.connect(f"{ASSISTANT_NAME}.db")
cursor = con.cursor()

# ===================== ASSISTANT SOUND =====================
# Playing assistant sound function

# @eel.expose lets the JavaScript side call this with eel.playAssistantSound()()
@eel.expose
def playAssistantSound():
    pygame.mixer.init()   # start the audio system

    music_dir = r"FRONTEND/ASSETS/audio/startSound.mp3"  # Raw string to avoid issues with backslashes

    # Stop early if the sound file is missing
    if not os.path.isfile(music_dir):
        print(f"File not found: {music_dir}")
        return

    try:
        # Load the sound
        sound = pygame.mixer.Sound(music_dir)
        # Play the sound
        sound.play()
        print("Playing assistant sound...")
        # Wait for the sound to finish playing
        time.sleep(sound.get_length())
    except Exception as e:
        print(f"Error playing sound: {e}")


# ===================== HOTWORD (WAKE WORD) ===================== NOTE: This function is not working we have to solve it
# Hotword detection function
# Listens to the microphone all the time. When a wake word is heard,
# it presses Win+J, which the front end treats as "start listening".

def hotword():
    porcupine = None
    paud = None
    audio_stream = None
    try:
        # Built-in keywords must be lowercase and valid in pvporcupine
        wake_words = [ F"{ASSISTANT_NAME}","jarvis", "alexa", "hey siri"]
        # Add the assistant name in lowercase if it is a built-in keyword and not already listed
        if ASSISTANT_NAME.lower() in pvporcupine.KEYWORDS and ASSISTANT_NAME.lower() not in wake_words:
            wake_words.append(ASSISTANT_NAME.lower())

        # Create the wake word engine for these keywords
        porcupine = pvporcupine.create(
            # access_key=PICOVOICE_ACCESS_KEY,
            keywords=wake_words,
            ) 
        # Open the microphone with the format Porcupine needs
        paud = pyaudiowpatch.PyAudio()
        audio_stream = paud.open(
            rate=porcupine.sample_rate,
            channels=1,
            format=pyaudiowpatch.paInt16,
            input=True,
            frames_per_buffer=porcupine.frame_length
        )
        print(f"Hotword detection active. Listening for: {wake_words}...")

        # Endless loop: read audio and check it for a wake word
        while True:
            # Read one chunk of audio
            keyword = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
            # Convert the raw bytes into a tuple of 16-bit numbers
            keyword = struct.unpack_from("h" * porcupine.frame_length, keyword)

            # Returns the index of the detected word, or -1 if none
            keyword_index = porcupine.process(keyword)

            if keyword_index >= 0:
                print(f"Hotword detected: '{wake_words[keyword_index]}'")
                autogui.hotkey("win", "j")   # triggers the JS shortcut in controller.js
                time.sleep(2)                # pause so it doesn't trigger twice

    except KeyboardInterrupt:
        print("Hotword detection stopped.")
    except Exception as e:
        print(f"Hotword error: {e}")
    finally:
        # Always release the engine and microphone
        if porcupine is not None:
            porcupine.delete()
        if audio_stream is not None:
            audio_stream.close()
        if paud is not None:
            paud.terminate()




# ===================== CHATBOT (GEMINI) =====================
# chat bot(with Gemini) function
# Sends the question to Gemini and speaks a short answer.

def chatBot(query):
    try:
        # Initialize the Gemini client once
        client = genai.Client(api_key=f"{GEMINI_CLIENT_API_KEY}")  # Replace with your actual Gemini API key
        query = str(query)
        # Prompt: sets the assistant's personality and asks for a short spoken-style answer
        user_input = (
f"You are {ASSISTANT_NAME}, a smart desktop AI assistant created by {MASTER_TUHIN}. "
f"Answer this question in under 25 words using natural, spoken English. "
f"Do not use markdown, asterisks, bullet points, emojis, or filler words like 'ah' or 'master': {query.lower()}"
)
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite", contents=user_input,
            )

        
        # Remove any asterisks so the speech engine doesn't read them out
        reply = response.text.replace("*", "").strip()
        print(f"Chatbot Response: {reply}")  # Debugging line
        speak(reply)
        return reply
    
    except Exception as e:
        print(f"Some error occurred: {e}")
        return None
     



# ===================== OPEN COMMAND =====================
# Open command function
# Opens a website, an app from the database, or falls back to the Windows search.

def openCommand(query):
    # Remove the assistant name and the word "open" to leave only the target name
    query = query.replace(ASSISTANT_NAME , "")
    query = query.replace(f"{ASSISTANT_NAME} open","")
    query = query.replace("open" , "")
    query = query.replace("siri open","")
    query.lower()


        
    app_name = query.strip()

    # Case 1: the target looks like a website address
    if ".com" in query or ".co.in" in query or ".org" in query:
        speak(f"Opening {query} sir, Please wait...")
        print(f"Opening {query} sir, Please wait...")

        try:
          kit.search(query)
        except:
         speak("No speakable output available")
         print("No speakable output available")


    # Case 2: it is an app or a saved website name
    elif app_name != "":

        try:
            # Look for an app path in the sys_command table
            cursor.execute(
                'SELECT path FROM sys_command WHERE name IN (?)', (app_name,))
            results = cursor.fetchall()

            if len(results) != 0:
                # Found: start the app
                speak("Opening "+query)
                print(f"Opening {query} sir, Please wait...")
                os.startfile(results[0][0])

            elif len(results) == 0: 
                # Not an app: look for a saved website in the web_command table
                cursor.execute(
                'SELECT url FROM web_command WHERE name IN (?)', (app_name,))
                results = cursor.fetchall()
                
                if len(results) != 0:
                    # Found: open the URL in the browser
                    speak("Opening "+query)
                    print(f"Opening {query} sir, Please wait...")
                    webbrowser.open(results[0][0])

                else:
                    # Not in the database: press the Windows key, type the name and press Enter
                    speak("Opening "+query)
                    print(f"Opening {query} sir, Please wait...")
                    try:
                        autogui.press("super")
                        autogui.sleep(0.5)
                        autogui.typewrite(query)
                        autogui.sleep(1)
                        autogui.press("enter")
                    except:
                        speak(f"Sorry sir i am unable to open {query}")
            else:
                # Same Windows-search fallback (this branch can never run, see notes below)
                speak("Opening "+query)
                print(f"Opening {query} sir, Please wait...")
                try:
                    autogui.press("super")
                    autogui.sleep(0.5)
                    autogui.typewrite(query)
                    autogui.sleep(1)
                    autogui.press("enter")
                except:
                    speak(f"Sorry sir i am unable to open {query}")
                    print(f"Sorry sir i am unable to open {query}")
        except:
            speak("Some thing went wrong")
            print("Some thing went wrong")


# Spoken app name -> Windows process name, used by closeCommand
dictapp1 ={"microsoft edge" : "msedge.exe","video" : "video" ,"command prompt":"cmd","notepad":"notepad","word":"winword","excel":"excel","chrome" or "google" or "google chrome":"chrome","vscode" or "vs code":"code","cmd" : "cmd" ,"CMD" : "cmd" ,"powerpoint":"powerpnt"}


# ===================== CLOSE COMMAND =====================
# Close command function
# Closes browser tabs (Ctrl+W) or kills an app by name.

def closeCommand(query):
    # Remove the assistant name and filler words from the command
    query = query.replace(ASSISTANT_NAME , "")
    query = query.replace("open" , "")
    query = query.replace(f" {ASSISTANT_NAME} open","")
    query = query.replace("jarvis open","")
    query = query.replace("can","")
    query = query.replace("you","")
    query = query.replace("please","")
    query.lower()
    speak("closing sir, please wait..")
    # Close 1 to 5 tabs: Ctrl+W once per tab, with a short pause between presses
    if "one tab" in query or "1 tab" in query:
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        speak("All tabs closed")
        print("All tabs closed")
    elif "two tab" in query or "2 tab" in query:
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        speak("All tabs closed")
        print("All tabs closed")
    elif "three tab" in query or "3 tab" in query:
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        speak("All tabs closed")
        print("All tabs closed")
    elif "four tab" in query or "4 tab" in query:
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        speak("All tabs closed")
        print("All tabs closed")
    elif "five tab" in query or "5 tab" in query:
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        autogui.hotkey("ctrl" , "w")
        time.sleep(0.5)
        speak("All tabs closed")
        print("All tabs closed")
    else:
        # Not a tab command: find the app name in the query and force-close its process
        keys = list(dictapp1.keys())
        for app in keys:
            if app in query:
                os.system(f"taskkill /f /im {dictapp1[app]}.exe")





# ===================== YOUTUBE =====================
# Plays the first matching video on YouTube

def playYoutube(query):
    # Remove command words so only the video title remains
    query = query.replace("youtube search ", "")
    query = query.replace("youtube" , "")
    query = query.replace("search" , "")
    query = query.replace(ASSISTANT_NAME , "")
    speak(f"Playing {query}'s video on youtube")
    print(f"Playing {query}'s video on youtube")
    kit.playonyt(query)


# ===================== GOOGLE SEARCH =====================
# Google search function
# Opens a Google search in the browser, then reads a one-sentence Wikipedia summary.

def search(query):
        # Remove command words so only the search topic remains
        query = query.replace(ASSISTANT_NAME , "")
        query = query.replace("google search", "")
        query = query.replace("search", "")
        query = query.replace("google", "")
        query = query.replace("on google", "")
        speak("This is what i found on google")
        print("This is what i found on google")
        try:
          kit.search(query)   # opens the Google results page
          try:
            # Second argument 1 = number of sentences
            result = wikipedia.summary(query,1)
            speak(result)
            print(result)
          except:
              speak(f"No summary found about {query}")
              print(f"No summary found about {query}")
        except:
         speak("No speakable output available")
         print("No speakable output available")




# ===================== WHATSAPP =====================
# Finds contact number from database and returns it to whatsApp function

def findContact(query):
    
    # Words to strip from the command so only the contact name is left
    words_to_remove = [ASSISTANT_NAME, 'make', 'a', 'to', 'phone', 'call', 'send', 'message', 'wahtsapp', 'video']
    query = remove_words(query, words_to_remove)

    try:
        query = query.strip().lower()
        # Match names that contain, or start with, the spoken name (case-insensitive)
        cursor.execute("SELECT mobile_no FROM contacts WHERE LOWER(name) LIKE ? OR LOWER(name) LIKE ?", ('%' + query + '%', query + '%'))
        results = cursor.fetchall()
        # print(results[0][0]) #For Debug only
        mobile_number_str = str(results[0][0])
        # Add the India country code if it is missing
        if not mobile_number_str.startswith('+91'):
            mobile_number_str = '+91' + mobile_number_str

        return mobile_number_str, query
    except:
        # No match (or a database error)
        speak('not exist in contacts')
        print(f"Contact {query} not found")
        return 0, 0
    

# WhatsApp function to send message, make call or video call
# flag is 'message', 'call' or anything else (video call).
# target_tab = how many times Tab is pressed to reach the right button.

def whatsApp(mobile_no, message, flag, name):

    if flag == 'message':
        target_tab = 12
        ai_message = "message send successfully to "+name

    elif flag == 'call':
        target_tab = 7
        message = ''
        ai_message = "calling to "+name

    else:
        target_tab = 6
        message = ''
        ai_message = "staring video call with "+name

    # Encode the message for URL
    encoded_message = quote(message)
    

    # Construct the URL
    whatsapp_url = f"whatsapp://send?phone={mobile_no}&text={encoded_message}"

    # Construct the full command
    full_command = f'start "" "{whatsapp_url}"'

    # Open WhatsApp with the constructed URL using cmd.exe
    # (launched three times, with 2 second waits, to make sure the chat opens)
    subprocess.run(full_command, shell=True)
    time.sleep(2)
    subprocess.run(full_command, shell=True)
    time.sleep(2)
    subprocess.run(full_command, shell=True)
    
    # Ctrl+F, then Tab N times to reach the send/call button, then Enter
    autogui.hotkey('ctrl', 'f')

    for i in range(1, target_tab):
        autogui.hotkey('tab')

    autogui.hotkey('enter')
    print(ai_message)


# ===================== DEBUGGING AND TESTING SECTION =====================
# DEBUGGING AND TESTING SECTION

# if __name__ == "__main__":
#     print("=== STARTING FEATURES DEBUG ===")

    # 1. Test Database Connection & Tables
    # try:
    #     cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    #     print("DB Tables found:", cursor.fetchall())
    # except Exception as e:
    #     print("DB Error:", e)

    # 2. Test Individual Functions (Uncomment one at a time to test)
    
    # openCommand("open notepad")
    # closeCommand("close notepad")
    # playYoutube("youtube search lo-fi beats")
    # search("search python programming")
    # chatBot("hello, who are you?")
    
    # Test WhatsApp Contact Lookup (safe - doesn't actually send a message)

    # contact_no, name = findContact("send message to dad")
    # print("Contact lookup result:", contact_no, name)

    # playAssistantSound()