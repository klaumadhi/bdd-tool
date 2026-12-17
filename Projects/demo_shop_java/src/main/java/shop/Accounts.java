package shop;

import java.util.HashMap;
import java.util.Map;

public class Accounts {
    private final Map<String, Boolean> loggedIn = new HashMap<>();

    public void register(String name) {
        loggedIn.put(name, false);
    }

    public void login(String name) {
        if (!loggedIn.containsKey(name)) {
            throw new Errors.KeyError("unknown customer " + name);
        }
        loggedIn.put(name, true);
    }

    public boolean isLoggedIn(String name) {
        return loggedIn.getOrDefault(name, false);
    }
}
