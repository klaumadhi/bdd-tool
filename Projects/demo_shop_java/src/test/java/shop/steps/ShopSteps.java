package shop.steps;

// The steps of the demo shop for Cucumber-JVM. Every step does exactly what the step with the same text does in
// Projects/demo_shop/features/steps/shop_steps.py (Behave), so bdd-tool.py must give the same answers for all shops.
//
// Two rules make the crashes the same as in Python:
//   need(cart, "cart")   reading a value a hidden step should have made crashes (Python: AttributeError on context.cart)
//   check(...)           only the checks (Then steps) throw an AssertionError: it means "a check failed"
// Cucumber-JVM does not care about Given/When/Then when it looks for a step: "And Ann is logged in" finds the
// @Given below. Cucumber makes a new ShopSteps object for every scenario, like Behave's context.

import io.cucumber.datatable.DataTable;
import io.cucumber.java.Before;
import io.cucumber.java.en.Given;
import io.cucumber.java.en.Then;
import io.cucumber.java.en.When;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import shop.Accounts;
import shop.Cart;
import shop.Catalog;
import shop.Errors;
import shop.Order;
import shop.PageCache;
import shop.Store;

public class ShopSteps {
    private Catalog catalog;
    private Store store;
    private Accounts accounts;
    private Cart cart;
    private Order order;
    private Boolean servedFromCache;
    private Double deliveryFee;
    private List<String> reviews;
    private String welcome;
    private List<List<String>> openingHours;

    private static <T> T need(T value, String name) {
        if (value == null) {
            throw new Errors.AttributeError("'Context' object has no attribute '" + name + "'");
        }
        return value;
    }

    private static void check(boolean ok, String message) {
        if (!ok) {
            throw new AssertionError(message);
        }
    }

    @Given("^the shop sells \"([^\"]*)\" for (\\d+(?:\\.\\d+)?) and \"([^\"]*)\" for (\\d+(?:\\.\\d+)?)$")
    public void shopSells(String a, double pa, String b, double pb) {
        catalog = new Catalog(Map.of(a, pa, b, pb));   // every cart needs the catalog -> needed
    }

    @Given("the shop is open")
    public void shopOpen() {
        store = new Store();
        store.openForBusiness();                       // nobody reads it, except the check "the shop is open for business"
    }

    @Given("the customer database is loaded")
    public void databaseLoaded() {
        accounts = new Accounts();                     // needed by every scenario with a customer, not by guests
    }

    @Given("^a registered customer \"([^\"]*)\"$")
    public void registered(String name) {
        need(accounts, "accounts").register(name);     // crashes if the database step is missing
    }

    @Given("^(.+) is logged in$")
    public void loggedIn(String name) {
        need(accounts, "accounts").login(name);        // repeating this step does no harm
    }

    @Given("^(.+) has an empty cart$")
    public void emptyCart(String name) {
        cart = new Cart(need(catalog, "catalog"), name);   // "adds" creates the same cart when it is missing
    }

    @When("^(.+) adds \"([^\"]*)\" to the cart$")
    public void customerAdds(String name, String item) {
        if (cart == null) {
            cart = new Cart(need(catalog, "catalog"), name);
        }
        cart.add(item);
    }

    @When("^a guest puts \"([^\"]*)\" in the cart$")
    public void guestPuts(String item) {
        cart = new Cart(need(catalog, "catalog"));
        cart.add(item);
    }

    @When("^(.+) applies the coupon \"([^\"]*)\"$")
    public void applyCoupon(String name, String code) {
        need(cart, "cart").applyCoupon(code, need(accounts, "accounts"));   // needs a logged in customer
    }

    @Then("^the cart total is (\\d+(?:\\.\\d+)?)$")
    public void checkTotal(double total) {
        double t = need(cart, "cart").total();
        check(t == total, String.format("the total is %.2f", t));
    }

    @Given("the cache is warmed up")
    public void cacheWarm() {
        PageCache.warmUp();
    }

    @When("a visitor opens the start page")
    public void openStartPage() {
        servedFromCache = PageCache.isWarm();
    }

    @Then("the visitor sees the start page")
    public void seesStartPage() {
        check(true, "");                               // an empty check: it checks nothing
    }

    @Then("the page is served from the cache")
    public void servedFromCache() {
        check(need(servedFromCache, "served_from_cache"), "the page was not served from the cache");
    }

    // ---- steps of the extended shop: delivery.feature, shop_info.feature, coupon_codes.feature ----

    @Given("^the delivery fee is (\\d+(?:\\.\\d+)?)$")
    public void deliveryFee(double fee) {
        deliveryFee = fee;                             // a later step with the same text overwrites it
    }

    @When("^(.+) looks at the product page of \"([^\"]*)\"$")
    public void looksAtProduct(String name, String item) {
        need(catalog, "catalog").price(item);          // runs shop code, but no check looks at it
    }

