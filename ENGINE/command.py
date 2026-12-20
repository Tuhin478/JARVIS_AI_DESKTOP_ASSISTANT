
import pyttsx3
import eel
import time
import speech_recognition as sr
import pywhatkit as kit





engine = pyttsx3.init() 
voices = engine.getProperty('voices')         #taking voices
# print(voices)                              
# print(voices[0].id)                              
engine.setProperty('voice', voices[1].id)     #taking voices(0 asnd 1) change it to change the voice
engine.setProperty('rate',174) #To slow down(0 - 100) and fast the voice speed(100 - 200)


# ONE MORE WAY TO SPEAK AND DISPLAYING THE MESSAGE ON THE SCREEN

# @eel.expose
# def speak(audio):
#     audio = str(audio)
#     # print(f"Speaking: {audio}")  # Debugging line
#     eel.DisplayMessage(audio)
#     engine.say(audio)                              #speak and display the message function
#     eel.receiverText(audio)
#     engine.setProperty('volume' , 1.0)
#     engine.runAndWait()
#     print(f"Finished speaking: {audio}")  # Debugging line

@eel.expose   
def speak(audio):
    engine = pyttsx3.init('sapi5')
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)
    engine.setProperty('rate', 174)
    
    if hasattr(eel, 'DisplayMessage'):
        eel.DisplayMessage(audio)
        
    engine.say(audio)
    engine.runAndWait()
    print(f"Finished speaking: {audio}")  # Debugging line


# ONE MORE WAY TO SPEAK WITHOUT DISPLAYING THE MESSAGE ON THE SCREEN

# @eel.expose
# def speakwithout(audio):
#     engine.say(audio)                               #speak function
#     eel.receiverText(audio)
#     engine.setProperty('volume' , 1.0)
#     engine.runAndWait() 


@eel.expose 
def speakwithout(audio):
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)  # 0 = Male (David), 1 = Female (Zira)
    engine.setProperty('volume', 1.0)
    engine.say(audio)
    print(f"Speaking: {audio}")  # Debugging line
    if hasattr(eel, 'receiverText'):
        eel.receiverText(audio)
    engine.runAndWait()





@eel.expose
def takecommand():
    r = sr.Recognizer()

    with sr.Microphone() as source:
        print('listening....')
        if hasattr(eel, 'DisplayMessage'):
            eel.DisplayMessage('listening....')
        r.pause_threshold = 1
        r.adjust_for_ambient_noise(source)
        
        audio = r.listen(source, 10, 6)

    try:
        print('recognizing')
        if hasattr(eel, 'DisplayMessage'):
            eel.DisplayMessage('recognizing....')
        query = r.recognize_google(audio, language='en-in')
        print(f"user said: {query}")
        if hasattr(eel, 'DisplayMessage'):
            eel.DisplayMessage(query)
        time.sleep(0.4)
       
    except Exception as e:
        return ""
    
    return query.lower()






@eel.expose
def allCommands(message=1):

    if message == 1:
        query = takecommand()
        if hasattr(eel, 'senderText'):
            eel.senderText(query)
    else:
        query = message
        if hasattr(eel, 'senderText'):
            eel.senderText(query)
    try:
        if "open youtube" in query:
            speak("Sure sir....")
            speak("What do you want to search on youtube?")
            tt = takecommand().lower()
            if tt!="":
                speak("Wait sir i am searching....")
                kit.playonyt(f"{tt}")
                time.sleep(2)
            else:
                speak("I'm sorry, I didn't catch that.")
        elif "open" in query:
            from ENGINE.features import openCommand
            openCommand(query)
        elif "close" in query:
            from ENGINE.features import closeCommand
            closeCommand(query)
        elif "youtube" in query:
            from ENGINE.features import playYoutube
            playYoutube(query)
        elif "search" in query:
            from ENGINE.features import search
            search(query)
        elif "send message" in query or "phone call" in query or "video call" in query:
            from ENGINE.features import findContact, whatsApp
            message = ""
            contact_no, name = findContact(query)
            if(contact_no != 0):

                if "send message" in query:
                    message = 'message'
                    
                    speak("what message to send")
                    query = takecommand()
                    
                elif "phone call" in query:
                    message = 'call'
                else:
                    message = 'video call'
                    
                whatsApp(contact_no, query, message, name)
        else:
            from ENGINE.features import chatBot
            chatBot(query)
    except Exception as e:
        print(f"Some error occurred: {e}")
    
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
