from pathlib import Path

from PIL import Image, ImageTk


HERE = Path(__file__).resolve().parent
CHECKOUT_IMAGE = HERE / "Checkout_page.png"


class CommonHeader:
    HEADER_HEIGHT = 142
    BASE_W = 1294

    def __init__(self, image_path=None):
        self.image_path = Path(image_path) if image_path else CHECKOUT_IMAGE
        self._header_photo = None
        self._source = None

    def _load_source(self):
        if self._source is None and self.image_path.exists():
            self._source = Image.open(self.image_path)
        return self._source

    def draw(self, canvas, width, height, callbacks=None):
        source = self._load_source()
        if source is None:
            canvas.create_rectangle(0, 0, width, height, fill="#c79d49", outline="")
            return []

        crop = source.crop((0, 0, source.width, self.HEADER_HEIGHT))
        resized = crop.resize((max(1, int(width)), max(1, int(height))), Image.LANCZOS)
        self._header_photo = ImageTk.PhotoImage(resized)
        canvas.create_image(0, 0, anchor="nw", image=self._header_photo)

        return self._bind_regions(canvas, width, height, callbacks or {})

    def _bind_regions(self, canvas, width, height, callbacks):
        sx = width / self.BASE_W
        sy = height / self.HEADER_HEIGHT
        regions = {
            "home": (28, 34, 252, 123),
            "browse": (278, 32, 637, 123),
            "book": (669, 29, 1004, 121),
            "cart": (1043, 24, 1131, 126),
            "wish": (1134, 23, 1212, 126),
            "account": (1212, 23, 1287, 126),
        }
        items = []
        for name, (x1, y1, x2, y2) in regions.items():
            hit = canvas.create_rectangle(
                x1 * sx, y1 * sy, x2 * sx, y2 * sy, outline="", fill=""
            )
            callback = callbacks.get(name)
            if callback:
                canvas.tag_bind(hit, "<Button-1>", lambda e, cb=callback: cb())
                canvas.tag_bind(hit, "<Enter>", lambda e: canvas.config(cursor="hand2"))
                canvas.tag_bind(hit, "<Leave>", lambda e: canvas.config(cursor=""))
            items.append(hit)
        return items
