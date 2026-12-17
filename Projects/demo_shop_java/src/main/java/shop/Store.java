package shop;

public class Store {
    public boolean isOpen = false;
    public int openedCount = 0;

    public void openForBusiness() {
        // nothing in the scenarios reads these two values, but only the step "the shop is open" runs these lines
        isOpen = true;
        openedCount += 1;
    }
}
