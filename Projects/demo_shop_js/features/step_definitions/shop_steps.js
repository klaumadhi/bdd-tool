// The steps of the demo shop for Cucumber.js. Every step does exactly what the step with the same text does in
// Projects/demo_shop/features/steps/shop_steps.py (Behave), so bdd-tool.py must give the same answers for both shops.
//
// Two rules make the crashes the same as in Python:
//   need(this, "cart")  reading a value a hidden step should have made crashes (Python: AttributeError on context.cart)
//   assert.ok(...)      only the checks (Then steps) use assert: an AssertionError means "a check failed"
// Cucumber.js does not care about Given/When/Then when it looks for a step: "And Ann is logged in" finds the
// Given below. A new World (this) is made for every scenario, like Behave's context.
const assert = require("node:assert");
const { Before, Given, When, Then } = require("@cucumber/cucumber");
const { Accounts } = require("../../shop/accounts");
const { Cart, round2 } = require("../../shop/cart");
const { Catalog } = require("../../shop/catalog");
const { AttributeError, PermissionError, ValueError } = require("../../shop/errors");
const { Order } = require("../../shop/orders");
const pageCache = require("../../shop/page_cache");
const { Store } = require("../../shop/store");

function need(world, key) {
  if (world[key] === undefined) throw new AttributeError(`'Context' object has no attribute '${key}'`);
  return world[key];
}

const PRICE = "(\\d+(?:\\.\\d+)?)";

Given(new RegExp(`^the shop sells "([^"]*)" for ${PRICE} and "([^"]*)" for ${PRICE}$`), function (a, pa, b, pb) {
  this.catalog = new Catalog({ [a]: parseFloat(pa), [b]: parseFloat(pb) });   // every cart needs the catalog -> needed
});

Given("the shop is open", function () {
  this.store = new Store();
  this.store.openForBusiness();                     // nobody reads it, except the check "the shop is open for business"
});

Given("the customer database is loaded", function () {
  this.accounts = new Accounts();                   // needed by every scenario with a customer, not by guests
});

Given(/^a registered customer "([^"]*)"$/, function (name) {
  need(this, "accounts").register(name);            // crashes if the database step is missing
});

Given(/^(.+) is logged in$/, function (name) {
  need(this, "accounts").login(name);               // repeating this step does no harm
});

Given(/^(.+) has an empty cart$/, function (name) {
  this.cart = new Cart(need(this, "catalog"), name);   // "adds" creates the same cart when it is missing
});

When(/^(.+) adds "([^"]*)" to the cart$/, function (name, item) {
  if (this.cart === undefined) this.cart = new Cart(need(this, "catalog"), name);
  this.cart.add(item);
});

When(/^a guest puts "([^"]*)" in the cart$/, function (item) {
  this.cart = new Cart(need(this, "catalog"));
  this.cart.add(item);
});

When(/^(.+) applies the coupon "([^"]*)"$/, function (name, code) {
  need(this, "cart").applyCoupon(code, need(this, "accounts"));   // needs a logged in customer
});

Then(new RegExp(`^the cart total is ${PRICE}$`), function (total) {
  const t = need(this, "cart").total();
  assert.ok(t === parseFloat(total), `the total is ${t.toFixed(2)}`);
});

Given("the cache is warmed up", function () {
  pageCache.warmUp();
});

When("a visitor opens the start page", function () {
  this.servedFromCache = pageCache.isWarm();
});

Then("the visitor sees the start page", function () {
  assert.ok(true);                                  // an empty check: it checks nothing
});

Then("the page is served from the cache", function () {
  assert.ok(need(this, "servedFromCache"), "the page was not served from the cache");
});

// ---- steps of the extended shop: delivery.feature, shop_info.feature, coupon_codes.feature ----

Given(new RegExp(`^the delivery fee is ${PRICE}$`), function (fee) {
  this.deliveryFee = parseFloat(fee);               // a later step with the same text overwrites it
});

When(/^(.+) looks at the product page of "([^"]*)"$/, function (name, item) {
  need(this, "catalog").price(item);                // runs shop code, but no check looks at it
});

