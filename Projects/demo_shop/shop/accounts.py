class Accounts:
    def __init__(self):
        self.users = {}

    def register(self, name):
        self.users[name] = {"logged_in": False}

    def login(self, name):
        if name not in self.users:
            raise KeyError("unknown customer " + name)
        self.users[name]["logged_in"] = True

    def is_logged_in(self, name):
        return self.users.get(name, {}).get("logged_in", False)
