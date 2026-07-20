class Navigator:
    
    def __init__(self, home_screen):
        self.stack = [home_screen]

    @property
    def current_screen(self):
        return self.stack[-1]
    
    def push(self, screen):
        return self.stack.append(screen)
    
    def pop(self):
        if len(self.stack) > 1:
            self.stack.pop()