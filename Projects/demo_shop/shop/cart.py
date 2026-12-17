class Cart:
    def __init__(self, catalog, owner=None):
        self.catalog = catalog
        self.owner = owner
        self.items = []
        self.discount = 0.0

    def add(self, item):
        self.items.append(self.catalog.price(item))

    def remove(self, item):
        # fails with ValueError if the item is not in the cart
        self.items.remove(self.catalog.price(item))

    def apply_coupon(self, code, accounts):
        if self.owner is None or not accounts.is_logged_in(self.owner):
            raise PermissionError("coupons need a logged in customer")
        if code != "SAVE10":
            raise ValueError("unknown coupon " + code)
        self.discount = 0.10

    def total(self):
        return round(sum(self.items) * (1 - self.discount), 2)
