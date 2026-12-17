# The steps of the demo shop for Cucumber-Ruby. Every step does exactly what the step with the same text does in
# Projects/demo_shop/features/steps/shop_steps.py (Behave), so bdd-tool.py must give the same answers for all shops.
#
# Two rules make the crashes the same as in Python (both are in features/support/env.rb):
#   need(:cart)       reading a value a hidden step should have made crashes (Python: AttributeError on context.cart)
#   check(ok, text)   only the checks (Then steps) use RSpec: a failed expectation means "a check failed"
# Cucumber-Ruby does not care about Given/When/Then when it looks for a step: "And Ann is logged in" finds the
# Given below.
PRICE = '(\d+(?:\.\d+)?)'

Given(/^the shop sells "([^"]*)" for #{PRICE} and "([^"]*)" for #{PRICE}$/) do |a, pa, b, pb|
  @catalog = Shop::Catalog.new(a => pa.to_f, b => pb.to_f)   # every cart needs the catalog -> needed
end

Given("the shop is open") do
  @store = Shop::Store.new
  @store.open_for_business                         # nobody reads it, except the check "the shop is open for business"
end

Given("the customer database is loaded") do
  @accounts = Shop::Accounts.new                   # needed by every scenario with a customer, not by guests
end

Given(/^a registered customer "([^"]*)"$/) do |name|
  need(:accounts).register(name)                   # crashes if the database step is missing
end

Given(/^(.+) is logged in$/) do |name|
  need(:accounts).login(name)                      # repeating this step does no harm
end

Given(/^(.+) has an empty cart$/) do |name|
  @cart = Shop::Cart.new(need(:catalog), name)     # "adds" creates the same cart when it is missing
end

When(/^(.+) adds "([^"]*)" to the cart$/) do |name, item|
  @cart = Shop::Cart.new(need(:catalog), name) if @cart.nil?
  @cart.add(item)
end

When(/^a guest puts "([^"]*)" in the cart$/) do |item|
  @cart = Shop::Cart.new(need(:catalog))
  @cart.add(item)
end

When(/^(.+) applies the coupon "([^"]*)"$/) do |_name, code|
  need(:cart).apply_coupon(code, need(:accounts))  # needs a logged in customer
end

Then(/^the cart total is #{PRICE}$/) do |total|
  t = need(:cart).total
  check(t == total.to_f, format("the total is %.2f", t))
end

Given("the cache is warmed up") do
  Shop::PageCache.warm_up
end

When("a visitor opens the start page") do
  @served_from_cache = Shop::PageCache.warm?
end

Then("the visitor sees the start page") do
  check(true, "")                                  # an empty check: it checks nothing
end

Then("the page is served from the cache") do
  check(need(:served_from_cache), "the page was not served from the cache")
end

# ---- steps of the extended shop: delivery.feature, shop_info.feature, coupon_codes.feature ----

Given(/^the delivery fee is #{PRICE}$/) do |fee|
  @delivery_fee = fee.to_f                         # a later step with the same text overwrites it
end

When(/^(.+) looks at the product page of "([^"]*)"$/) do |_name, item|
  need(:catalog).price(item)                       # runs shop code, but no check looks at it
end

When(/^(.+) removes "([^"]*)" from the cart$/) do |_name, item|
  need(:cart).remove(item)                         # ValueError if the item was never added
end

Then(/^the order total is #{PRICE}$/) do |total|
  order = Shop::Cart.round2(need(:cart).total + need(:delivery_fee))
  check(order == total.to_f, format("the order total is %.2f", order))
end

Then(/^the number of items in the cart is (\d+)$/) do |count|
  n = need(:cart).items.length
  check(n == count.to_i, "the cart has #{n} items")
end

Then("the cart has no discount") do
  check(need(:cart).discount == 0.0, "the cart has a discount")
end

Given("the shop sells these items:") do |table|
  @catalog = Shop::Catalog.new(table.hashes.to_h { |row| [row["item"], row["price"].to_f] })   # a data table -> needed
end

Given("the opening hours are:") do |table|
  @opening_hours = table.hashes.map { |row| [row["day"], row["open"]] }   # a data table that nobody reads
end

Given("the welcome text is:") do |doc_string|
  @welcome = doc_string                            # a doc string that nobody reads
end

When(/^(.+) writes a review:$/) do |_name, doc_string|
  @reviews = (@reviews || []) + [doc_string]       # a doc string that a check reads
end

Then(/^the shop has (\d+) review$/) do |count|
  check((@reviews || []).length == count.to_i, "the shop has no review")
end

Then("the shop is open for business") do
  check(need(:store).open, "the shop is closed")   # this check makes "the shop is open" needed
end

When(/^(.+) uses the coupon "([^"]*)"$/) do |_name, code|
  need(:cart).apply_coupon(code, need(:accounts)) unless code == "none"   # "none": no coupon, so no login is needed
end

# ---- steps of more_kinds.feature: five kinds of redundant steps the shop did not have yet ----

# only the scenarios tagged @accounts_hook (Behave: features/environment.py); there "the customer database is
# loaded" does again what this hook already did
Before("@accounts_hook") do
  @accounts = Shop::Accounts.new
end

Given(/^(.+) signs in$/) do |name|
  need(:accounts).login(name)                      # other words for "... is logged in", the same effect
end

Given("the shop has a logo") do
  # the step does nothing at all
end

When(/^(.+) removes (\d+) "([^"]*)" from the cart$/) do |_name, count, item|
  count.to_i.times { need(:cart).remove(item) }  # ValueError if fewer than count of them are in the cart
end

When(/^(.+) places the order$/) do |_name|
  @order = Shop::Order.new(@cart)                  # ValueError without a cart; confirmed 0.3 s later
end

When(/^(.+) waits (\d+) second$/) do |_name, seconds|
  sleep seconds.to_i                               # without the wait the check comes before the confirmation
end

Then("the order is confirmed") do
  check(need(:order).confirmed?, "the order is not confirmed yet")
end

# ---- steps of weak_checks.feature: checks seen in real projects that make steps look redundant.
# The scenarios also use "the shop is open for business" and "the cart total is" as Given/When steps (a check
# written as a Given or When step); those steps are above and are not changed.

When(/^(.+) tries the coupon "([^"]*)"$/) do |_name, code|
  begin                                            # a refused coupon is kept for the check, it is not a crash
    need(:cart).apply_coupon(code, @accounts)      # a guest needs no customer database
  rescue Shop::PermissionError, Shop::ValueError => e
    @coupon_error = e
  end
end

Then("the coupon is refused") do
  # accepts ANY refusal: "not logged in" also passes, although the scenario is about an unknown coupon
  check(!@coupon_error.nil?, "the coupon was not refused")
end
