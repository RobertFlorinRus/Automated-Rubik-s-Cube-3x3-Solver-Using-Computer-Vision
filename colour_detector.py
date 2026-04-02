import cv2
import numpy as np
import json
import os

class ColourDetector:
    def __init__(self):
        self.calibrated_samples = {}
        
        # Load saved calibration on startup, fall back to defaults if not found
        self.colour_ranges = self.load_calibration()

    def load_calibration(self):
        filepath = 'colour_calibration.json'
        
        if os.path.exists(filepath):
            print(f"[OK] Loading calibration from {os.path.abspath(filepath)}")
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                    
                    if 'samples' in data:
                        self.calibrated_samples = data['samples']
                        print(f"[OK] Loaded calibration for {len(self.calibrated_samples)} colours")
                        
                    return data.get('ranges', self.get_default_ranges())
                
            except Exception as e:
                print(f"[ERROR] Failed to load calibration: {e}")
                return self.get_default_ranges()
        else:
            print(f"[!] No calibration file found at {os.path.abspath(filepath)}")
            print("[!] Please calibrate by pressing C")
            return self.get_default_ranges()

    def get_default_ranges(self):
        
        # Fallback HSV threshold ranges used when no calibration file exists
        return {
            'WHITE':  [0,   0,   100, 180, 25,  255],
            'YELLOW': [20,  100, 100, 35,  255, 255],
            'ORANGE': [3,   200, 140, 10,  255, 255],
            'RED':    [0,   200, 80,  3,   255, 145],
            'RED2':   [175, 150, 80,  180, 255, 255], # Red wraps around hue 0-179
            'GREEN':  [40,  80,  80,  85,  255, 255],
            'BLUE':   [90,  100, 100, 130, 255, 255]
        }

    def save_calibration(self):
        data = {'ranges': self.colour_ranges, 'samples': self.calibrated_samples}
        filepath = 'colour_calibration.json'
        
        try:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"[OK] Calibration saved to {os.path.abspath(filepath)}")
        except Exception as e:
            print(f"[ERROR] Failed to save calibration: {e}")

    def detect_colour_hsv(self, roi):
        # Convert region to HSV and take median to reduce noise and reflections
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        avg_h = np.median(hsv[:, :, 0])
        avg_s = np.median(hsv[:, :, 1])
        avg_v = np.median(hsv[:, :, 2])

        # If calibrated, use nearest-neighbour distance matching against samples
        if self.calibrated_samples:
            best_match = 'UNKNOWN'
            best_distance = float('inf')
            
            for colour, sample in self.calibrated_samples.items():
                # Hue is circular so take the shorter angular distance
                h_diff = min(abs(avg_h - sample['h_mean']), 180 - abs(avg_h - sample['h_mean']))
                s_diff = abs(avg_s - sample['s_mean'])
                v_diff = abs(avg_v - sample['v_mean'])
                
                # Weight hue more for saturated colours, value more for low-saturation (white)
                distance = (h_diff * 2 + s_diff + v_diff) if sample['s_mean'] > 50 else (h_diff + s_diff + v_diff * 2)
                
                if distance < best_distance:
                    best_distance = distance
                    best_match = colour
                    
            return best_match

        # Fallback: manual threshold checks when no calibration exists
        if avg_s < 25 and avg_v > 100:
            return 'WHITE'
        
        # Orange and red share a similar hue range so handle them together
        if 0 <= avg_h <= 10 and avg_s > 200:
            return 'ORANGE' if avg_v > 145 else 'RED'

        best_match = 'UNKNOWN'
        best_score = 0
        
        for colour, ranges in self.colour_ranges.items():
            if colour in ['ORANGE', 'RED']:
                continue
            
            h_min, s_min, v_min, h_max, s_max, v_max = ranges
            
            if h_min <= avg_h <= h_max and s_min <= avg_s <= s_max and v_min <= avg_v <= v_max:
                # Score by proximity to centre of hue range to prefer best match
                h_centre = (h_min + h_max) / 2
                score = 1 / (1 + abs(avg_h - h_centre))
                
                if score > best_score:
                    best_score = score
                    best_match = colour.replace('2', '') # RED2 maps back to RED
                    
        return best_match

    def get_colour_display(self, colour):
        # Maps colour name to BGR values for rendering on screen
        colours = {
            'WHITE':   (255, 255, 255),
            'YELLOW':  (0,   255, 255),
            'ORANGE':  (0,   165, 255),
            'RED':     (0,   0,   255),
            'GREEN':   (0,   255, 0  ),
            'BLUE':    (255, 0,   0  ),
            'UNKNOWN': (128, 128, 128)
        }
        return colours.get(colour, (128, 128, 128))

    def calibrate(self, cap):
        colours_to_calibrate = ['WHITE', 'YELLOW', 'ORANGE', 'RED', 'GREEN', 'BLUE']
        print("\n=== COLOUR CALIBRATION MODE ===")
        print("Hold each colour's CENTRE sticker in the middle square")
        print("Press SPACE when the colour is stable\n")

        cv2.namedWindow('Calibration', cv2.WND_PROP_FULLSCREEN)
        cv2.setWindowProperty('Calibration', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

        for colour in colours_to_calibrate:
            samples_h, samples_s, samples_v = [], [], []
            num_samples = 0
            target_samples = 30
            waiting = True
            print(f"\nShow {colour} face - press SPACE to start sampling...")

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                # Flip frame to correct webcam mirroring
                frame = cv2.flip(frame, 1)
                height, width = frame.shape[:2]
                cx, cy = width // 2, height // 2
                sq = 80
                x1, y1 = cx - sq // 2, cy - sq // 2
                x2, y2 = x1 + sq, y1 + sq

                # Green border = waiting for input, yellow = sampling in progress
                border_colour = (0, 255, 0) if waiting else (0, 255, 255)
                cv2.rectangle(frame, (x1 - 3, y1 - 3), (x2 + 3, y2 + 3), border_colour, 3)

                roi = frame[y1:y2, x1:x2]
                hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
                avg_h = np.median(hsv[:, :, 0])
                avg_s = np.median(hsv[:, :, 1])
                avg_v = np.median(hsv[:, :, 2])

                if not waiting:
                    # Draw sampling progress bar
                    bw, bh = 400, 30
                    bx, by = (width - bw) // 2, height - 100
                    cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), (50, 50, 50), -1)
                    progress = int((num_samples / target_samples) * bw)
                    cv2.rectangle(frame, (bx, by), (bx + progress, by + bh), (0, 255, 0), -1)
                    cv2.putText(frame, f"{num_samples}/{target_samples}", (bx + bw // 2 - 40, by + 22),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
                    
                    samples_h.append(avg_h)
                    samples_s.append(avg_s)
                    samples_v.append(avg_v)
                    num_samples += 1
                    
                    if num_samples >= target_samples:
                        break

                cv2.putText(frame, f"Calibrating: {colour}", (40, 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 1, cv2.LINE_AA)
                
                instruction = "Position CENTRE sticker in the square, then press SPACE" if waiting else "Hold steady... sampling"
                cv2.putText(frame, instruction, (40, 100),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1, cv2.LINE_AA)
                
                cv2.putText(frame, f"HSV: {int(avg_h)}, {int(avg_s)}, {int(avg_v)}", (40, height - 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 200, 255), 1, cv2.LINE_AA)

                cv2.imshow('Calibration', frame)
                key = cv2.waitKeyEx(1)
                
                if key == ord(' ') and waiting:
                    waiting = False
                    print(f"Sampling {colour}...")
                elif key == ord('q'):
                    cv2.destroyWindow('Calibration')
                    return False

            # Calculate mean and standard deviation from 30 samples
            h_mean, s_mean, v_mean = np.mean(samples_h), np.mean(samples_s), np.mean(samples_v)
            h_std,  s_std,  v_std  = np.std(samples_h),  np.std(samples_s),  np.std(samples_v)

            self.calibrated_samples[colour] = {
                'h_mean': float(h_mean), 's_mean': float(s_mean), 'v_mean': float(v_mean),
                'h_std':  float(h_std),  's_std':  float(s_std),  'v_std':  float(v_std)
            }

            # Set threshold bounds at mean ± 2.5 standard deviations
            t = 2.5
            self.colour_ranges[colour] = [
                max(0,   int(h_mean - t * h_std)), max(0,   int(s_mean - t * s_std)), max(0,   int(v_mean - t * v_std)),
                min(180, int(h_mean + t * h_std)), min(255, int(s_mean + t * s_std)), min(255, int(v_mean + t * v_std))
            ]
            print(f"{colour} calibrated: H={int(h_mean)}±{int(h_std)} S={int(s_mean)}±{int(s_std)} V={int(v_mean)}±{int(v_std)}")

        print("\nCalibration complete!")
        self.save_calibration()
        cv2.destroyWindow('Calibration')
        return True