    @When("^(.+) removes \"([^\"]*)\" from the cart$")
    public void customerRemoves(String name, String item) {
        need(cart, "cart").remove(item);               // ValueError if the item was never added
    }

    @Then("^the order total is (\\d+(?:\\.\\d+)?)$")
    public void checkOrderTotal(double total) {
        double order = Cart.round2(need(cart, "cart").total() + need(deliveryFee, "delivery_fee"));
        check(order == total, String.format("the order total is %.2f", order));
    }

    @Then("^the number of items in the cart is (\\d+)$")
    public void checkItemCount(int count) {
        int n = need(cart, "cart").items.size();
        check(n == count, "the cart has " + n + " items");
    }

    @Then("the cart has no discount")
    public void checkNoDiscount() {
        check(need(cart, "cart").discount == 0.0, "the cart has a discount");
    }

    @Given("the shop sells these items:")
    public void shopSellsTable(DataTable table) {
        Map<String, Double> prices = new HashMap<>();
        for (Map<String, String> row : table.asMaps()) {
            prices.put(row.get("item"), Double.parseDouble(row.get("price")));
        }
        catalog = new Catalog(prices);                 // a data table -> needed
    }

    @Given("the opening hours are:")
    public void openingHours(DataTable table) {
        openingHours = new ArrayList<>();              // a data table that nobody reads
        for (Map<String, String> row : table.asMaps()) {
            openingHours.add(List.of(row.get("day"), row.get("open")));
        }
    }

    @Given("the welcome text is:")
    public void welcomeText(String docString) {
        welcome = docString;                           // a doc string that nobody reads
    }

    @When("^(.+) writes a review:$")
    public void writesReview(String name, String docString) {
        if (reviews == null) {
            reviews = new ArrayList<>();
        }
        reviews.add(docString);                        // a doc string that a check reads
    }

    @Then("^the shop has (\\d+) review$")
    public void checkReviews(int count) {
        check((reviews == null ? 0 : reviews.size()) == count, "the shop has no review");
    }

    @Then("the shop is open for business")
    public void checkOpen() {
        check(need(store, "store").isOpen, "the shop is closed");   // this check makes "the shop is open" needed
    }

    @When("^(.+) uses the coupon \"([^\"]*)\"$")
    public void usesCoupon(String name, String code) {
        if (!code.equals("none")) {                    // "none": no coupon, so no login is needed for this row
            need(cart, "cart").applyCoupon(code, need(accounts, "accounts"));
        }
    }

    // ---- steps of more_kinds.feature: five kinds of redundant steps the shop did not have yet ----

    // only the scenarios tagged @accounts_hook (Behave: features/environment.py); there "the customer database is
    // loaded" does again what this hook already did
    @Before("@accounts_hook")
    public void accountsHook() {
        accounts = new Accounts();
    }

    @Given("^(.+) signs in$")
    public void signsIn(String name) {
        need(accounts, "accounts").login(name);        // other words for "... is logged in", the same effect
    }

    @Given("the shop has a logo")
    public void shopLogo() {
        // the step does nothing at all
    }

    @When("^(.+) removes (\\d+) \"([^\"]*)\" from the cart$")
    public void customerRemovesSome(String name, int count, String item) {
        for (int i = 0; i < count; i++) {
            need(cart, "cart").remove(item);           // ValueError if fewer than count of them are in the cart
        }
    }

    @When("^(.+) places the order$")
    public void placesOrder(String name) {
        order = new Order(cart);                       // ValueError without a cart; confirmed 0.3 s later
    }

    @When("^(.+) waits (\\d+) second$")
    public void waits(String name, int seconds) throws InterruptedException {
        Thread.sleep(seconds * 1000L);                 // without the wait the check comes before the confirmation
    }

    @Then("the order is confirmed")
    public void checkConfirmed() {
        check(need(order, "order").isConfirmed(), "the order is not confirmed yet");
    }

    // ---- steps of weak_checks.feature: checks seen in real projects that make steps look
    // redundant. The scenarios also use "the shop is open for business" and "the cart total is" as Given/When steps
    // (a check written as a Given or When step); those steps are above and are not changed.

    private RuntimeException couponError;

    @When("^(.+) tries the coupon \"([^\"]*)\"$")
    public void triesCoupon(String name, String code) {
        try {                                          // a refused coupon is kept for the check, it is not a crash
            need(cart, "cart").applyCoupon(code, accounts);   // a guest needs no customer database
        } catch (Errors.PermissionError | Errors.ValueError error) {
            couponError = error;
        }
    }

    @Then("the coupon is refused")
    public void checkRefused() {
        // accepts ANY refusal: "not logged in" also passes, although the scenario is about an unknown coupon
        check(couponError != null, "the coupon was not refused");
    }
}
