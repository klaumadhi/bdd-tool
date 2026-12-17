package shop;

import java.util.ArrayList;
import java.util.List;

public class Cart {
    private final Catalog catalog;
    private final String owner;
    public final List<Double> items = new ArrayList<>();
    public double discount = 0.0;

    public Cart(Catalog catalog, String owner) {
        this.catalog = catalog;
        this.owner = owner;
    }

    public Cart(Catalog catalog) {
        this(catalog, null);
    }

    /** Rounds to cents, like Python's round(x, 2). */
    public static double round2(double x) {
        return Math.round(x * 100) / 100.0;
    }

    public void add(String item) {
        items.add(catalog.price(item));
    }

    public void remove(String item) {
        // fails with ValueError if the item is not in the cart
        if (!items.remove(Double.valueOf(catalog.price(item)))) {
            throw new Errors.ValueError("the item is not in the cart");
        }
    }

    public void applyCoupon(String code, Accounts accounts) {
        if (owner == null || !accounts.isLoggedIn(owner)) {
            throw new Errors.PermissionError("coupons need a logged in customer");
        }
        if (!code.equals("SAVE10")) {
            throw new Errors.ValueError("unknown coupon " + code);
        }
        discount = 0.10;
    }

    public double total() {
        double sum = 0;
        for (double price : items) {
            sum += price;
        }
        return round2(sum * (1 - discount));
    }
}
