# ===================== IMPORTS =====================
import pyttsx3                      # offline text-to-speech
import eel                          # connects this Python code to the HTML/JS front end
import time
import speech_recognition as sr     # microphone input + Google speech recognition
import pywhatkit as kit             # used here to play YouTube videos





# ===================== GLOBAL SPEECH ENGINE =====================
# This engine is used only by speakwithout(). speak() creates its own engine.
engine = pyttsx3.init() 
voices = engine.getProperty('voices')         #taking voices
# print(voices)                              
# print(voices[0].id)                              
engine.setProperty('voice', voices[1].id)     #taking voices(0 asnd 1) change it to change the voice
engine.setProperty('rate',174) #To slow down(0 - 100) and fast the voice speed(100 - 200)


# ===================== SPEAK =====================
# Speaks the text aloud and shows it on the Siri screen (DisplayMessage in main.js).
# It does NOT add the text to the chat panel; speakwithout() does that.
@eel.expose   
def speak(audio):
    # A fresh Windows SAPI5 engine is created on every call
    engine = pyttsx3.init('sapi5')
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)   # voice 0
    engine.setProperty('rate', 174)             # speaking speed
    
    # Show the text on screen (calls the JS function DisplayMessage)
    try:
        eel.DisplayMessage(audio)
    except Exception:
        pass

    # Also add to the chat panel
    try:
        eel.receiverText(audio)
    except Exception:
        pass
        
    engine.say(audio)         # queue the text
    engine.runAndWait()       # speak and wait until finished
    print(f"Finished speaking: {audio}")  # Debugging line
 


# ===================== SPEAK WITHOUT =====================
# Speaks the text and adds it to the chat panel only.
# (receiverText in main.js). It does not update the Siri screen message.
@eel.expose 
def speakwithout(audio):
    # Own engine, so it never clashes with the one used in speak()
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)  # 0 = Male (David), 1 = Female (Zira)
    engine.setProperty('volume', 1.0)          # full volume
    engine.setProperty('rate', 174)
    print(f"Speaking: {audio}")  # Debugging line


    # Chat panel only (no Siri screen update)
    try:
        eel.receiverText(audio)
    except Exception:
        pass # ignore the error if the page is not ready yet

    engine.say(audio)     # queue the text
    engine.runAndWait()   # speak and wait until finished





# ===================== LISTEN TO THE MICROPHONE =====================
# Records one voice command, converts it to text and returns it in lowercase.
# Returns "" if nothing was recognised.
@eel.expose
def takecommand():
    r = sr.Recognizer()

    with sr.Microphone() as source:
        print('listening....')
        # Tell the screen we are listening
        if hasattr(eel, 'DisplayMessage'):
            eel.DisplayMessage('listening....')
        r.pause_threshold = 1                # 1 second of silence = end of sentence
        r.adjust_for_ambient_noise(source)   # calibrate for background noise
        
        # Wait up to 10 seconds for speech to start, record up to 6 seconds of it
        audio = r.listen(source, 10, 6)

    try:
        print('recognizing')
        if hasattr(eel, 'DisplayMessage'):
            eel.DisplayMessage('recognizing....')
        # Send the audio to Google's recognizer (needs internet), Indian English
        query = r.recognize_google(audio, language='en-in')
        print(f"user said: {query}")
        # Show what was heard on the screen
        if hasattr(eel, 'DisplayMessage'):
            eel.DisplayMessage(query)
        time.sleep(0.4)
       
    except Exception as e:
        # Could not understand the audio, or the request failed
        return ""
    
    return query.lower()






# ===================== MAIN COMMAND ROUTER =====================
# Called from JS (eel.allCommands). With no argument, it listens to the mic;
# with an argument, it handles typed text. Then it picks the right action.
# Features are imported inside each branch (features.py also imports from
# this file, so importing at the top would be circular).
@eel.expose
def allCommands(message=1):

    if message == 1:
        # Voice input: listen, then show the user's words in the chat panel
        query = takecommand()
        if hasattr(eel, 'senderText'):
            eel.senderText(query)
    else:
        # Typed input: use the text as it is and show it in the chat panel
        query = message
        if hasattr(eel, 'senderText'):
            eel.senderText(query)
    try:
        # "open youtube": ask what to search for, then play it
        if "open youtube" in query:
            speak("Sure sir....")
            speak("What do you want to search on youtube?")
            tt = takecommand().lower()
            if hasattr(eel, 'senderText'):
                eel.senderText(tt)
            if tt!="":
                speak("Wait sir i am searching....")
                kit.playonyt(f"{tt}")      # plays the first matching video
                time.sleep(2)
            else:
                speak("I'm sorry, I didn't catch that.")
                speak("Could you please repeat it?")
                tt = takecommand().lower()
                if hasattr(eel, 'senderText'):
                    eel.senderText(tt)
                if tt != "":
                    speak("Wait sir i am searching....")
                    kit.playonyt(tt)         # plays the first matching video
                    time.sleep(2)
                else:
                    speak("Sorry, I still couldn't hear you.")
        # "open <app or website>"
        elif "open" in query:
            from ENGINE.features import openCommand
            openCommand(query)
        # "close <app>" or "close N tabs"
        elif "close" in query:
            from ENGINE.features import closeCommand
            closeCommand(query)
        # "youtube <video name>"
        elif "youtube" in query:
            from ENGINE.features import playYoutube
            playYoutube(query)
        # "search <topic>" (Google + Wikipedia summary)
        elif "search" in query:
            from ENGINE.features import search
            search(query)
        # WhatsApp: message, phone call or video call
        elif "send message" in query or "phone call" in query or "video call" in query:
            from ENGINE.features import findContact, whatsApp
            message = ""
            # Look up the contact's number in the database (0 means not found)
            contact_no, name = findContact(query)
            if(contact_no != 0):

                if "send message" in query:
                    message = 'message'     # here "message" is the action type, not the text
                    
                    speak("what message to send")
                    query = takecommand()   # listen for the message text
                    
                elif "phone call" in query:
                    message = 'call'
                else:
                    message = 'video call'
                    
                whatsApp(contact_no, query, message, name)
        # Anything else: ask the Gemini chatbot
        else:
            from ENGINE.features import chatBot
            chatBot(query)
    except Exception as e:
        print(f"Some error occurred: {e}")
    
    # Always return to the main screen (the Jarvis hood) when finished
    if hasattr(eel, 'ShowHood'):
        eel.ShowHood()






#---------------------DEBUGGING: ALL COMMANDS-------------------------------------------

# speak("SPEAK FUNCTION IS WORKING")
# speakwithout("SPEAK WITHOUT FUNCTION IS WORKING")

# takecommand_result = takecommand()
# if takecommand_result: 
#     print(f"takecommand() returned: {takecommand_result}")

# if __name__ == "__main__":
    # Option A: Test a specific command directly via text (skips microphone)


    # print("--- Testing Text Command ---")
    # allCommands("open notepad")

    # Option B: Uncomment the line below to test live voice command via mic


    # print("--- Testing Voice Command ---")
    # allCommands()