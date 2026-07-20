from core.menu import Menu 
from core.menu_item import MenuItem


class PublicKeyCryptographyScreen:

    def __init__(self):
        self.menu = Menu(
            "Public Key Cryptography",
            [
                MenuItem("RSA"),
                MenuItem("ECC")
            ]
        )