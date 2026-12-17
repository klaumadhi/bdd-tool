package shop;

/**
 * An order that the shop confirms a moment later, in the background (like a payment service that answers later).
 * The same as shop/orders.py of the Behave demo shop.
 */
public class Order {
    private static final long CONFIRM_AFTER_MS = 300;   // the scenario waits 1 second, so the confirmation is there in time
    private volatile boolean confirmed = false;
    public final double total;

    public Order(Cart cart) {
        if (cart == null || cart.items.isEmpty()) {
            throw new Errors.ValueError("an order needs a cart with items");
        }
        total = cart.total();
        Thread later = new Thread(() -> {
            try {
                Thread.sleep(CONFIRM_AFTER_MS);
            } catch (InterruptedException e) {
                return;
            }
            confirmed = true;
        });
        later.setDaemon(true);                          // Java does not wait for it at the end
        later.start();
    }

    public boolean isConfirmed() {
        return confirmed;
    }
}
