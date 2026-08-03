from blessed import Terminal


class Menu:

    def __init__(self, title, items):
        self.term = Terminal()
        self.title = title
        self.items = items
        self.selected = 0
    
    def draw(self):
        print(self.term.clear)

        print(self.term.bold(self.title))
        print()

        for index, item in enumerate(self.items):
            if index == self.selected:
                print(self.term.reverse(f"> {item.title}"))
            else:
                print(f"  {item.title}")
        
        print()
        print("↑ ↓ = Move")
        print("Enter = Open")
        print("Esc = Back")
        print("CTRL + q = quit")
    
    def move_up(self):
        if self.selected > 0:
            self.selected -= 1

    def move_down(self):
        if self.selected < len(self.items) - 1:
            self.selected += 1
    
    def current_item(self):
        return self.items[self.selected]