When(/^(.+) removes "([^"]*)" from the cart$/, function (name, item) {
  need(this, "cart").remove(item);                  // ValueError if the item was never added
});

Then(new RegExp(`^the order total is ${PRICE}$`), function (total) {
  const order = round2(need(this, "cart").total() + need(this, "deliveryFee"));
  assert.ok(order === parseFloat(total), `the order total is ${order.toFixed(2)}`);
});

Then(/^the number of items in the cart is (\d+)$/, function (count) {
  const n = need(this, "cart").items.length;
  assert.ok(n === parseInt(count, 10), `the cart has ${n} items`);
});

Then("the cart has no discount", function () {
  assert.ok(need(this, "cart").discount === 0, "the cart has a discount");
});

Given("the shop sells these items:", function (dataTable) {
  const prices = Object.fromEntries(dataTable.hashes().map((row) => [row.item, parseFloat(row.price)]));
  this.catalog = new Catalog(prices);               // a data table -> needed
});

Given("the opening hours are:", function (dataTable) {
  this.openingHours = dataTable.hashes().map((row) => [row.day, row.open]);   // a data table that nobody reads
});

Given("the welcome text is:", function (docString) {
  this.welcome = docString;                         // a doc string that nobody reads
});

When(/^(.+) writes a review:$/, function (name, docString) {
  this.reviews = (this.reviews || []).concat([docString]);   // a doc string that a check reads
});

Then(/^the shop has (\d+) review$/, function (count) {
  assert.ok((this.reviews || []).length === parseInt(count, 10), "the shop has no review");
});

Then("the shop is open for business", function () {
  assert.ok(need(this, "store").isOpen, "the shop is closed");   // this check makes "the shop is open" needed
});

When(/^(.+) uses the coupon "([^"]*)"$/, function (name, code) {
  if (code !== "none") {                            // "none": no coupon, so no login is needed for this row
    need(this, "cart").applyCoupon(code, need(this, "accounts"));
  }
});

// ---- steps of more_kinds.feature: five kinds of redundant steps the shop did not have yet ----

// only the scenarios tagged @accounts_hook (Behave: features/environment.py); there "the customer database is
// loaded" does again what this hook already did
Before({ tags: "@accounts_hook" }, function () {
  this.accounts = new Accounts();
});

Given(/^(.+) signs in$/, function (name) {
  need(this, "accounts").login(name);               // other words for "... is logged in", the same effect
});

Given("the shop has a logo", function () {
  // the step does nothing at all
});

When(/^(.+) removes (\d+) "([^"]*)" from the cart$/, function (name, count, item) {
  for (let i = 0; i < parseInt(count, 10); i++) {
    need(this, "cart").remove(item);               // ValueError if fewer than count of them are in the cart
  }
});

When(/^(.+) places the order$/, function (name) {
  this.order = new Order(this.cart);                // ValueError without a cart; confirmed 0.3 s later
});

When(/^(.+) waits (\d+) second$/, async function (name, seconds) {
  await new Promise((resolve) => setTimeout(resolve, parseInt(seconds, 10) * 1000));   // without it the check is too early
});

Then("the order is confirmed", function () {
  assert.ok(need(this, "order").confirmed, "the order is not confirmed yet");
});

// ---- steps of weak_checks.feature: checks seen in real projects that make steps look redundant.
// The scenarios also use "the shop is open for business" and "the cart total is" as Given/When steps (a check
// written as a Given or When step); those steps are above and are not changed.

When(/^(.+) tries the coupon "([^"]*)"$/, function (name, code) {
  try {                                             // a refused coupon is kept for the check, it is not a crash
    need(this, "cart").applyCoupon(code, this.accounts);   // a guest needs no customer database
  } catch (error) {
    if (!(error instanceof PermissionError || error instanceof ValueError)) throw error;
    this.couponError = error;
  }
});

Then("the coupon is refused", function () {
  // accepts ANY refusal: "not logged in" also passes, although the scenario is about an unknown coupon
  assert.ok(this.couponError !== undefined, "the coupon was not refused");
});
