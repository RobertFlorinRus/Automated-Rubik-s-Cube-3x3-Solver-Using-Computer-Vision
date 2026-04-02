import cv2

class Display:
    def draw_text_with_background(self, frame, text, position, font_scale=0.6,
                                   text_colour=(255, 255, 255), bg_colour=(0, 0, 0),
                                   thickness=1, padding=10):
        font = cv2.FONT_HERSHEY_SIMPLEX
        (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, thickness)
        x, y = position
        
        # Draw semi-transparent background rectangle behind text
        overlay = frame.copy()
        cv2.rectangle(overlay,
                     (x - padding, y - text_height - padding),
                     (x + text_width + padding, y + baseline + padding),
                     bg_colour, -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        cv2.putText(frame, text, (x, y), font, font_scale, text_colour, thickness, cv2.LINE_AA)
        
        return text_height + baseline + padding * 2

    def draw_sticker_regions(self, frame):
        height, width = frame.shape[:2]
        cx, cy = width // 2, height // 2
        square_size = 80
        gap = 20
        positions = []
        
        # Draw 3x3 grid of sampling regions centred on the frame
        for row in range(3):
            for col in range(3):
                x = cx + (col - 1) * (square_size + gap) - square_size // 2
                y = cy + (row - 1) * (square_size + gap) - square_size // 2
                positions.append((x, y, x + square_size, y + square_size))
                cv2.rectangle(frame, (x, y), (x + square_size, y + square_size),
                            (255, 255, 255), 2, cv2.LINE_AA)
        return frame, positions

    def draw_colour_labels(self, frame, positions, colours, get_colour_display_fn):
        for i, (x1, y1, x2, y2) in enumerate(positions):
            if i >= len(colours):
                continue
            colour = colours[i]
            label = colour[0] # First letter of colour name as the label
            font = cv2.FONT_HERSHEY_SIMPLEX
            (text_w, text_h), _ = cv2.getTextSize(label, font, 0.5, 1)
            bw, bh = 20, 20
            bx = x1 + (80 - bw) // 2
            by = y1 - 25
            
            # Draw coloured badge above each sticker region
            cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), (40, 40, 40), -1)
            cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), get_colour_display_fn(colour), 2, cv2.LINE_AA)
            cv2.putText(frame, label, (bx + (bw - text_w) // 2, by + (bh + text_h) // 2),
                       font, 0.5, (255, 255, 255), 1, cv2.LINE_AA)

    def draw_cube_state(self, frame, cube_state, face_order, get_colour_display_fn):
        if not cube_state:
            return
        
        height, width = frame.shape[:2]
        grid_size, gap = 15, 2
        start_x, start_y = width - 250, 100
        
        # Draw a small live mini map of scanned faces in the top right corner
        for i, face in enumerate(face_order):
            if face not in cube_state:
                continue
            
            fx = start_x
            fy = start_y + i * (grid_size * 3 + gap * 2 + 30)
            cv2.putText(frame, face, (fx - 20, fy + 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1, cv2.LINE_AA)
            
            for row in range(3):
                for col in range(3):
                    idx = row * 3 + col
                    if idx < len(cube_state[face]):
                        colour = cube_state[face][idx]
                        x = fx + col * (grid_size + gap)
                        y = fy + row * (grid_size + gap)
                        bgr = get_colour_display_fn(colour)
                        cv2.rectangle(frame, (x, y), (x + grid_size, y + grid_size), bgr, -1)
                        cv2.rectangle(frame, (x, y), (x + grid_size, y + grid_size), (200, 200, 200), 1, cv2.LINE_AA)

    def draw_solution(self, frame, solution_moves, current_move_index, auto_play):
        height, width = frame.shape[:2]

        # Darken the webcam feed so the solution text is readable
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (width, height), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

        # Step counter at the top
        cv2.putText(frame, f"Step {current_move_index + 1} of {len(solution_moves)}",
                   (width // 2 - 100, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2, cv2.LINE_AA)

        # Split the formatted move into notation and plain English instruction
        current_move = solution_moves[current_move_index]
        move_notation   = current_move.split('(')[0].strip()
        move_instruction = current_move.split('(')[1].strip(')') if '(' in current_move else ""

        # Display the move notation large in the centre of the screen
        cv2.putText(frame, move_notation, (width // 2 - 50, height // 2 - 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 4.0, (0, 255, 255), 6, cv2.LINE_AA)

        # Word wrap the instruction text to fit within the frame width
        words = move_instruction.split()
        lines, current_line = [], []
        
        for word in words:
            current_line.append(word)
            (tw, _), _ = cv2.getTextSize(' '.join(current_line), cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
            if tw > width - 200:
                current_line.pop()
                lines.append(' '.join(current_line))
                current_line = [word]
                
        if current_line:
            lines.append(' '.join(current_line))

        for i, line in enumerate(lines):
            cv2.putText(frame, line, (width // 2 - 300, height // 2 + 20 + i * 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2, cv2.LINE_AA)

        # Controls and status text at the bottom
        controls_y = height - 80
        if auto_play:
            ctrl_text   = "SPACE: Pause  |  A: Previous  |  D: Next  |  Q: Exit"
            status_text = "Auto-playing..."
            status_col  = (0, 255, 0)
        else:
            ctrl_text   = "SPACE: Auto-play  |  A: Previous  |  D: Next  |  Q: Exit"
            status_text = "Paused"
            status_col  = (0, 140, 255)

        cv2.putText(frame, ctrl_text, (width // 2 - 350, controls_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(frame, status_text, (width // 2 - 50, controls_y + 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_col, 2, cv2.LINE_AA)

        # Progress bar showing position in the solution sequence
        bw, bh = 600, 20
        bx = (width - bw) // 2
        by = 120
        cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), (50, 50, 50), -1)
        progress = int(((current_move_index + 1) / len(solution_moves)) * bw)
        cv2.rectangle(frame, (bx, by), (bx + progress, by + bh), (0, 255, 0), -1)
        
        # Show completion message when on the last step
        if current_move_index == len(solution_moves) - 1:
            cv2.putText(frame, "Cube Solved! Press Q to return",
                        (width // 2 - 250, height - 130),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2, cv2.LINE_AA)