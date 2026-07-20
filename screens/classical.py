from core.menu import Menu 
from core.menu_item import MenuItem


class ClassicalCryptographyScreen:

    def __init__(self):
        self.menu = Menu(
            "Classical Cryptography",
            [
                MenuItem("Substitution Cipher"),
                MenuItem("Double Transposition")
            ]
        )