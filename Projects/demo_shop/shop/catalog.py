class Catalog:
    def __init__(self, prices):
        self.prices = dict(prices)

    def price(self, item):
        return self.prices[item]
