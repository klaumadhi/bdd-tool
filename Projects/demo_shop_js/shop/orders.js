const { ValueError } = require("./errors");

// An order that the shop confirms a moment later, in the background (like a payment service that answers later).
// The same as shop/orders.py of the Behave demo shop.
const CONFIRM_AFTER_MS = 300;   // the scenario waits 1 second, so the confirmation is there in time

class Order {
  constructor(cart) {
    if (cart === undefined || cart === null || cart.items.length === 0) {
      throw new ValueError("an order needs a cart with items");
    }
    this.total = cart.total();
    this.confirmed = false;
    setTimeout(() => { this.confirmed = true; }, CONFIRM_AFTER_MS).unref();   // unref: Node does not wait for it at the end
  }
}

module.exports = { Order };
