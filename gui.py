import tkinter as tk
import random
import math

# =========================
# PHYSICS CONSTANTS
# =========================
g = 9.81 * 50
dt = 0.016
floor_y = 420
left_wall = 0
right_wall = 650

# =========================
# BALL CLASS
# =========================
class Ball:
    def __init__(self, x, y, vx, vy, r, mass, color):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.r = r
        self.mass = mass
        self.color = color
        self.id = None

    def step(self):
        # gravity
        self.vy += g * dt

        # motion
        self.x += self.vx * dt
        self.y += self.vy * dt

        # floor collision
        if self.y + self.r >= floor_y:
            self.y = floor_y - self.r
            self.vy *= -0.75

        # wall collisions (FIX for going off screen)
        if self.x - self.r <= left_wall:
            self.x = self.r
            self.vx *= -1

        if self.x + self.r >= right_wall:
            self.x = right_wall - self.r
            self.vx *= -1

# =========================
# APP SETUP
# =========================
root = tk.Tk()
root.title("Physics Sandbox - Momentum Engine")
root.geometry("900x500")
root.configure(bg="#1e1e1e")

# LEFT PANEL
panel = tk.Frame(root, width=250, bg="#2b2b2b")
panel.pack(side="left", fill="y")

title = tk.Label(panel, text="Physics Sandbox", fg="white", bg="#2b2b2b", font=("Arial", 14))
title.pack(pady=10)

info = tk.Label(
    panel,
    text="Gravity + Momentum\nEuler ODE Solver\ndt = 0.016s",
    fg="white",
    bg="#2b2b2b",
    justify="left"
)
info.pack(pady=10)

# =========================
# CANVAS
# =========================
canvas = tk.Canvas(root, width=650, height=500, bg="black")
canvas.pack(side="right")

canvas.create_line(0, floor_y, 650, floor_y, fill="white", width=2)

# =========================
# BALL STORAGE
# =========================
balls = []

def create_ball(x=None, y=50):
    colors = ["cyan", "red", "lime", "orange", "yellow", "magenta"]

    b = Ball(
        x if x is not None else random.randint(50, 600),
        y,
        random.randint(-120, 120),
        0,
        random.randint(10, 30),
        random.uniform(1, 5),
        random.choice(colors)
    )

    b.id = canvas.create_oval(
        b.x - b.r, b.y - b.r,
        b.x + b.r, b.y + b.r,
        fill=b.color
    )

    balls.append(b)

# start with 2 balls
create_ball(200)
create_ball(450)

# =========================
# CONTROLS
# =========================
def restart():
    global balls
    for b in balls:
        canvas.delete(b.id)
    balls = []
    create_ball(200)
    create_ball(450)

def add_ball():
    create_ball()

btn_restart = tk.Button(panel, text="Restart", command=restart)
btn_restart.pack(pady=10)

btn_add = tk.Button(panel, text="Add Ball", command=add_ball)
btn_add.pack(pady=10)

# =========================
# UPDATE LOOP
# =========================
def update():
    for b in balls:
        b.step()

    # render
    for b in balls:
        canvas.coords(
            b.id,
            b.x - b.r, b.y - b.r,
            b.x + b.r, b.y + b.r
        )
    
    # =========================
    # BALL-BALL COLLISIONS
    # =========================
    for i in range(len(balls)):
        for j in range(i + 1, len(balls)):
            b1 = balls[i]
            b2 = balls[j]

            dx = b2.x - b1.x
            dy = b2.y - b1.y
            dist = math.sqrt(dx*dx + dy*dy)

            min_dist = b1.r + b2.r

            if dist < min_dist and dist != 0:
                # normal vector
                nx = dx / dist
                ny = dy / dist

                # relative velocity
                rvx = b2.vx - b1.vx
                rvy = b2.vy - b1.vy

                # velocity along normal
                vel_along_normal = rvx * nx + rvy * ny

                # only resolve if moving toward each other
                if vel_along_normal < 0:
                    m1 = b1.mass
                    m2 = b2.mass

                    # impulse scalar (elastic collision approx)
                    j = -(1 + 0.9) * vel_along_normal
                    j /= (1/m1 + 1/m2)

                    impulse_x = j * nx
                    impulse_y = j * ny

                    b1.vx -= impulse_x / m1
                    b1.vy -= impulse_y / m1
                    b2.vx += impulse_x / m2
                    b2.vy += impulse_y / m2

                    # separation (prevents sticking)
                    overlap = min_dist - dist
                    b1.x -= nx * overlap * 0.5
                    b1.y -= ny * overlap * 0.5
                    b2.x += nx * overlap * 0.5
                    b2.y += ny * overlap * 0.5

    root.after(16, update)

update()
root.mainloop()