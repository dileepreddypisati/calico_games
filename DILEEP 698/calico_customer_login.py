from auth_image_screen import AuthImageScreen
from utils import base_window


class CustomerLoginScreen(AuthImageScreen):
    IMAGE_NAME = "Login_window.png"
    INLINE_FIELDS = {"email", "password"}
    INPUT_SPECS = {
        "email": {"region": (522, 281, 821, 315), "title": "Enter Email"},
        "password": {"region": (523, 389, 821, 423), "title": "Enter Password", "mask": True},
    }
    ACTION_REGION = (523, 527, 824, 577)
    FOOTER_REGION = (512, 583, 833, 626)

    def __init__(self, root, navigate_to_register=None, navigate_to_home=None):
        super().__init__(root, primary_action=navigate_to_home, secondary_action=navigate_to_register)

if __name__ == '__main__':
    root = base_window('Calico Customer Login')
    screen = CustomerLoginScreen(root)
    screen.canvas.pack(fill='both', expand=True)
    root.mainloop()

