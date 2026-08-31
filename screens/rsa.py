from blessed import Terminal

from core.rsa import generate_keypair, encrypt, decrypt, factorization_attack


class RSACryptographyScreen:

    KEY_SIZES = [512, 1024]

    def __init__(self):
        self.term = Terminal()
        self.keypair = None
        self.input_text = ""
        self.ciphertext_int = None
        self.output_text = ""
        self.key_size_index = 0
        self.focus = 0
        self.status = "Generate keys first, then encrypt or decrypt."

    def draw(self):
        print(self.term.clear)
        print(self.term.bold("RSA"))
        print()
        print("Tab/Up/Down = move   Left/Right = change key size   Backspace = delete   Esc = back")
        print()
        print(self._field_text(0, "Input: Plaintext / Ciphertext Hex", self.input_text))
        key_size_label = f"Key Size: {self.KEY_SIZES[self.key_size_index]} bits"
        print(self._field_text(1, key_size_label, "← → to change"))
        print()
        print(
            self._button_text(2, "Generate Keys") + "   "
            + self._button_text(3, "Encrypt") + "   "
            + self._button_text(4, "Decrypt") + "   "
            + self._button_text(5, "Factorization Attack")
        )
        print()

        if self.keypair:
            print(f"Public Key:")
            print(f"  {self.keypair.public_key_display}")
            print(f"Private Key:")
            print(f"  {self.keypair.private_key_display}")
        else:
            print("Public Key: (not generated)")
            print("Private Key: (not generated)")

        print()
        print(f"Output: {self.output_text}")
        print()
        print(self.status)

    def handle_key(self, key):
        if key.name == "KEY_TAB":
            self.focus = (self.focus + 1) % 6
            return

        if key.name == "KEY_UP":
            self.focus = (self.focus - 1) % 6
            return

        if key.name == "KEY_DOWN":
            self.focus = (self.focus + 1) % 6
            return

        if self.focus == 0:
            self._handle_input_field(key)
        elif self.focus == 1:
            self._handle_key_size(key)
        else:
            self._handle_action(key)

    def _handle_input_field(self, key):
        if key.name in {"KEY_BACKSPACE", "KEY_DELETE"}:
            self.input_text = self.input_text[:-1]
        elif key.name in {"KEY_ENTER", "KEY_RETURN"} or key == "\n":
            self.focus = 2
        else:
            character = str(key)
            if len(character) == 1 and character.isprintable():
                self.input_text += character

    def _handle_key_size(self, key):
        if key.name == "KEY_LEFT":
            self.key_size_index = (self.key_size_index - 1) % len(self.KEY_SIZES)
        elif key.name == "KEY_RIGHT":
            self.key_size_index = (self.key_size_index + 1) % len(self.KEY_SIZES)
        elif key.name in {"KEY_ENTER", "KEY_RETURN"} or key == "\n":
            self.focus = 2

    def _handle_action(self, key):
        if key.name == "KEY_LEFT":
            if self.focus > 2:
                self.focus -= 1
        elif key.name == "KEY_RIGHT":
            if self.focus < 5:
                self.focus += 1
        elif key.name in {"KEY_ENTER", "KEY_RETURN"} or key == "\n":
            if self.focus == 2:
                self._generate_keys()
            elif self.focus == 3:
                self._encrypt()
            elif self.focus == 4:
                self._decrypt()
            elif self.focus == 5:
                self._factorization_attack()

    def _generate_keys(self):
        bits = self.KEY_SIZES[self.key_size_index]
        self.status = f"Generating {bits}-bit RSA keys... (please wait)"
        try:
            self.keypair = generate_keypair(bits)
            self.ciphertext_int = None
            self.output_text = ""
            self.status = f"{bits}-bit RSA keys generated successfully."
        except Exception as error:
            self.status = f"Key generation failed: {error}"

    def _encrypt(self):
        if not self.keypair:
            self.status = "Generate keys first."
            return

        if not self.input_text:
            self.status = "Enter plaintext to encrypt."
            return

        try:
            result = encrypt(self.input_text, self.keypair.e, self.keypair.n)
            self.ciphertext_int = result.ciphertext_int
            self.output_text = result.ciphertext_hex
            self.status = "Text encrypted successfully."
        except Exception as error:
            self.status = f"Encryption failed: {error}"

    def _decrypt(self):
        if not self.keypair:
            self.status = "Generate keys first."
            return

        try:
            if self.ciphertext_int is not None and not self.input_text:
                c = self.ciphertext_int
            else:
                hex_input = "".join(self.input_text.split())
                if hex_input.startswith("0x") or hex_input.startswith("0X"):
                    hex_input = hex_input[2:]
                c = int(hex_input, 16)

            result = decrypt(c, self.keypair.d, self.keypair.n)
            self.output_text = result.plaintext
            self.status = "Text decrypted successfully."
        except Exception as error:
            self.status = f"Decryption failed: {error}"

    def _factorization_attack(self):
        if not self.keypair:
            self.status = "Generate keys first."
            return

        self.status = "Running factorization attack... (may take a few seconds)"
        result = factorization_attack(self.keypair.n, timeout=10.0)
        self.output_text = result.message
        self.status = "Factorization attack complete." if result.success else "Factorization attack failed."

    def _field_text(self, index, label, value):
        content = value or ""
        field_str = f"{label}: {content}"
        if self.focus == index:
            return self.term.reverse(field_str)
        return field_str

    def _button_text(self, index, label):
        button = f"[{label}]"
        if self.focus == index:
            return self.term.reverse(button)
        return button
