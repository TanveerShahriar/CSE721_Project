from core.menu import Menu 
from core.menu_item import MenuItem

from screens.aes import AESCryptographyScreen
from screens.des import DESCryptographyScreen


class SymmetricKeyCryptographyScreen:

    def __init__(self):
        self.menu = Menu(
            "Symmetric Key Cryptography",
            [
                MenuItem("DES", target = DESCryptographyScreen),
                MenuItem("AES", target = AESCryptographyScreen)
            ]
        )