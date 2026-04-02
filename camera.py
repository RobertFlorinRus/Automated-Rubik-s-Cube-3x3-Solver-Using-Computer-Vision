import cv2

class Camera:
    def __init__(self):
        print("Attempting to open webcam...")
        
        # Index 1 targets external webcam; change to 0 if using built-in only
        self.cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)

        if not self.cap.isOpened():
            raise Exception("Could not open camera")

        # Set resolution, frame rate and format
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        # MJPG reduces USB bandwidth usage and improves frame rate consistency
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        
        # Buffer size of 1 ensures we always read the most recent frame
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        actual_fps = self.cap.get(cv2.CAP_PROP_FPS)
        actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"Camera: {actual_width}x{actual_height} @ {actual_fps} FPS")
        print("Webcam opened successfully!")

    def read(self):
        return self.cap.read()

    def release(self):
        self.cap.release()