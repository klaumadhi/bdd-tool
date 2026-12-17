import time

from behave import step

from shop import page_cache
from shop.accounts import Accounts
from shop.cart import Cart
from shop.catalog import Catalog
from shop.orders import Order
from shop.store import Store


@step('the shop sells "{a}" for {pa:f} and "{b}" for {pb:f}')
def shop_sells(context, a, pa, b, pb):
    context.catalog = Catalog({a: pa, b: pb})          # every cart needs the catalog -> needed


@step("the shop is open")
def shop_open(context):
    context.store = Store()
    context.store.open_for_business()                  # nobody reads it, but these lines are covered only here


@step("the customer database is loaded")
def database_loaded(context):
    context.accounts = Accounts()                      # needed by every scenario with a customer, not by guests


@step('a registered customer "{name}"')
def registered(context, name):
    context.accounts.register(name)                    # AttributeError if the database step is missing


@step("{name} is logged in")
def logged_in(context, name):
    context.accounts.login(name)                       # repeating this step does no harm


@step("{name} has an empty cart")
def empty_cart(context, name):
    context.cart = Cart(context.catalog, name)         # "adds" creates the same cart when it is missing


@step('{name} adds "{item}" to the cart')
def customer_adds(context, name, item):
    if getattr(context, "cart", None) is None:
        context.cart = Cart(context.catalog, name)
    context.cart.add(item)


@step('a guest puts "{item}" in the cart')
def guest_puts(context, item):
    context.cart = Cart(context.catalog)
    context.cart.add(item)


@step('{name} applies the coupon "{code}"')
def apply_coupon(context, name, code):
    context.cart.apply_coupon(code, context.accounts)  # needs a logged in customer


@step("the cart total is {total:f}")
def check_total(context, total):
    assert context.cart.total() == total, "the total is %.2f" % context.cart.total()


@step("the cache is warmed up")
def cache_warm(context):
    page_cache.warm_up()


@step("a visitor opens the start page")
def open_start_page(context):
    context.served_from_cache = page_cache.is_warm()


@step("the visitor sees the start page")
def sees_start_page(context):
    assert True


@step("the page is served from the cache")
def served_from_cache(context):
    assert context.served_from_cache, "the page was not served from the cache"


# ---- steps of the extended shop: delivery.feature, shop_info.feature, coupon_codes.feature ----

@step("the delivery fee is {fee:f}")
def delivery_fee(context, fee):
    context.delivery_fee = fee                         # a later step with the same text overwrites it


@step('{name} looks at the product page of "{item}"')
def looks_at_product(context, name, item):
    context.catalog.price(item)                        # runs shop code, but no check looks at it


@step('{name} removes "{item}" from the cart')
def customer_removes(context, name, item):
    context.cart.remove(item)                          # ValueError if the item was never added


@step("the order total is {total:f}")
def check_order_total(context, total):
    order = round(context.cart.total() + context.delivery_fee, 2)
    assert order == total, "the order total is %.2f" % order


@step("the number of items in the cart is {count:d}")
def check_item_count(context, count):
    assert len(context.cart.items) == count, "the cart has %d items" % len(context.cart.items)


@step("the cart has no discount")
def check_no_discount(context):
    assert context.cart.discount == 0.0, "the cart has a discount"


@step("the shop sells these items:")
def shop_sells_table(context):
    context.catalog = Catalog({row["item"]: float(row["price"]) for row in context.table})   # a data table -> needed


@step("the opening hours are:")
def opening_hours(context):
    context.opening_hours = [(row["day"], row["open"]) for row in context.table]   # a data table that nobody reads


@step("the welcome text is:")
def welcome_text(context):
    context.welcome = context.text                     # a doc string that nobody reads


@step("{name} writes a review:")
def writes_review(context, name):
    context.reviews = getattr(context, "reviews", []) + [context.text]   # a doc string that a check reads


@step("the shop has {count:d} review")
def check_reviews(context, count):
    assert len(getattr(context, "reviews", [])) == count, "the shop has no review"


@step("the shop is open for business")
def check_open(context):
    assert context.store.is_open, "the shop is closed"   # this check makes "the shop is open" needed


@step('{name} uses the coupon "{code}"')
def uses_coupon(context, name, code):
    if code != "none":                                 # "none": no coupon, so no login is needed for this row
        context.cart.apply_coupon(code, context.accounts)


# ---- steps of more_kinds.feature: five kinds of redundant steps the shop did not have yet ----

@step("{name} signs in")
def signs_in(context, name):
    context.accounts.login(name)                       # other words for "{name} is logged in", the same effect


@step("the shop has a logo")
def shop_logo(context):
    pass                                               # the step does nothing at all


@step('{name} removes {count:d} "{item}" from the cart')
def customer_removes_some(context, name, count, item):
    for _ in range(count):
        context.cart.remove(item)                      # ValueError if fewer than count of them are in the cart


@step("{name} places the order")
def places_order(context, name):
    context.order = Order(getattr(context, "cart", None))   # ValueError without a cart; confirmed 0.3 s later


@step("{name} waits {seconds:d} second")
def waits(context, name, seconds):
    time.sleep(seconds)                                # without the wait the check comes before the confirmation


@step("the order is confirmed")
def check_confirmed(context):
    assert context.order.confirmed, "the order is not confirmed yet"


# ---- steps of weak_checks.feature: checks seen in real projects that make steps look redundant.
# The scenarios also use "the shop is open for business" and "the cart total is" as Given/When steps (a check
# written as a Given or When step); those steps are above and are not changed.

@step('{name} tries the coupon "{code}"')
def tries_coupon(context, name, code):
    try:                                               # a refused coupon is kept for the check, it is not a crash
        context.cart.apply_coupon(code, getattr(context, "accounts", None))   # a guest needs no customer database
    except (PermissionError, ValueError) as error:
        context.coupon_error = error


@step("the coupon is refused")
def check_refused(context):
    # accepts ANY refusal: "not logged in" also passes, although the scenario is about an unknown coupon
    assert getattr(context, "coupon_error", None) is not None, "the coupon was not refused"
