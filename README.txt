Automated Rubik's Cube Solver - User Documentation

================================================================================
REQUIREMENTS
================================================================================

Hardware:
- Windows PC or laptop
- External webcam (recommended: Logitech C920 or similar)
- A standard 3x3 Rubik's Cube - matte finish recommended

Software:
- Python 3.9.6 or higher
- The following Python libraries:

    Library         Version    Install Command
    --------------  ---------  ---------------------------
    opencv-python   4.x        pip install opencv-python
    numpy           1.x        pip install numpy
    kociemba        1.2.1      pip install kociemba


================================================================================
INSTALLATION
================================================================================

1. Download or the project folder
2. Open a terminal in the project folder
3. Install all dependencies:

    pip install opencv-python numpy kociemba

4. Run the application:

    python main.py


================================================================================
FILE STRUCTURE
================================================================================

File                      Description
------------------------  ----------------------------------------------------
main.py                   Entry point, main loop, keyboard input handling
camera.py                 Webcam initialisation and frame capture
colour_detector.py        HSV colour detection and calibration
cube_state.py             Stores scanned faces and builds Kociemba string
solver.py                 Calls Kociemba library and formats the solution
display.py                All rendering including grid, labels and solution screen
colour_calibration.json   Saved calibration thresholds (auto-generated)


================================================================================
KEY BINDINGS
================================================================================

Key      Action
-------  -----------------------------------------------------------------
N        Start a new cube scan
SPACE    Capture current face (scanning) / Toggle auto-play (solution)
S        Solve the cube after all 6 faces are scanned
C        Open calibration mode
A        Go back one step (solution mode)
D        Go forward one step (solution mode)
Q        Exit solution mode / Quit application
ESC      Exit fullscreen


================================================================================
TROUBLESHOOTING
================================================================================

Camera not found on startup
----------------------------
The application defaults to webcam index 1. If you only have one camera,
open camera.py and change cv2.VideoCapture(1 to cv2.VideoCapture(0.

Colours detecting incorrectly
------------------------------
Press C to run calibration. Make sure the lighting is consistent and you
are using a matte finish cube. Hold each centre sticker steady inside the
square when sampling.

Solver rejects the cube
-----------------------
This means one or more stickers were misread during scanning. Press N to
start a new scan. Check that each face is well lit and centred in the grid
before pressing SPACE.

Having to recalibrate every session
------------------------------------
Once calibrated the thresholds are saved automatically to 
colour_calibration.json. If this file is missing or deleted, calibration
will need to be run again. As long as the lighting has not changed 
significantly between sessions, the saved calibration will work.

Application runs slowly
-----------------------
Make sure no other applications are using the webcam. If frame rate is
still low, try reducing the capture resolution in camera.py by lowering
CAP_PROP_FRAME_WIDTH and CAP_PROP_FRAME_HEIGHT.
