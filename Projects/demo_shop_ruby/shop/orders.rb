require_relative "errors"

module Shop
  # An order that the shop confirms a moment later, in the background (like a payment service that answers later).
  # The same as shop/orders.py of the Behave demo shop.
  class Order
    CONFIRM_AFTER = 0.3   # seconds; the scenario waits 1 second, so the confirmation is there in time

    attr_reader :total

    def initialize(cart)
      raise ValueError, "an order needs a cart with items" if cart.nil? || cart.items.empty?

      @total = cart.total
      @confirmed = false
      Thread.new do                                  # Ruby stops this thread when the run ends
        sleep CONFIRM_AFTER
        @confirmed = true
      end
    end

    def confirmed?
      @confirmed
    end
  end
end
