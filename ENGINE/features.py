import sqlite3
import subprocess
import webbrowser
import pygame
import os
import time
import eel
import sys
import wikipedia
import struct
import time
import sys
import pyaudiowpatch
sys.modules["pyaudio"] = pyaudiowpatch  # OR import pyaudio
import pvporcupine
import pywhatkit as kit
import pyautogui as autogui
from urllib.parse import quote  # Add this line instead

from ENGINE.helper import  remove_words
from hugchat import hugchat
from google import genai

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ENGINE.config import ASSISTANT_NAME, MASTER_TUHIN , PICOVOICE_ACCESS_KEY ,GEMINI_CLIENT_API_KEY
from ENGINE.command import speak, speakwithout, takecommand



con = sqlite3.connect(f"{ASSISTANT_NAME}.db")
cursor = con.cursor()

#Playing assistant sound function

@eel.expose
def playAssistantSound():
    pygame.mixer.init()

    music_dir = r"FRONTEND/ASSETS/audio/startSound.mp3"  # Raw string to avoid issues with backslashes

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


# Hotword detection function

def hotword():
    porcupine = None
    paud = None
    audio_stream = None
    try:
        # Built-in keywords must be lowercase and valid in pvporcupine
        wake_words = [ F"{ASSISTANT_NAME}","jarvis", "alexa", "hey siri"]
        if ASSISTANT_NAME.lower() in pvporcupine.KEYWORDS and ASSISTANT_NAME.lower() not in wake_words:
            wake_words.append(ASSISTANT_NAME.lower())

        porcupine = pvporcupine.create(
            # access_key=PICOVOICE_ACCESS_KEY,
            keywords=wake_words,
            ) 
        paud = pyaudiowpatch.PyAudio()
        audio_stream = paud.open(
            rate=porcupine.sample_rate,
            channels=1,
            format=pyaudiowpatch.paInt16,
            input=True,
            frames_per_buffer=porcupine.frame_length
        )
        print(f"Hotword detection active. Listening for: {wake_words}...")

        while True:
            keyword = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
            keyword = struct.unpack_from("h" * porcupine.frame_length, keyword)

            keyword_index = porcupine.process(keyword)

            if keyword_index >= 0:
                print(f"Hotword detected: '{wake_words[keyword_index]}'")
                autogui.hotkey("win", "j")
                time.sleep(2)

    except KeyboardInterrupt:
        print("Hotword detection stopped.")
    except Exception as e:
        print(f"Hotword error: {e}")
    finally:
        if porcupine is not None:
            porcupine.delete()
        if audio_stream is not None:
            audio_stream.close()
        if paud is not None:
            paud.terminate()




# chat bot(with Gemini) function

def chatBot(query):
    try:
        # Initialize the Gemini client once
        client = genai.Client(api_key=f"{GEMINI_CLIENT_API_KEY}")  # Replace with your actual Gemini API key
        query = str(query)
        user_input = (
f"You are {ASSISTANT_NAME}, a smart desktop AI assistant created by {MASTER_TUHIN}. "
f"Answer this question in under 25 words using natural, spoken English. "
f"Do not use markdown, asterisks, bullet points, emojis, or filler words like 'ah' or 'master': {query.lower()}"
)
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite", contents=user_input,
            )

        
        reply = response.text.replace("*", "").strip()
        print(f"Chatbot Response: {reply}")  # Debugging line
        speak(reply)
        return reply
    
    except Exception as e:
        print(f"Some error occurred: {e}")
        return None
     



# Open command function

