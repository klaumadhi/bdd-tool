# A module level cache. It survives from one scenario to the next (Ruby keeps the module loaded),
# which creates a hidden dependency between scenarios, like the Python version.
module Shop
  module PageCache
    @warm = false

    def self.warm_up
      @warm = true
    end

    def self.warm?
      @warm
    end
  end
end
