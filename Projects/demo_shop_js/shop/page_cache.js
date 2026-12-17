// A module level cache. It survives from one scenario to the next (Node keeps the module loaded),
// which creates a hidden dependency between scenarios, like the Python version.
const state = { warm: false };

function warmUp() {
  state.warm = true;
}

function isWarm() {
  return state.warm;
}

module.exports = { warmUp, isWarm };
