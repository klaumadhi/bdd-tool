// The same errors as the Python shop, so that a crash in JavaScript looks like the crash in Python.
// None of them is an AssertionError: for bdd-tool.py they mean "the step crashed", not "a check failed".
class ShopError extends Error {
  constructor(message) {
    super(message);
    this.name = this.constructor.name;
  }
}
class AttributeError extends ShopError {}   // Python: context.cart does not exist
class KeyError extends ShopError {}         // Python: a dict has no such key
class ValueError extends ShopError {}       // Python: list.remove of an item that is not there
class PermissionError extends ShopError {}  // the shop: a coupon without a logged in customer

module.exports = { AttributeError, KeyError, ValueError, PermissionError };
