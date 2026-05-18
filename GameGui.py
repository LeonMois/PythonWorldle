import tkinter as tk
from tkinter.ttk import Combobox
from PIL import ImageTk, Image
import colorsys
import math


_ROW_Y_START = 222
_ROW_STEP = 32
_ROW_HEIGHT = 30
_DIRECTION_ANGLES = {
    'N': 0, 'NE': 45, 'E': 90, 'SE': 135,
    'S': 180, 'SW': 225, 'W': 270, 'NW': 315,
}


class View:
    def __init__(self):
        self._guess_count = 0

    def setup_window(self, controller, country):
        self.window = tk.Tk()
        self.window.geometry("500x600+700+300")
        self.window.title("Worldle")
        self.window.configure(bg='#1a1a2e')
        self.window.resizable(False, False)

        self.canvas = tk.Canvas(self.window, width=500, height=420,
                                bg='#1a1a2e', highlightthickness=0)
        self.canvas.pack()

        img = Image.open(f"country_pics/{country}.png")
        img.thumbnail((490, 215))
        self._country_photo = ImageTk.PhotoImage(img)
        self.canvas.create_image(250, 110, anchor=tk.CENTER, image=self._country_photo)

        for i in range(6):
            y = _ROW_Y_START + i * _ROW_STEP
            self.canvas.create_rectangle(10, y, 490, y + _ROW_HEIGHT,
                                         fill='#2a2a4e', outline='#3a3a5e')

        self.canvas.create_text(250, 418, text="green = close, red = far",
                                fill='#888888', font=('Helvetica', 9))

        bottom = tk.Frame(self.window, bg='#1a1a2e', width=500, height=180)
        bottom.pack()
        bottom.pack_propagate(False)

        self.combo = Combobox(bottom, width=35)
        self.combo.pack(pady=15)

        self.btn = tk.Button(bottom, text="Guess", fg='white', bg='#16213e',
                             activebackground='#0f3460',
                             command=controller.process_guess)
        self.btn.pack()

        self.information_display = tk.Label(bottom, text="", fg='white',
                                            bg='#1a1a2e', font=('Helvetica', 10))
        self.information_display.pack(pady=5)

    def _interpolate_color(self, distance_km: int) -> str:
        hue = max(0.0, 120 * (1 - distance_km / 20000)) / 360
        r, g, b = colorsys.hls_to_rgb(hue, 0.5, 0.8)
        return f'#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}'

    def _arrow_points(self, x: int, y: int, direction: str) -> list:
        angle_rad = math.radians(_DIRECTION_ANGLES.get(direction, 0))
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)
        template = [(0, -7), (-5, 5), (5, 5)]
        return [
            (px * cos_a - py * sin_a + x, px * sin_a + py * cos_a + y)
            for px, py in template
        ]

    def _draw_arrow(self, x: int, y: int, direction: str):
        pts = self._arrow_points(x, y, direction)
        flat = [coord for pt in pts for coord in pt]
        self.canvas.create_polygon(flat, fill='#ffffff', outline='#000000', width=1)

    def _draw_guess_row(self, row_index: int, country: str, distance: int, direction: str):
        y = _ROW_Y_START + row_index * _ROW_STEP
        color = self._interpolate_color(distance)
        self.canvas.create_rectangle(10, y, 490, y + _ROW_HEIGHT,
                                     fill=color, outline='#3a3a5e')
        self.canvas.create_text(20, y + _ROW_HEIGHT // 2, text=country,
                                anchor=tk.W, fill='white', font=('Helvetica', 9))
        self.canvas.create_text(250, y + _ROW_HEIGHT // 2, text=f"{distance} km",
                                fill='white', font=('Helvetica', 9))
        self._draw_arrow(460, y + _ROW_HEIGHT // 2, direction)

    def wrong_guess(self, country: str, distance: int, direction: str):
        self._draw_guess_row(self._guess_count, country, distance, direction)
        self._guess_count += 1
        self.information_display["text"] = ""

    def not_a_country(self):
        self.information_display["text"] = "Invalid country, try again"

    def win(self):
        self.canvas.create_rectangle(5, 5, 495, 218,
                                     outline='#2ecc71', width=3)
        self.canvas.create_text(250, 110, text="You got it!",
                                fill='white', font=('Helvetica', 14, 'bold'))
        self.btn["state"] = "disabled"

    def lose(self, country: str):
        self.canvas.create_rectangle(5, 5, 495, 218,
                                     outline='#e74c3c', width=3)
        self.canvas.create_text(250, 320, text=country,
                                fill='white', font=('Helvetica', 14, 'bold'))
        self.btn["state"] = "disabled"

    def fill_combobox(self, matrix: list):
        for m in matrix:
            if m[0] not in self.combo['values']:
                self.combo['values'] = (*self.combo['values'], str(m[0]).replace('"', ''))

    def start_mainloop(self):
        self.window.mainloop()

    def get_guess(self):
        return self.combo.get()
