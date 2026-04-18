from auth_image_screen import AuthImageScreen
from utils import base_window


class CustomerRegisterScreen(AuthImageScreen):
    IMAGE_NAME = "Customer_Register.png"
    INLINE_FIELDS = {"first_name", "last_name", "email", "phone", "password"}
    INPUT_SPECS = {
        "first_name": {"region": (529, 280, 847, 314), "title": "Enter First Name", "pad_y": 0},
        "last_name": {"region": (529, 352, 847, 386), "title": "Enter Last Name", "pad_y": -11, "caret_pad_y": -11},
        "email": {"region": (529, 410, 847, 444), "title": "Enter Email", "pad_y": -13, "caret_pad_y": -13},
        "phone": {"region": (529, 474, 847, 508), "title": "Enter Phone Number", "pad_y": -22, "caret_pad_y": -22, "allowed_chars": "0123456789+-"},
        "password": {"region": (529, 504, 847, 538), "title": "Enter Password", "mask": True, "pad_y": 2, "caret_pad_y": 2},
    }
    ACTION_REGION = (530, 558, 845, 616)
    FOOTER_REGION = (530, 627, 846, 660)

    def __init__(self, root, navigate_to_login=None, navigate_to_home=None):
        super().__init__(root, primary_action=navigate_to_home, secondary_action=navigate_to_login)

if __name__ == '__main__':
    root = base_window('Calico Customer Register')
    screen = CustomerRegisterScreen(root)
    screen.canvas.pack(fill='both', expand=True)
    root.mainloop()

