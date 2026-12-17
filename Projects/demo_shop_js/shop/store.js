class Store {
  constructor() {
    this.isOpen = false;
    this.openedCount = 0;
  }

  openForBusiness() {
    // nothing in the scenarios reads these two values, but only the step "the shop is open" runs these lines
    this.isOpen = true;
    this.openedCount += 1;
  }
}

module.exports = { Store };
