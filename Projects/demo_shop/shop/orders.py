"""An order that the shop confirms a moment later, in the background (like a payment service that answers later)."""
import threading

CONFIRM_AFTER = 0.3     # seconds; the scenario waits 1 second, so the confirmation is there in time


class Order:
    def __init__(self, cart):
        if cart is None or not cart.items:
            raise ValueError("an order needs a cart with items")
        self.total = cart.total()
        self.confirmed = False
        timer = threading.Timer(CONFIRM_AFTER, self._confirm)
        timer.daemon = True
        timer.start()

    def _confirm(self):
        self.confirmed = True
