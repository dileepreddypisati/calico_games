import tkinter as tk
from PIL import Image, ImageTk, ImageDraw
from utils import ResizableScreen, base_window, LF, round_rect
 
class YourCart(ResizableScreen):
    def draw_grad_button(self, x1, y1, x2, y2, c1, c2, text, t_color="#b81e1e"):
        w, h = int(x2 - x1), int(y2 - y1)
        gradient = Image.new('RGBA', (w*2, h*2), (0,0,0,0))
        draw = ImageDraw.Draw(gradient)
        for i in range(h*2):
            r = int(int(c1[1:3], 16) + (int(c2[1:3], 16) - int(c1[1:3], 16)) * (i / (h*2)))
            g = int(int(c1[3:5], 16) + (int(c2[3:5], 16) - int(c1[3:5], 16)) * (i / (h*2)))
            b = int(int(c1[5:7], 16) + (int(c2[5:7], 16) - int(c1[5:7], 16)) * (i / (h*2)))
            draw.line([(0, i), (w*2, i)], fill=(r, g, b, 255))
        mask = Image.new('L', (w*2, h*2), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, w*2, h*2], radius=h, fill=255)
        gradient.putalpha(mask)
        img = gradient.resize((w, h), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(img)
        self.canvas.create_image(x1, y1, anchor="nw", image=photo)
        self._btns.append(photo)
        self.text(x1 + w/2, y1 + h/2, text, 36, t_color)
 
    def build(self, W, H):
        self._btns = []
        self.bg(W, H)
        self.pikachu(W, H)
 
        round_rect(self.canvas, 60, 130, W - 60, H - 60, r=40, fill="#4f7c28")
        self.text(W/2, 190, "YOUR CART", 52, "#A6D7FF")
 
        # Column Headers
        header_y = 280
        self.text(200, header_y, "ITEMS", 32, "#A6D7FF", anchor="w")
        self.text(W/2, header_y, "Quantity", 32, "#A6D7FF")
        self.text(W-200, header_y, "PRICE", 32, "#A6D7FF", anchor="e")
 
        # Cart Data
        items = [("1. Spiderman 2", "1", "$60.00"), ("2. Phasmophobia", "1", "$10.00")]
        for i, (name, qty, price) in enumerate(items):
            y = 360 + (i * 70)
            self.text(200, y, name, 28, "#224766", anchor="w")
            self.text(W/2, y, qty, 28, "#224766")
            self.text(W-200, y, price, 28, "#224766", anchor="e")
 
        self.text(W/2 + 100, 520, "TOTAL", 38, "#A6D7FF", bold=True)
        self.text(W-200, 520, "$70.00", 34, "#224766", anchor="e")
 
        self.draw_grad_button(W/2 - 280, H - 180, W/2 + 280, H - 90, "#eef37a", "#d4d95b", "Proceed to Checkout")
 
if __name__ == "__main__":
    root = base_window("Your Cart")
    YourCart(root).canvas.pack(fill="both", expand=True)
    root.mainloop()