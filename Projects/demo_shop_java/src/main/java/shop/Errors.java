package shop;

// The same errors as the Python shop, so that a crash in Java looks like the crash in Python.
// None of them is an AssertionError: for bdd-tool.py they mean "the step crashed", not "a check failed".
public final class Errors {
    private Errors() {
    }

    /** Python: context.cart does not exist. */
    public static class AttributeError extends RuntimeException {
        public AttributeError(String message) {
            super(message);
        }
    }

    /** Python: a dict has no such key. */
    public static class KeyError extends RuntimeException {
        public KeyError(String message) {
            super(message);
        }
    }

    /** Python: list.remove of an item that is not there. */
    public static class ValueError extends RuntimeException {
        public ValueError(String message) {
            super(message);
        }
    }

    /** The shop: a coupon without a logged in customer. */
    public static class PermissionError extends RuntimeException {
        public PermissionError(String message) {
            super(message);
        }
    }
}
