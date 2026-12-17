const { PermissionError, ValueError } = require("./errors");

// rounds to cents, like Python's round(x, 2)
const round2 = (x) => Math.round(x * 100) / 100;

class Cart {
  constructor(catalog, owner = null) {
    this.catalog = catalog;
    this.owner = owner;
    this.items = [];
    this.discount = 0.0;
  }

  add(item) {
    this.items.push(this.catalog.price(item));
  }

  remove(item) {
    // fails with ValueError if the item is not in the cart
    const i = this.items.indexOf(this.catalog.price(item));
    if (i < 0) throw new ValueError("the item is not in the cart");
    this.items.splice(i, 1);
  }

  applyCoupon(code, accounts) {
    if (this.owner === null || !accounts.isLoggedIn(this.owner)) {
      throw new PermissionError("coupons need a logged in customer");
    }
    if (code !== "SAVE10") throw new ValueError("unknown coupon " + code);
    this.discount = 0.1;
  }

  total() {
    return round2(this.items.reduce((a, b) => a + b, 0) * (1 - this.discount));
  }
}

module.exports = { Cart, round2 };
