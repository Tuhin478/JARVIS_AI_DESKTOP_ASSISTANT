from sys import flags       # not used (and not needed); safe to delete
import time                 # not used
import cv2                  # OpenCV: webcam, face detection and the face recognizer
import pyautogui as p       # not used




# ===================== FACE AUTHENTICATION =====================
# Opens the webcam and compares the face it sees with the trained model.
# Returns 1 if a known face is recognised, 0 if the last face seen was unknown,
# or "" if no face was seen (for example, ESC was pressed).
def AuthenticateFace():

    flag = ""   # result: "" = no face yet, 1 = recognised, 0 = unknown
    # Local Binary Patterns Histograms
    recognizer = cv2.face.LBPHFaceRecognizer_create()

    # Load the model created by the training script
    recognizer.read('ENGINE\\AUTH\\trainer\\trainer.yml')  # load trained model
    cascadePath = "ENGINE\\AUTH\\haarcascade_frontalface_default.xml"
    # initializing haar cascade for object detection approach (finds faces in a frame)
    faceCascade = cv2.CascadeClassifier(cascadePath)

    font = cv2.FONT_HERSHEY_SIMPLEX  # denotes the font type (used for on-screen text)


    id = 2  # number of persons you want to Recognize (this value is overwritten later and never used)


    # Index in this list = the numeric id used when taking samples.
    # So the samples for "Tuhin" must have been saved with id 1.
    names = ['', 'Tuhin']  # names, leave first empty bcz counter starts from 0


    # Open the default webcam (CAP_DSHOW is the Windows backend)
    cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # cv2.CAP_DSHOW to remove warning
    cam.set(3, 640)  # set video FrameWidht (3 = width)
    cam.set(4, 480)  # set video FrameHeight (4 = height)

    # Define min window size to be recognized as a face
    # (faces smaller than 10% of the frame are ignored)
    minW = 0.1*cam.get(3)
    minH = 0.1*cam.get(4)

    # flag = True

    # ===================== CAMERA LOOP =====================
    while True:

        ret, img = cam.read()  # read the frames using the above created object

        # The function converts an input image from one color space to another
        # (face detection and recognition work on grayscale)
        converted_image = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Find faces: returns a list of (x, y, width, height) boxes
        faces = faceCascade.detectMultiScale(
            converted_image,
            scaleFactor=1.2,                    # image is shrunk by 20% at each detection pass
            minNeighbors=5,                     # higher = fewer false detections
            minSize=(int(minW), int(minH)),     # ignore very small faces
        )

        # Check every face found in this frame
        for(x, y, w, h) in faces:

            # used to draw a rectangle on any image (green box in BGR)
            cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)

            # to predict on every single image
            # Returns the best matching id and a "confidence" value.
            # Despite the variable name, this is a DISTANCE: lower = better match.
            id, accuracy = recognizer.predict(converted_image[y:y+h, x:x+w])

            # Check if accuracy is less them 100 ==> "0" is perfect match
            if (accuracy < 100):
                id = names[id]                                  # turn the id number into a name
                accuracy = "  {0}%".format(round(100 - accuracy))  # text shown on screen
                flag = 1                                        # recognised
            else:
                id = "unknown"
                accuracy = "  {0}%".format(round(100 - accuracy))
                flag = 0                                        # not recognised

            # Draw the name above the box and the match percentage below it
            cv2.putText(img, str(id), (x+5, y-5), font, 1, (255, 255, 255), 2)
            cv2.putText(img, str(accuracy), (x+5, y+h-5),
                        font, 1, (255, 255, 0), 1)

        # Show the camera preview window
        cv2.imshow('camera', img)

        k = cv2.waitKey(10) & 0xff  # Press 'ESC' for exiting video
        if k == 27:
            break           # user cancelled
        if flag == 1:
            break           # face recognised, stop the loop


    # Do a bit of cleanup

    cam.release()            # free the webcam
    cv2.destroyAllWindows()  # close the preview window
    return flag              # 1 = success, 0 = unknown face, "" = nothing detected