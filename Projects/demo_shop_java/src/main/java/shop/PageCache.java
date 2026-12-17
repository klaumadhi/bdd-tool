package shop;

// A static cache. It survives from one scenario to the next (the JVM keeps the class loaded),
// which creates a hidden dependency between scenarios, like the Python version.
public final class PageCache {
    private static boolean warm = false;

    private PageCache() {
    }

    public static void warmUp() {
        warm = true;
    }

    public static boolean isWarm() {
        return warm;
    }
}
