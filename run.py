
import multiprocessing


# Function to start the Jarvis assistant
def startjarvis():
    # Display a message indicating that Process 1 has started
    print("Process 1 is running...")

    # Import the start function from the main module
    from main import start

    # Start the Jarvis assistant
    start()


# Function to listen for the hotword
def listenHotword():
    # Display a message indicating that Process 2 has started
    print("Process 2 is running...")

    # Import the hotword function from the hotword module
    from ENGINE.features import hotword

    # Start listening for the hotword
    hotword()


# Main program execution starts here
if __name__ == '__main__':

    # Create the first process to run the Jarvis assistant
    p1 = multiprocessing.Process(target=startjarvis)

    # Create the second process to listen for the hotword
    p2 = multiprocessing.Process(target=listenHotword)

    # Start the Jarvis assistant process
    p1.start()

    # Start the hotword detection process
    p2.start()

    try:
        # Wait for Process 1 (Jarvis) to finish execution
        p1.join()

    except KeyboardInterrupt:
        # Handle keyboard interruption (Ctrl + C)
        print("Stopping Jarvis...")

    finally:
        # Check whether Process 1 is still running
        if p1.is_alive():
            # Terminate Process 1 if it is still active
            p1.terminate()
            print("Process 1 is Stopping...")

        # Check whether Process 2 is still running
        if p2.is_alive():
            # Terminate Process 2 if it is still active
            p2.terminate()

        # Wait for Process 1 to terminate completely
        p1.join()

        # Wait for Process 2 to terminate completely
        p2.join()

        # Display system shutdown messages
        print("System Stopping...")
        print("System Stopped...")
