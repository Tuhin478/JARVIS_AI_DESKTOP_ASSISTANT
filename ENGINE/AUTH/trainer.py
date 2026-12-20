# ===================== IMPORTS =====================
import cv2                      # OpenCV: face detection and the face recognizer
import numpy as np              # arrays for image data and labels
from PIL import Image #pillow package   # opens image files
import os                       # file and folder paths

# Folder that holds the face photos taken earlier.
# Each file name looks like: User.<id>.<count>.jpg (the id is read from the name)
path = 'Engine\\auth\\samples' # Path for samples already taken

# ===================== RECOGNIZER AND DETECTOR =====================

# LBPH = Local Binary Patterns Histograms, a face recognition method
# that compares small texture patterns in the face
recognizer = cv2.face.LBPHFaceRecognizer_create() # Local Binary Patterns Histograms

# Haar Cascade: finds where faces are inside an image.
# The XML file ships with OpenCV, so no download is needed.
detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# detector = cv2.CascadeClassifier("ENGINE\\AUTH\\haarcascade_frontalface_default.xml")
#Haar Cascade classifier is an effective object detection approach


# ===================== LOAD IMAGES AND LABELS =====================
# Reads every photo in the folder and returns two lists:
#  - faceSamples: the cropped face images
#  - ids: the person id that belongs to each face

def Images_And_Labels(path): # function to fetch the images and labels

    # Full path of every file in the samples folder
    imagePaths = [os.path.join(path,f) for f in os.listdir(path)]     
    faceSamples=[]   # cropped face images
    ids = []         # matching person ids

    for imagePath in imagePaths: # to iterate particular image path

        gray_img = Image.open(imagePath).convert('L') # convert it to grayscale (L = 8-bit grey)
        img_arr = np.array(gray_img,'uint8') #creating an array of pixel values 0-255

        # Get the id from the file name: "User.1.5.jpg" -> split on "." -> ["User","1","5","jpg"] -> 1
        id = int(os.path.split(imagePath)[-1].split(".")[1])

        # Find all faces in the photo; returns a list of (x, y, width, height) boxes
        faces = detector.detectMultiScale(img_arr)

        # Crop each detected face and save it with its id
        for (x,y,w,h) in faces:
            faceSamples.append(img_arr[y:y+h,x:x+w])
            ids.append(id)

    return faceSamples,ids

# ===================== TRAINING =====================

print ("Training faces. It will take a few seconds. Wait ...")

# Load all the face crops and their ids
faces,ids = Images_And_Labels(path)

# Teach the recognizer: faces + a NumPy array of ids
recognizer.train(faces, np.array(ids))

recognizer.write('ENGINE\\AUTH\\trainer\\trainer.yml')  # Save the trained model as trainer.yml

print("Model trained, Now we can recognize your face.")