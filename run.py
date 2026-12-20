 

import multiprocessing

# To run Jarvis
def startjarvis():
        # Code for process 1
        print("Process 1 is running...")
        from main import start
        start()

# To run hotword
def listenHotword():
        # Code for process 2
        print("Process 2 is running...")
        from ENGINE.features import hotword
        hotword()


    # Start both processes
if __name__ == '__main__':
        p1 = multiprocessing.Process(target=startjarvis)
        p2 = multiprocessing.Process(target=listenHotword)

        p1.start()
        p2.start()
        try :
            p1.join()
        except KeyboardInterrupt :
            print("Stopping Jarvis...")
        finally :
            if p1.is_alive():
                p1.terminate()
                print("Process 1 is Stopping...")

            if p2.is_alive():
                p2.terminate()

            p1.join()
            p2.join()

            print("System Stopping...")
            print("System Stopped...")