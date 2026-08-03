from string import ascii_lowercase

from blessed import Terminal

from core.analysis import format_frequency_analysis


class SubstitutionCipherScreen:

    def __init__(self):
        self.term = Terminal()
        self.letters = list(ascii_lowercase)
        self.values = [""] * 26
        self.focus = 0
        self.text = ""
        self.result = ""
        self.status = "Fill all 26 substitution values, type text, then choose Encrypt or Decrypt."

    def draw(self):
        print(self.term.clear)
        print(self.term.bold("Substitution Cipher"))
        print()
        print("Tab = next field   Arrows = move   Backspace = clear field   Esc = back")
        print()
        for row in range(13):
            left_index = row
            right_index = row + 13
            left_text = self._format_mapping(left_index)
            right_text = self._format_mapping(right_index)
            print(f"{left_text:<18} {right_text}")
        print()
        print("Text to process:")
        if self.focus == 26:
            print(self.term.reverse(self.text or ""))
        else:
            print(self.text or "")
        print()
        print(self._button_text(27, "Encrypt") + "   " + self._button_text(28, "Decrypt"))
        print()
        print("Result:")
        print(self.result or "")
        print()
        print("Frequency Analysis:")
        for line in format_frequency_analysis(self.text):
            print(line)
        print()
        print(self.status)

    def handle_key(self, key):
        if key.name == "KEY_TAB":
            self.focus = (self.focus + 1) % 29
            return

        if key.name == "KEY_UP":
            self._move_focus_up()
            return

        if key.name == "KEY_DOWN":
            self._move_focus_down()
            return

        if self.focus < 26:
            if key.name == "KEY_LEFT":
                self._move_focus_left()
            elif key.name == "KEY_RIGHT":
                self._move_focus_right()
            elif key.name in {"KEY_BACKSPACE", "KEY_DELETE"}:
                self.values[self.focus] = ""
            else:
                char = str(key)
                if len(char) == 1 and char.isprintable():
                    self.values[self.focus] = char
                    if self.focus < 25:
                        self.focus += 1
        elif self.focus == 26:
            if key.name in {"KEY_BACKSPACE", "KEY_DELETE"}:
                self.text = self.text[:-1]
            elif key.name in {"KEY_ENTER", "KEY_RETURN"} or key == "\n":
                self._process("encrypt")
            else:
                char = str(key)
                if len(char) == 1 and char.isprintable():
                    self.text += char
        else:
            if key.name == "KEY_LEFT":
                if self.focus == 28:
                    self.focus = 27
            elif key.name == "KEY_RIGHT":
                if self.focus == 27:
                    self.focus = 28
            elif key.name in {"KEY_ENTER", "KEY_RETURN"} or key == "\n":
                self._process("encrypt" if self.focus == 27 else "decrypt")

    def _format_mapping(self, index):
        value = self.values[index] if self.values[index] else "_"
        field = f"{self.letters[index]} = [{value}]"
        if self.focus == index:
            return self.term.reverse(field)
        return field

    def _button_text(self, index, label):
        if self.focus == index:
            return self.term.reverse(f"[{label}]")
        return f"[{label}]"

    def _move_focus_left(self):
        if self.focus < 13:
            self.focus = self.focus + 13
        elif self.focus < 26:
            self.focus -= 13

    def _move_focus_right(self):
        if self.focus < 13:
            self.focus += 13
        elif self.focus < 26:
            self.focus -= 13

    def _move_focus_up(self):
        if self.focus > 0:
            self.focus -= 1
        else:
            self.focus = 28

    def _move_focus_down(self):
        if self.focus < 28:
            self.focus += 1
        else:
            self.focus = 0

    def _build_mapping(self):
        return {letter: value for letter, value in zip(self.letters, self.values) if value}

    def _process(self, mode):
        mapping = self._build_mapping()
        if len(mapping) < 26:
            self.status = "Fill all 26 substitution values before processing."
            return

        reverse = {}
        duplicates = []
        for letter, value in mapping.items():
            value_key = value.casefold()
            if value_key in reverse:
                duplicates.append(value)
            else:
                reverse[value_key] = letter

        if duplicates:
            self.status = "Duplicate substitution values are not allowed."
            return

        table = mapping if mode == "encrypt" else reverse
        output = []

        for char in self.text:
            lower_char = char.lower()
            if mode == "encrypt" and lower_char in table:
                mapped = table[lower_char]
                output.append(mapped.upper() if char.isupper() and mapped.isalpha() else mapped)
            elif mode == "decrypt" and char.casefold() in table:
                mapped = table[char.casefold()]
                output.append(mapped.upper() if char.isupper() else mapped)
            else:
                output.append(char)

        self.result = "".join(output)
        self.status = f"Text {mode}ed successfully."