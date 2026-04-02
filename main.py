import os
import cv2
from cvzone.HandTrackingModule import HandDetector
import numpy as np

# Variables
width, height = 640, 520
folderPath = "Presentation"

# Camera setup
cap = cv2.VideoCapture(0)
cap.set(3, width)
cap.set(4, height)

# Get the list of presentation images
pathImages = sorted(os.listdir("Presentation"), key=len)

# Variables
imgNumber = 0
hs, ws = int(120 * 1.5), int(213 * 1.2)
gestureThreshold = 300
buttonPressed = False
buttonCounter = 0
buttonDelay = 30
annotations = [[]]
annotationNumber = 0
annotationStart = False



# HandDetector
detector = HandDetector(detectionCon=0.8, maxHands=1)
detector.smoothFactor = 7


while True:
    # Read camera
    success, img = cap.read()
    if not success:
        print("Camera error!")
        break
    img = cv2.flip(img, 1)

    # Import images
    pathFullImage = os.path.join(folderPath, pathImages[imgNumber])
    imgCurrent = cv2.imread(pathFullImage)

    hands, img = detector.findHands(img)
    cv2.line(img, (0, gestureThreshold), (width, gestureThreshold), (0, 255, 0), 10)
    print(annotationNumber)
    if hands and buttonPressed is False:
        hand = hands[0]
        fingers = detector.fingersUp(hand)
        cx, cy = hand['center']
        lmList = hand['lmList']

       #pointer finger
        xVal = int(np.interp(lmList[8][0], [width // 4, width * 3 // 4], [imgCurrent.shape[1], 0]))  # ✅ X inverted
        yVal = int(np.interp(lmList[8][1], [height // 4, height * 3 // 4], [0, imgCurrent.shape[0]]))  # ✅ Y unchanged
        indexFinger = xVal, yVal


        #threshold upto your face
        if cy <= gestureThreshold:


            #gesture 1 = left
            if fingers == [1, 0, 0, 0, 0]:
                annotationStart = False

                print("Left")
                buttonPressed = True
                if imgNumber > 0:
                    imgNumber -= 1
                    annotations = [[]]
                    annotationNumber = 0



        #gesture 2 = change slide right
            if fingers == [0, 0, 0, 0, 1]:
                annotationStart = False
                print("Right")
                buttonPressed = True
                if imgNumber < len(pathImages) - 1:
                    imgNumber += 1
                    annotations = [[]]
                    annotationNumber = 0


        # gesture 3- showing pointer using two fingers
        if fingers == [0, 1, 1, 0, 0]:
            cv2.circle(imgCurrent, indexFinger, 12, (0, 0, 255), cv2.FILLED)
            annotationStart = False

         #to draw using pointer using 1 finger
        if fingers == [0, 1, 0, 0, 0]:
            if annotationStart is False:
                annotationStart = True
                annotationNumber += 1
                annotations.append([])

            annotations[annotationNumber].append(indexFinger)
            cv2.circle(imgCurrent, indexFinger, 12, (0, 0, 255), cv2.FILLED)
        else:
            annotationStart = False


         #gesture 5 - eraser
        if fingers == [0, 1, 1, 1, 0]:
            if annotations:
                if annotationNumber>= 0:
                 annotations.pop(-1)
                 annotationNumber -= 1
                buttonPressed = True

    else:
        annotationStart = False

    if buttonPressed:
        buttonCounter += 1
        if buttonCounter > buttonDelay:
            buttonCounter = 0
            buttonPressed = False


    for i in range(len(annotations)):
        for j in range(len(annotations[i])):
          if j !=0:
            cv2.line(imgCurrent, annotations[i][j - 1],annotations[i][j] , (0, 0,200), 12)

    # Adding webcam image on slides
    imgSmall = cv2.resize(img, (ws, hs))
    h, w, _ = imgCurrent.shape
    imgCurrent[0:hs, w - ws:w] = imgSmall

    cv2.imshow("Image", img)
    cv2.imshow("Slides", imgCurrent)

    key = cv2.waitKey(1)
    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()