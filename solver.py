class CubeSolver:
    def solve(self, cube_state):
        try:
            import kociemba
        except ImportError:
            return False, "Kociemba not installed. Run: pip install kociemba"

        # Validate sticker counts before passing to the library
        valid, message = cube_state.validate()
        if not valid:
            return False, f"Invalid cube: {message}"

        cube_string = cube_state.to_kociemba()
        if not cube_string:
            return False, "Failed to convert cube state"

        print(f"Cube string: {cube_string}")
        
        try:
            # Single call returns move sequence as a space-separated string
            solution = kociemba.solve(cube_string)
            return True, solution
        except Exception as e:
            return False, f"Solver error: {str(e)}"

    def format_solution(self, moves_string):
        # Maps each face letter to a human-readable name
        face_info = {
            'U': 'UP/Yellow',   'D': 'DOWN/White',
            'F': 'FRONT/Blue',  'B': 'BACK/Green',
            'R': 'RIGHT/Red',   'L': 'LEFT/Orange'
        }
        formatted_moves = []
        for move in moves_string.split():
            face = move[0]
            if len(move) == 1:
                direction = "clockwise 90 degrees"
            elif move[1] == "'":
                direction = "counter-clockwise 90 degrees"
            elif move[1] == "2":
                direction = "180 degrees (either direction)"
            else:
                direction = "unknown"
            face_name = face_info.get(face, 'Unknown')
            formatted_moves.append(f"{move:3s} (Turn {face_name} face {direction})")
        return formatted_moves