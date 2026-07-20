from core.menu import Menu 
from core.menu_item import MenuItem


class SymmetricKeyCryptographyScreen:

    def __init__(self):
        self.menu = Menu(
            "Symmetric Key Cryptography",
            [
                MenuItem("DES"),
                MenuItem("AES")
            ]
        )