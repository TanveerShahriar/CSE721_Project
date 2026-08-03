from blessed import Terminal

from core.analysis import format_frequency_analysis
from core.transposition import double_transposition_decrypt, double_transposition_encrypt


class DoubleTranspositionCipherScreen:

    def __init__(self):
        self.term = Terminal()
        self.plaintext = ""
        self.first_key = ""
        self.second_key = ""
        self.result = ""
        self.focus = 0
        self.status = "Enter plaintext and two permutation keys, then encrypt or decrypt."

    def draw(self):
        print(self.term.clear)
        print(self.term.bold("Double Transposition"))
        print()
        print("Up/Down = move   Tab = next field   Backspace = delete   Esc = back")
        print()
        print(self._field_text(0, "Input 1: Plaintext / Ciphertext", self.plaintext))
        print(self._field_text(1, "Input 2: First permutation key", self.first_key))
        print(self._field_text(2, "Input 3: Second permutation key", self.second_key))
        print()
        print(self._button_text(3, "Encrypt") + "   " + self._button_text(4, "Decrypt"))
        print()
        print("Output:")
        print(self.result or "")
        print()
        print("Frequency Analysis:")
        for line in format_frequency_analysis(self.plaintext):
            print(line)
        print()
        print(self.status)

    def handle_key(self, key):
        if key.name == "KEY_TAB":
            self.focus = (self.focus + 1) % 5
            return

        if key.name == "KEY_UP":
            self.focus = (self.focus - 1) % 5
            return

        if key.name == "KEY_DOWN":
            self.focus = (self.focus + 1) % 5
            return

        if self.focus in {0, 1, 2}:
            self._handle_text_input(key)
        elif self.focus in {3, 4}:
            self._handle_action_input(key)

    def _handle_text_input(self, key):
        target = ["plaintext", "first_key", "second_key"][self.focus]

        if key.name in {"KEY_BACKSPACE", "KEY_DELETE"}:
            current_value = getattr(self, target)
            setattr(self, target, current_value[:-1])
        elif key.name in {"KEY_ENTER", "KEY_RETURN"} or key == "\n":
            self.focus = (self.focus + 1) % 5
        else:
            character = str(key)
            if len(character) == 1 and character.isprintable():
                current_value = getattr(self, target)
                setattr(self, target, current_value + character)

    def _handle_action_input(self, key):
        if key.name == "KEY_LEFT":
            self.focus = 3
        elif key.name == "KEY_RIGHT":
            self.focus = 4
        elif key.name in {"KEY_ENTER", "KEY_RETURN"} or key == "\n":
            if self.focus == 3:
                self._encrypt()
            else:
                self._decrypt()

    def _encrypt(self):
        if not self.first_key or not self.second_key:
            self.status = "Both permutation keys are required."
            return

        self.result = double_transposition_encrypt(self.plaintext, self.first_key, self.second_key)
        self.status = "Text encrypted successfully."

    def _decrypt(self):
        if not self.first_key or not self.second_key:
            self.status = "Both permutation keys are required."
            return

        self.result = double_transposition_decrypt(self.plaintext, self.first_key, self.second_key)
        self.status = "Text decrypted successfully."

    def _field_text(self, index, label, value):
        content = value or ""
        field = f"{label}: {content}"
        if self.focus == index:
            return self.term.reverse(field)
        return field

    def _button_text(self, index, label):
        if self.focus == index:
            return self.term.reverse(f"[{label}]")
        return f"[{label}]"