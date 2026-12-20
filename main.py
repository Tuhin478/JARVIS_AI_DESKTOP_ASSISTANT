
import os
import eel
import subprocess
import time

# Import assistant sound functionality
from ENGINE.features import playAssistantSound

# Import text-to-speech functionality
from ENGINE.command import speak

# Import face authentication functionality
from ENGINE.AUTH import recoganize


# Main function to start the JARVIS assistant
def start():

    # Handle errors during Eel initialization and assistant sound playback
    try:
        # Initialize the frontend folder
        eel.init("FRONTEND")

        # Play the assistant startup sound
        playAssistantSound()

    # Handle any initialization-related errors
    except Exception as e:
        print("Initialization error:", e)
        return

    # Expose the init function so JavaScript can call it
    @eel.expose
    def init():

        # Handle errors during face authentication
        try:
            # Execute the device batch file
            subprocess.call([r'device.bat'])

            # Hide the loading screen
            eel.hideLoader()

            # Announce that face authentication is starting
            speak("Ready for Face Authentication")
            print("Ready for Face Authentication")

            # Start face recognition
            flag = recoganize.AuthenticateFace()

            # Check whether face authentication was successful
            if flag == 1:

                # Hide the face authentication screen
                time.sleep(1)
                eel.hideFaceAuth()

                # Announce successful authentication
                time.sleep(1)
                speak("Face Authentication Successful")
                print("Face Authentication Successful")

                # Hide the authentication success screen
                time.sleep(1)
                eel.hideFaceAuthSuccess()

                # Welcome the user
                time.sleep(1)
                speak("Hello, Welcome Sir, How can i Help You")
                print("Hello, Welcome Sir, How can i Help You")

                # Hide the start screen
                time.sleep(1)
                eel.hideStart()

                # Play the assistant sound after authentication
                time.sleep(1)
                playAssistantSound()

            else:
                # Handle unsuccessful face authentication
                speak("Face Authentication Failed")
                print("Face Authentication Failed")

        # Handle missing device.bat file
        except FileNotFoundError as e:
            print("Device file error:", e)

        # Handle other face authentication errors
        except Exception as e:
            print("Face authentication error:", e)

    # Handle browser and Eel server startup errors
    try:

        # Open the JARVIS frontend in Microsoft Edge app mode
        os.system('start msedge.exe --app="http://localhost:8000/index.html"')

        # Start the Eel web server
        eel.start(
            'index.html',
            mode=None,
            host='localhost',
            block=True
        )

    # Handle errors when starting the browser or Eel server
    except Exception as e:
        print("Browser or Eel startup error:", e)
