from core.menu import Menu 
from core.menu_item import MenuItem

from screens.substitution import SubstitutionCipherScreen


class ClassicalCryptographyScreen:

    def __init__(self):
        self.menu = Menu(
            "Classical Cryptography",
            [
                MenuItem("Substitution Cipher", target = SubstitutionCipherScreen),
                MenuItem("Double Transposition")
            ]
        )