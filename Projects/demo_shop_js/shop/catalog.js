const { KeyError } = require("./errors");

class Catalog {
  constructor(prices) {
    this.prices = { ...prices };
  }

  price(item) {
    if (!(item in this.prices)) throw new KeyError(item);
    return this.prices[item];
  }
}

module.exports = { Catalog };
