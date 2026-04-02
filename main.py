import cv2
import time

from camera import Camera
from colour_detector import ColourDetector
from cube_state import CubeState
from solver import CubeSolver
from display import Display


def run():
    camera   = Camera()
    detector = ColourDetector()
    cube     = CubeState()
    solver   = CubeSolver()
    display  = Display()

    # Solution mode state variables
    solution_mode      = False
    solution_moves     = []
    current_move_index = 0
    auto_play          = False
    last_move_time     = 0
    auto_play_delay    = 4.0 # Seconds between auto-play steps

    cv2.namedWindow('Rubik Cube Scanner', cv2.WND_PROP_FULLSCREEN)
    cv2.setWindowProperty('Rubik Cube Scanner', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    while True:
        ret, frame = camera.read()
        if not ret:
            print("Failed to grab frame")
            break
        
        # Flip horizontally to correct for webcam mirroring
        frame = cv2.flip(frame, 1)
        height, width = frame.shape[:2]

        # Draw the 3x3 sticker grid and get pixel regions for each sticker
        frame, positions = display.draw_sticker_regions(frame)

        # Sample colour from each sticker region
        colours = []
        for (x1, y1, x2, y2) in positions:
            roi = frame[y1:y2, x1:x2]
            if roi.size > 0:
                colours.append(detector.detect_colour_hsv(roi))

        # Advance auto-play to the next step after the delay
        if solution_mode and auto_play:
            now = time.time()
            if now - last_move_time >= auto_play_delay:
                if current_move_index < len(solution_moves) - 1:
                    current_move_index += 1
                    last_move_time = now
                else:
                    auto_play = False
                    print("\n[OK] Solution complete!")

        if not solution_mode:
            display.draw_colour_labels(frame, positions, colours, detector.get_colour_display)

            # Show calibration status in top left
            calib_status  = "Calibrated" if detector.calibrated_samples else "Not Calibrated"
            status_colour = (0, 255, 0) if detector.calibrated_samples else (0, 140, 255)
            display.draw_text_with_background(frame, calib_status, (40, 50),
                                             font_scale=0.5, text_colour=status_colour,
                                             bg_colour=(30, 30, 30))

            # Draw mini cube state diagram in top right
            display.draw_cube_state(frame, cube.cube_state, cube.face_order, detector.get_colour_display)

            # Show scanning instruction if in scanning mode
            if cube.scanning_mode:
                display.draw_text_with_background(frame, cube.get_instruction(), (40, 100),
                                                  font_scale=0.6, text_colour=(0, 255, 255),
                                                  bg_colour=(40, 40, 40))
            
            # Always show key bindings at the bottom
            display.draw_text_with_background(
                frame, "N: New Scan  |  SPACE: Capture  |  S: Solve  |  C: Calibrate  |  Q: Quit",
                (40, height - 40), font_scale=0.4, text_colour=(200, 200, 200), bg_colour=(20, 20, 20))

        if solution_mode:
            display.draw_solution(frame, solution_moves, current_move_index, auto_play)

        cv2.imshow('Rubik Cube Scanner', frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            if solution_mode:
                solution_mode = False
                auto_play = False
                print("\nExited solution mode")
            else:
                break

        elif key == 27:  # ESC - exit fullscreen
            cv2.setWindowProperty('Rubik Cube Scanner', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_NORMAL)

        elif key == ord(' '):
            if solution_mode:
                auto_play = not auto_play                 # Toggle auto-play on and off
                last_move_time = time.time()
                print("\n[OK] Auto-play", "started" if auto_play else "paused")
            elif cube.scanning_mode and cube.current_face_index < len(cube.face_order):
                cube.capture_face(colours)
            else:
                print(f"\nCaptured colours: {colours}")

        elif key == ord('a'):
            # Go back one step in solution mode
            if solution_mode and current_move_index > 0:
                current_move_index -= 1
                auto_play = False

        elif key == ord('d'):
            # Go forward one step in solution mode
            if solution_mode and current_move_index < len(solution_moves) - 1:
                current_move_index += 1
                auto_play = False

        elif key == ord('c'):
            if not solution_mode:
                cv2.destroyWindow('Rubik Cube Scanner')
                if detector.calibrate(camera.cap):
                    cv2.namedWindow('Rubik Cube Scanner', cv2.WND_PROP_FULLSCREEN)
                    cv2.setWindowProperty('Rubik Cube Scanner', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
                else:
                    break

        elif key == ord('n'):
            if not solution_mode:
                cube.reset()

        elif key == ord('s'):
            if not solution_mode and len(cube.cube_state) == 6:
                print("\nSolving cube...")
                success, result = solver.solve(cube)
                if success:
                    print(f"\n[OK] Solution found! Total moves: {len(result.split())}\n")
                    solution_moves = solver.format_solution(result)
                    for i, move in enumerate(solution_moves, 1):
                        print(f"Step {i:2d}: {move}")
                    print(f"\nRaw notation: {result}")
                    solution_mode      = True
                    current_move_index = 0
                    auto_play          = False
                else:
                    print(f"\n[ERROR] {result}")
            elif not solution_mode:
                print("\n[ERROR] Scan all 6 faces first (Press N to start)")

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    try:
        run()
    except Exception as e:
        print(f"Error: {e}")