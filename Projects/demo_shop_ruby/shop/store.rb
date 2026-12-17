module Shop
  class Store
    attr_reader :open, :opened_count

    def initialize
      @open = false
      @opened_count = 0
    end

    def open_for_business
      # nothing in the scenarios reads these two values, but only the step "the shop is open" runs these lines
      @open = true
      @opened_count += 1
    end
  end
end
