require_relative "errors"

module Shop
  class Cart
    attr_reader :items, :discount

    # rounds to cents, like Python's round(x, 2)
    def self.round2(x)
      x.round(2)
    end

    def initialize(catalog, owner = nil)
      @catalog = catalog
      @owner = owner
      @items = []
      @discount = 0.0
    end

    def add(item)
      @items << @catalog.price(item)
    end

    def remove(item)
      # fails with ValueError if the item is not in the cart; removes only the first one, like Python's list.remove
      # (Ruby's Array#delete would remove all of them)
      i = @items.index(@catalog.price(item))
      raise ValueError, "the item is not in the cart" if i.nil?

      @items.delete_at(i)
    end

    def apply_coupon(code, accounts)
      raise PermissionError, "coupons need a logged in customer" if @owner.nil? || !accounts.logged_in?(@owner)
      raise ValueError, "unknown coupon #{code}" unless code == "SAVE10"

      @discount = 0.10
    end

    def total
      Cart.round2(@items.sum(0.0) * (1 - @discount))
    end
  end
end
