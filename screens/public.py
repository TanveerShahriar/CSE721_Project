from core.menu import Menu 
from core.menu_item import MenuItem

from screens.ecc import ECCCryptographyScreen
from screens.rsa import RSACryptographyScreen


class PublicKeyCryptographyScreen:

    def __init__(self):
        self.menu = Menu(
            "Public Key Cryptography",
            [
                MenuItem("RSA", target=RSACryptographyScreen),
                MenuItem("ECC", target=ECCCryptographyScreen)
            ]
        )