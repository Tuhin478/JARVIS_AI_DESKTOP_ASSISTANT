# OpenCV: webcam access, face detection, drawing and saving images
import cv2

# Open the default webcam (index 0). CAP_DSHOW is the Windows DirectShow backend,
# which usually starts faster and avoids some camera errors on Windows.
cam = cv2.VideoCapture(0, cv2.CAP_DSHOW) #create a video capture object which is helpful to capture videos through webcam
cam.set(3, 640) # set video FrameWidth (3 = width property)
cam.set(4, 480) # set video FrameHeight (4 = height property)


# Haar Cascade: finds where faces are inside a frame.
# This XML file must exist at this path.
detector = cv2.CascadeClassifier('ENGINE\\AUTH\\haarcascade_frontalface_default.xml')
#Haar Cascade classifier is an effective object detection approach

# The id is stored in each file name so the training script knows whose face it is
face_id = input("Enter a Numeric user ID  here:  ")
#Use integer ID for every new face (0,1,2,3,4,5,6,7,8,9........)

print("Taking samples, look at camera ....... ")
count = 0 # Initializing sampling face count

# ===================== CAPTURE LOOP =====================
while True:

    ret, img = cam.read() #read the frames using the above created object
    # Face detection works on grayscale, so convert the colour frame
    converted_image = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) #The function converts an input image from one color space to another
    # Find faces: 1.3 = scale step between detection sizes, 5 = how many neighbouring
    # detections are needed to accept a face (higher = fewer false positives)
    faces = detector.detectMultiScale(converted_image, 1.3, 5)

    # Loop over every face found in this frame as (x, y, width, height)
    for (x,y,w,h) in faces:

        cv2.rectangle(img, (x,y), (x+w,y+h), (255,0,0), 2) #used to draw a rectangle on any image (blue box in BGR)
        count += 1

        # Save only the grayscale face area as: face.<id>.<count>.jpg
        # The training script reads the id from the part between the first and second dot
        cv2.imwrite("ENGINE\\AUTH\\samples\\face." + str(face_id) + '.' + str(count) + ".jpg", converted_image[y:y+h,x:x+w])
        # To capture & Save images into the datasets folder

        cv2.imshow('image', img) #Used to display an image in a window

    k = cv2.waitKey(100) & 0xff # Waits 100 ms for a pressed key (also lets the window refresh)
    if k == 27: # Press 'ESC' to stop
        break
    elif count >= 100: # Take 50 sample (More sample --> More accuracy)
         break

# ===================== CLEAN UP =====================
print("Samples taken now closing the program....")
cam.release()            # free the webcam
cv2.destroyAllWindows()  # close the preview window