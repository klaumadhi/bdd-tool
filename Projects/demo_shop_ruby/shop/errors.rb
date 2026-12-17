# The same errors as the Python shop, so that a crash in Ruby looks like the crash in Python.
# None of them is a failed RSpec check: for bdd-tool.py they mean "the step crashed", not "a check failed".
# KeyError is Ruby's own (Hash#fetch raises it), like Python's KeyError.
module Shop
  class ShopError < StandardError; end
  class AttributeError < ShopError; end   # Python: context.cart does not exist
  class ValueError < ShopError; end       # Python: list.remove of an item that is not there
  class PermissionError < ShopError; end  # the shop: a coupon without a logged in customer
end