def openCommand(query):
    query = query.replace(ASSISTANT_NAME , "")
    query = query.replace(f"{ASSISTANT_NAME} open","")
    query = query.replace("open" , "")
    query = query.replace("siri open","")
    query.lower()


        
    app_name = query.strip()

    if ".com" in query or ".co.in" in query or ".org" in query:
        speak(f"Opening {query} sir, Please wait...")
        print(f"Opening {query} sir, Please wait...")

        try:
          kit.search(query)
        except:
         speak("No speakable output available")
         print("No speakable output available")


    elif app_name != "":

        try:
            cursor.execute(
                'SELECT path FROM sys_command WHERE name IN (?)', (app_name,))
            results = cursor.fetchall()

            if len(results) != 0:
                speak("Opening "+query)
                print(f"Opening {query} sir, Please wait...")
                os.startfile(results[0][0])

            elif len(results) == 0: 
                cursor.execute(
                'SELECT url FROM web_command WHERE name IN (?)', (app_name,))
                results = cursor.fetchall()
                
                if len(results) != 0:
                    speak("Opening "+query)
                    print(f"Opening {query} sir, Please wait...")
                    webbrowser.open(results[0][0])

                else:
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


dictapp1 ={"microsoft edge" : "msedge.exe","video" : "video" ,"command prompt":"cmd","notepad":"notepad","word":"winword","excel":"excel","chrome" or "google" or "google chrome":"chrome","vscode" or "vs code":"code","cmd" : "cmd" ,"CMD" : "cmd" ,"powerpoint":"powerpnt"}


# Close command function

def closeCommand(query):
    query = query.replace(ASSISTANT_NAME , "")
    query = query.replace("open" , "")
    query = query.replace(f" {ASSISTANT_NAME} open","")
    query = query.replace("jarvis open","")
    query = query.replace("can","")
    query = query.replace("you","")
    query = query.replace("please","")
    query.lower()
    speak("closing sir, please wait..")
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
        keys = list(dictapp1.keys())
        for app in keys:
            if app in query:
                os.system(f"taskkill /f /im {dictapp1[app]}.exe")





def playYoutube(query):
    query = query.replace("youtube search ", "")
    query = query.replace("youtube" , "")
    query = query.replace("search" , "")
    query = query.replace(ASSISTANT_NAME , "")
    speakwithout(f"Playing {query}'s video on youtube")
    print(f"Playing {query}'s video on youtube")
    kit.playonyt(query)


# Google search function

def search(query):
        query = query.replace(ASSISTANT_NAME , "")
        query = query.replace("google search", "")
        query = query.replace("search", "")
        query = query.replace("google", "")
        query = query.replace("on google", "")
        speakwithout("This is what i found on google")
        print("This is what i found on google")
        try:
          kit.search(query)
          try:
            result = wikipedia.summary(query,1)
            speak(result)
            print(result)
          except:
              speakwithout(f"No summary found about {query}")
              print(f"No summary found about {query}")
        except:
         speak("No speakable output available")
         print("No speakable output available")




# Finds contact number from database and returns it to whatsApp function

def findContact(query):
    
    
    words_to_remove = [ASSISTANT_NAME, 'make', 'a', 'to', 'phone', 'call', 'send', 'message', 'wahtsapp', 'video']
    query = remove_words(query, words_to_remove)

    try:
        query = query.strip().lower()
        cursor.execute("SELECT mobile_no FROM contacts WHERE LOWER(name) LIKE ? OR LOWER(name) LIKE ?", ('%' + query + '%', query + '%'))
        results = cursor.fetchall()
        # print(results[0][0]) #For Debug only
        mobile_number_str = str(results[0][0])
        if not mobile_number_str.startswith('+91'):
            mobile_number_str = '+91' + mobile_number_str

        return mobile_number_str, query
    except:
        speak('not exist in contacts')
        print(f"Contact {query} not found")
        return 0, 0
    

# WhatsApp function to send message, make call or video call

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
    subprocess.run(full_command, shell=True)
    time.sleep(2)
    subprocess.run(full_command, shell=True)
    time.sleep(2)
    subprocess.run(full_command, shell=True)
    
    autogui.hotkey('ctrl', 'f')

    for i in range(1, target_tab):
        autogui.hotkey('tab')

    autogui.hotkey('enter')
    print(ai_message)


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
