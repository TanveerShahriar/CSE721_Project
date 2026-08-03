from blessed import Terminal

from core.des import DESCipher


class DESCryptographyScreen:

    def __init__(self):
        self.term = Terminal()
        self.des = DESCipher()
        self.input_text = ""
        self.output_text = ""
        self.mode = "encrypt"
        self.status = "Select Encrypt or Decrypt, enter text, then press Enter on the selected action."
        self.focus = 0

    def draw(self):
        print(self.term.clear)
        print(self.term.bold("DES"))
        print()
        print("Tab/Up/Down = move   Backspace = delete   Esc = back")
        print()
        input_label = "Input 1: Plaintext" if self.mode == "encrypt" else "Input 1: Ciphertext Hex"
        print(self._field_text(0, input_label, self.input_text))
        print()
        print(self._button_text(1, "Encrypt"), self._button_text(2, "Decrypt"), self._button_text(3, "Regenerate Key"))
        print()
        output_label = "Output (Encryption):" if self.mode == "encrypt" else "Output (Decryption):"
        print(f"{output_label} {self.output_text}")
        print(f"Output (Key): {self.des.key_hex}")
        print()
        print("All Round Keys:")
        for round_key in self.des.round_keys_hex:
            print(round_key)
        print()
        print(self.status)

    def handle_key(self, key):
        if key.name == "KEY_TAB":
            self.focus = (self.focus + 1) % 4
            return

        if key.name == "KEY_UP":
            self.focus = (self.focus - 1) % 4
            return

        if key.name == "KEY_DOWN":
            self.focus = (self.focus + 1) % 4
            return

        if self.focus == 0:
            self._handle_input_field(key)
        else:
            self._handle_action(key)

    def _handle_input_field(self, key):
        if key.name in {"KEY_BACKSPACE", "KEY_DELETE"}:
            self.input_text = self.input_text[:-1]
        elif key.name in {"KEY_ENTER", "KEY_RETURN"} or key == "\n":
            self.focus = 1
        else:
            character = str(key)
            if len(character) == 1 and character.isprintable():
                self.input_text += character

    def _handle_action(self, key):
        if key.name == "KEY_LEFT":
            if self.focus == 2:
                self.focus = 1
            elif self.focus == 3:
                self.focus = 2
        elif key.name == "KEY_RIGHT":
            if self.focus == 1:
                self.focus = 2
            elif self.focus == 2:
                self.focus = 3
        elif key.name in {"KEY_ENTER", "KEY_RETURN"} or key == "\n":
            if self.focus == 1:
                self.mode = "encrypt"
                self._encrypt()
            elif self.focus == 2:
                self.mode = "decrypt"
                self._decrypt()
            else:
                self.des.regenerate_key()
                self.output_text = ""
                self.status = "DES key regenerated successfully."

    def _encrypt(self):
        try:
            result = self.des.encrypt_bytes(self.input_text.encode("utf-8"))
            self.output_text = result.ciphertext_hex
            self.status = "Text encrypted successfully."
        except Exception as error:
            self.status = f"Encryption failed: {error}"

    def _decrypt(self):
        try:
            result = self.des.decrypt_bytes(bytes.fromhex("".join(self.input_text.split())))
            self.output_text = result.plaintext
            self.status = "Text decrypted successfully."
        except Exception as error:
            self.status = f"Decryption failed: {error}"

    def _field_text(self, index, label, value):
        content = value or ""
        field = f"{label}: {content}"
        if self.focus == index:
            return self.term.reverse(field)
        return field

    def _button_text(self, index, label):
        button = f"[{label}]"
        if self.focus == index:
            return self.term.reverse(button)
        return button