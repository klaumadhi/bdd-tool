class Store:
    def __init__(self):
        self.is_open = False
        self.opened_count = 0

    def open_for_business(self):
        # nothing in the scenarios reads these two values, but only the step "the shop is open" runs these lines
        self.is_open = True
        self.opened_count += 1
