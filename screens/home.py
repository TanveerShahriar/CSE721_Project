from core.menu import Menu
from core.menu_item import MenuItem

from screens.classical import ClassicalCryptographyScreen
from screens.public import PublicKeyCryptographyScreen
from screens.symmetric import SymmetricKeyCryptographyScreen


class HomeScreen:

    def __init__(self):
        self.menu = Menu(
            "Home Page",
            [
                MenuItem("Classical Cryptography", target = ClassicalCryptographyScreen),
                MenuItem("Public Key Cryptography", target = PublicKeyCryptographyScreen),
                MenuItem("Symmetric Key Cryptography", target = SymmetricKeyCryptographyScreen)
            ]
        )