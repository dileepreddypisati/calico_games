from auth_image_screen import AuthImageScreen
from calico_functions import login_user
import session
from utils import base_window


class CustomerLoginScreen(AuthImageScreen):
    IMAGE_NAME    = "Login_window.png"
    INLINE_FIELDS = {"email", "password"}
    INPUT_SPECS   = {
        "email":    {"region": (522, 281, 821, 315)},
        "password": {"region": (523, 389, 821, 423), "mask": True},
    }
    ACTION_REGION = (523, 527, 824, 577)
    FOOTER_REGION = (512, 583, 833, 626)
    ACTION_LABEL  = ""   # keep original image button — no overlay

    def __init__(self, root, navigate_to_register=None,
                 navigate_to_home=None, navigate_to_opening=None):

        def _handle_login():
            email    = self.get_field("email")
            password = self.get_field("password")
            ok, result = login_user(email, password)
            if ok:
                if result["role"] != "Customer":
                    self._show_error("This is an Admin account.\nPlease use Admin Login.")
                    return
                session.set_user(result)
                self.clear_all_fields()
                if navigate_to_home: navigate_to_home()
            else:
                self._show_error(result)

        super().__init__(root,
                         primary_action=_handle_login,
                         secondary_action=navigate_to_register,
                         back_action=navigate_to_opening)


if __name__ == "__main__":
    root = base_window("Calico Customer Login")
    screen = CustomerLoginScreen(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()