module Shop
  class Catalog
    def initialize(prices)
      @prices = prices.dup
    end

    # Hash#fetch raises KeyError for an item the shop does not sell, like Python's dict[item]
    def price(item)
      @prices.fetch(item)
    end
  end
end
