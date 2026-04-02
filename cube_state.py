class CubeState:
    def __init__(self):
        self.cube_state = {}
        
        # Kociemba expects faces in this exact order
        self.face_order = ['U', 'R', 'F', 'D', 'L', 'B']
        self.face_names = {
            'U': 'UP face (yellow center at camera, green center up)',
            'R': 'RIGHT face (red center at camera, yellow center up)',
            'F': 'FRONT face (blue center at camera, yellow center up)',
            'D': 'DOWN face (white center at camera, blue center up)',
            'L': 'LEFT face (orange center at camera, yellow center up)',
            'B': 'BACK face (green center at camera, yellow center up)'
        }

        self.current_face_index = 0
        self.scanning_mode = False

    def reset(self):
        self.cube_state = {}
        self.current_face_index = 0
        self.scanning_mode = True
        print("\n=== Starting cube scan ===")
        print("Scan order: UP → RIGHT → FRONT → DOWN → LEFT → BACK")

    def capture_face(self, colours):
        if self.current_face_index >= len(self.face_order):
            return
        
        face = self.face_order[self.current_face_index]
        
        # Reverse each row to correct for webcam mirroring
        unmirrored = []
        for row in range(3):
            row_start = row * 3
            unmirrored.extend(reversed(colours[row_start:row_start + 3]))

        self.cube_state[face] = unmirrored
        print(f"[OK] Captured {face}: {unmirrored}")
        self.current_face_index += 1
        
        if self.current_face_index >= len(self.face_order):
            print("\nAll faces captured! Press S to solve")
            self.scanning_mode = False

    def validate(self):
        if len(self.cube_state) != 6:
            return False, "Not all faces scanned"
        
        # Each of the 6 colours must appear exactly 9 times
        colour_counts = {}
        for face, colours in self.cube_state.items():
            for colour in colours:
                colour_counts[colour] = colour_counts.get(colour, 0) + 1
                
        for colour in ['WHITE', 'YELLOW', 'ORANGE', 'RED', 'GREEN', 'BLUE']:
            count = colour_counts.get(colour, 0)
            if count != 9:
                return False, f"{colour}: {count}/9 stickers (should be 9)"
            
        return True, "Valid cube!"

    def get_instruction(self):
        if self.current_face_index >= len(self.face_order):
            return "All faces scanned! Press S to solve"
        face = self.face_order[self.current_face_index]
        name = self.face_names[face]
        return f"Show {name} - Press SPACE to capture ({self.current_face_index + 1}/6)"


    def to_kociemba(self):
        if len(self.cube_state) != 6:
            return None
        
        # Maps detected colour names to Kociemba face letters
        colour_map = {
            'YELLOW': 'U', 'RED': 'R', 'BLUE': 'F',
            'WHITE': 'D', 'ORANGE': 'L', 'GREEN': 'B'
        }
        
        cube_string = ""
        for face in ['U', 'R', 'F', 'D', 'L', 'B']:
            if face not in self.cube_state:
                return None
            for colour in self.cube_state[face]:
                if colour not in colour_map:
                    return None
                cube_string += colour_map[colour]
                
        return cube_string