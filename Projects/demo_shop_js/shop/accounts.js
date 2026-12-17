const { KeyError } = require("./errors");

class Accounts {
  constructor() {
    this.users = {};
  }

  register(name) {
    this.users[name] = { loggedIn: false };
  }

  login(name) {
    if (!(name in this.users)) throw new KeyError("unknown customer " + name);
    this.users[name].loggedIn = true;
  }

  isLoggedIn(name) {
    return Boolean(this.users[name] && this.users[name].loggedIn);
  }
}

module.exports = { Accounts };
