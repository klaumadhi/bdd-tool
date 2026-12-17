# Cucumber-Ruby loads this file before the step definitions. Cucumber makes a new World object for every scenario,
# like Behave's context, so the instance variables (@cart, @accounts, ...) start empty in every scenario.
require "rspec/expectations"
require_relative "../../shop/accounts"
require_relative "../../shop/cart"
require_relative "../../shop/catalog"
require_relative "../../shop/errors"
require_relative "../../shop/orders"
require_relative "../../shop/page_cache"
require_relative "../../shop/store"

module ShopWorld
  # reading a value a hidden step should have made crashes (Python: AttributeError on context.cart)
  def need(name)
    value = instance_variable_get("@#{name}")
    raise Shop::AttributeError, "'Context' object has no attribute '#{name}'" if value.nil?

    value
  end

  # only the checks (Then steps) use this: a failed RSpec expectation means "a check failed"
  def check(ok, message)
    expect(ok).to be(true), message
  end
end

World(RSpec::Matchers, ShopWorld)
