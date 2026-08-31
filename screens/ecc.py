from blessed import Terminal

from core.ecc import EllipticCurve, Point, generate_keypair, ecdh_exchange


class ECCCryptographyScreen:

    FIELD_NAMES = ["p", "a", "b", "Gx", "Gy", "n", "ecdh_a", "ecdh_b"]
    FIELD_LABELS = [
        "Domain param p (prime)",
        "Domain param a",
        "Domain param b",
        "Generator Gx",
        "Generator Gy",
        "Order n",
        "ECDH private key a",
        "ECDH private key b",
    ]

    # Default: small curve y^2 = x^3 + x + 1 over F_23, G=(0,1), order 28
    DEFAULTS = ["23", "1", "1", "0", "1", "28", "", ""]

    def __init__(self):
        self.term = Terminal()
        self.fields = list(self.DEFAULTS)
        self.focus = 0
        self.points_output = []
        self.keygen_output = ""
        self.ecdh_output = ""
        self.status = "Fill domain parameters, then choose an action."

    def draw(self):
        print(self.term.clear)
        print(self.term.bold("Elliptic Curve Cryptography (ECC)"))
        print()
        print("Tab/Up/Down = move   Backspace = delete   Esc = back")
        print()

        # Domain parameter fields (focus 0-5)
        print(self.term.bold("Domain Parameters:"))
        for i in range(6):
            print(self._field_text(i, self.FIELD_LABELS[i], self.fields[i]))
        print()

        # Buttons: List All Points (focus 6), Generate Keys (focus 7)
        print(
            self._button_text(6, "List All Points") + "   "
            + self._button_text(7, "Generate Keys")
        )
        print()

        # Points output
        if self.points_output:
            print(self.term.bold(f"All Points on Curve ({len(self.points_output)} total):"))
            line = ""
            for pt in self.points_output:
                entry = str(pt)
                if len(line) + len(entry) + 4 > self.term.width:
                    print(line)
                    line = ""
                if line:
                    line += ",  "
                line += entry
            if line:
                print(line)
            print()

        # Key generation output
        if self.keygen_output:
            print(self.term.bold("Key Generation:"))
            print(self.keygen_output)
            print()

        # ECDH section (focus 8-9 for fields, focus 10 for button)
        print(self.term.bold("Elliptic Curve Diffie-Hellman Key Exchange:"))
        print(self._field_text(8, self.FIELD_LABELS[6], self.fields[6]))
        print(self._field_text(9, self.FIELD_LABELS[7], self.fields[7]))
        print()
        print(self._button_text(10, "Compute Shared Key"))
        print()

        if self.ecdh_output:
            print(self.term.bold("ECDH Result:"))
            print(self.ecdh_output)
            print()

        print(self.status)

    def handle_key(self, key):
        if key.name == "KEY_TAB":
            self.focus = (self.focus + 1) % 11
            return

        if key.name == "KEY_UP":
            self.focus = (self.focus - 1) % 11
            return

        if key.name == "KEY_DOWN":
            self.focus = (self.focus + 1) % 11
            return

        # Mapping of focus index to field index:
        # Focus 0..5 -> fields[0..5]
        # Focus 8..9 -> fields[6..7]
        focus_to_field = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 8: 6, 9: 7}

        if self.focus in focus_to_field:
            self._handle_text_input(key, focus_to_field[self.focus])
        else:
            self._handle_action(key)

    def _handle_text_input(self, key, field_index):
        if key.name in {"KEY_BACKSPACE", "KEY_DELETE"}:
            self.fields[field_index] = self.fields[field_index][:-1]
        elif key.name in {"KEY_ENTER", "KEY_RETURN"} or key == "\n":
            self.focus = (self.focus + 1) % 11
        else:
            character = str(key)
            if len(character) == 1 and character.isprintable():
                self.fields[field_index] += character

    def _handle_action(self, key):
        if key.name == "KEY_LEFT":
            if self.focus == 7:
                self.focus = 6
        elif key.name == "KEY_RIGHT":
            if self.focus == 6:
                self.focus = 7
        elif key.name in {"KEY_ENTER", "KEY_RETURN"} or key == "\n":
            if self.focus == 6:
                self._list_all_points()
            elif self.focus == 7:
                self._generate_keys()
            elif self.focus == 10:
                self._ecdh()

    def _build_curve(self, require_generator=True):
        try:
            p = int(self.fields[0])
            a = int(self.fields[1])
            b = int(self.fields[2])

            if not require_generator:
                return EllipticCurve(p, a, b)

            gx = int(self.fields[3])
            gy = int(self.fields[4])
            n = int(self.fields[5])
            G = Point(gx, gy)
            curve = EllipticCurve(p, a, b, G, n)

            if not curve.is_on_curve(G):
                self.status = f"Generator point G=({gx},{gy}) is not on the curve y^2 = x^3 + {a}x + {b} (mod {p})."
                return None

            return curve
        except ValueError as error:
            self.status = f"Invalid parameters: {error}"
            return None

    def _list_all_points(self):
        curve = self._build_curve(require_generator=False)
        if curve is None:
            return

        try:
            if curve.p > 500:
                self.status = "p is too large to enumerate all points. Use p <= 500."
                return

            self.points_output = curve.list_all_points()
            self.fields[5] = str(len(self.points_output))
            self.status = f"Found {len(self.points_output)} points on the curve (including point at infinity). Updated Order n to {len(self.points_output)}."
        except Exception as error:
            self.status = f"Error: {error}"

    def _generate_keys(self):
        curve = self._build_curve(require_generator=True)
        if curve is None:
            return

        try:
            kp = generate_keypair(curve)
            self.keygen_output = str(kp)
            self.status = "ECC key pair generated successfully."
        except Exception as error:
            self.status = f"Key generation failed: {error}"

    def _ecdh(self):
        curve = self._build_curve(require_generator=True)
        if curve is None:
            return

        try:
            a = int(self.fields[6])
            b = int(self.fields[7])
        except ValueError:
            self.status = "Enter valid integer private keys a and b for ECDH."
            return

        try:
            result = ecdh_exchange(curve, a, b)
            self.ecdh_output = str(result)
            self.status = "ECDH key exchange completed successfully."
        except Exception as error:
            self.status = f"ECDH failed: {error}"

    def _field_text(self, focus_index, label, value):
        content = value or ""
        field_str = f"{label}: {content}"
        if self.focus == focus_index:
            return self.term.reverse(field_str)
        return field_str

    def _button_text(self, focus_index, label):
        button = f"[{label}]"
        if self.focus == focus_index:
            return self.term.reverse(button)
        return button
