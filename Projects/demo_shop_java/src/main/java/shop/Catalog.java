package shop;

import java.util.HashMap;
import java.util.Map;

public class Catalog {
    private final Map<String, Double> prices;

    public Catalog(Map<String, Double> prices) {
        this.prices = new HashMap<>(prices);
    }

    public double price(String item) {
        if (!prices.containsKey(item)) {
            throw new Errors.KeyError(item);
        }
        return prices.get(item);
    }
}
