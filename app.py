from blessed import Terminal

from core.navigator import Navigator

from screens.home import HomeScreen


class App:

    def __init__(self):
        self.term = Terminal()
        self.navigator = Navigator(HomeScreen())

    def run(self):
        with self.term.cbreak(), self.term.hidden_cursor():

            while True:
                screen = self.navigator.current_screen

                screen.menu.draw()

                key = self.term.inkey()

                if key.name == "KEY_UP":
                    screen.menu.move_up()
                elif key.name == "KEY_DOWN":
                    screen.menu.move_down()
                elif key.name == "KEY_ENTER" or key == "\n":
                    item = screen.menu.current_item()

                    if item.target:
                        next_screen = item.target()
                        self.navigator.push(next_screen)
                    elif item.callback:
                        item.callback()
                elif key.code == 361:
                    self.navigator.pop()
                elif key.lower() == "q":
                    break
                