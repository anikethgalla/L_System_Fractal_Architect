import tkinter as tk
from tkinter import ttk, messagebox
import turtle
import colorsys

class LSystemArchitect:
    def __init__(self, root):
        self.root = root
        self.root.title("L-System Fractal Architect")
        self.root.geometry("1000x700")

        # --- Layout Configuration ---
        self.control_panel = tk.Frame(root, width=300, bg="#f0f0f0", padx=10, pady=10)
        self.control_panel.pack(side=tk.LEFT, fill=tk.Y)
        
        self.canvas_frame = tk.Frame(root)
        self.canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # --- Turtle Setup ---
        self.canvas = tk.Canvas(self.canvas_frame, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Embed RawTurtle in the canvas
        self.screen = turtle.TurtleScreen(self.canvas)
        self.screen.bgcolor("black")  # High contrast for fractals
        self.t = turtle.RawTurtle(self.screen)
        self.t.hideturtle()
        self.t.speed(0)

        # --- Input Dashboard ---
        self._create_inputs()

    def _create_inputs(self):
        """Generates the Input Dashboard."""
        style = {"bg": "#f0f0f0", "font": ("Arial", 10)}
        
        # Title
        tk.Label(self.control_panel, text="Architect Controls", font=("Arial", 14, "bold"), bg="#f0f0f0").pack(pady=(0, 20))

        # Axiom
        tk.Label(self.control_panel, text="Axiom (Start String):", **style).pack(anchor="w")
        self.axiom_entry = tk.Entry(self.control_panel)
        self.axiom_entry.insert(0, "X") # Default: Fractal Plant
        self.axiom_entry.pack(fill=tk.X, pady=(0, 10))

        # Rules
        tk.Label(self.control_panel, text="Rules (Symbol:Replacement):", **style).pack(anchor="w")
        tk.Label(self.control_panel, text="One rule per line", font=("Arial", 8), bg="#f0f0f0", fg="gray").pack(anchor="w")
        self.rules_text = tk.Text(self.control_panel, height=5, width=30)
        # Default: Fractal Plant Rules
        self.rules_text.insert(tk.END, "X:F+[[X]-X]-F[-FX]+X\nF:FF") 
        self.rules_text.pack(pady=(0, 10))

        # Angle
        tk.Label(self.control_panel, text="Angle (Degrees):", **style).pack(anchor="w")
        self.angle_entry = tk.Entry(self.control_panel)
        self.angle_entry.insert(0, "25")
        self.angle_entry.pack(fill=tk.X, pady=(0, 10))

        # Iterations
        tk.Label(self.control_panel, text="Iterations (N):", **style).pack(anchor="w")
        self.iter_scale = tk.Scale(self.control_panel, from_=1, to=8, orient=tk.HORIZONTAL, bg="#f0f0f0")
        self.iter_scale.set(5)
        self.iter_scale.pack(fill=tk.X, pady=(0, 10))

        # Length (Step size)
        tk.Label(self.control_panel, text="Step Length:", **style).pack(anchor="w")
        self.length_entry = tk.Entry(self.control_panel)
        self.length_entry.insert(0, "5")
        self.length_entry.pack(fill=tk.X, pady=(0, 20))

        # Generate Button
        self.btn_generate = tk.Button(self.control_panel, text="RENDER FRACTAL", 
                                      bg="#4CAF50", fg="white", font=("Arial", 10, "bold"),
                                      command=self.run_lsystem)
        self.btn_generate.pack(fill=tk.X, pady=10)
        
        # Info Box
        info = (
            "Keys:\n"
            "F: Forward\n"
            "+: Turn Right\n"
            "-: Turn Left\n"
            "[: Push State (Branch)\n"
            "]: Pop State (Return)"
        )
        tk.Label(self.control_panel, text=info, justify=tk.LEFT, bg="#e0e0e0", relief=tk.SUNKEN, padx=5, pady=5).pack(fill=tk.X, pady=20)

    def parse_rules(self):
        """Parses the raw text rules into a dictionary."""
        raw_rules = self.rules_text.get("1.0", tk.END).strip().split('\n')
        rules = {}
        for line in raw_rules:
            if ':' in line:
                key, val = line.split(':', 1)
                rules[key.strip()] = val.strip()
        return rules

    def expand_string(self, axiom, rules, n):
        """The Recursive Engine: Expands string N times."""
        current_string = axiom
        for _ in range(n):
            next_string = []
            for char in current_string:
                # Parallel replacement: check rules, otherwise keep char
                next_string.append(rules.get(char, char))
            current_string = "".join(next_string)
        return current_string

    def get_rainbow_color(self, index, total):
        """Generates a color based on position/depth."""
        hue = (index / total) % 1.0
        r, g, b = colorsys.hsv_to_rgb(hue, 1.0, 1.0)
        return (r, g, b)

    def run_lsystem(self):
        # 1. Gather Inputs
        try:
            axiom = self.axiom_entry.get().strip()
            angle = float(self.angle_entry.get())
            iterations = self.iter_scale.get()
            step_length = float(self.length_entry.get())
            rules = self.parse_rules()
        except ValueError:
            messagebox.showerror("Input Error", "Please check your Angle and Length values.")
            return

        # 2. Expand String
        final_string = self.expand_string(axiom, rules, iterations)
        
        # 3. Setup Turtle for Optimization
        self.screen.tracer(0, 0)  # Brownie Point: Real-time Optimization
        self.t.reset()
        self.t.hideturtle()
        self.t.penup()
        self.t.goto(0, -250) # Start near bottom
        self.t.setheading(90) # Face up
        self.t.pendown()
        self.t.pensize(1)

        # 4. The Command Parser & Drawing Loop
        stack = [] # For [ and ] handling
        
        # Total instructions for color gradient calculation
        total_ops = len(final_string)
        
        for i, char in enumerate(final_string):
            # Brownie Point: Recursive Gradient
            # We change color based on progress through the string
            color = self.get_rainbow_color(i, total_ops)
            self.t.pencolor(color)

            if char == 'F':
                self.t.forward(step_length)
            elif char == '+':
                self.t.right(angle)
            elif char == '-':
                self.t.left(angle)
            elif char == '[': 
                # Brownie Point: Push state
                # Save position, heading, and current pencolor
                stack.append((self.t.pos(), self.t.heading()))
            elif char == ']': 
                # Brownie Point: Pop state
                if stack:
                    pos, heading = stack.pop()
                    self.t.penup()
                    self.t.goto(pos)
                    self.t.setheading(heading)
                    self.t.pendown()
            # X and other symbols are ignored for drawing, used only for expansion

        # 5. Final Update
        self.screen.update()

if __name__ == "__main__":
    root = tk.Tk()
    app = LSystemArchitect(root)
    root.mainloop()