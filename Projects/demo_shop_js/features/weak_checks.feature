Feature: Checks that make steps look redundant

  Scenario: A guest's coupon gives no discount
    Given the shop sells "pen" for 10.00 and "book" for 20.00
    When a guest puts "pen" in the cart
    And the guest tries the coupon "SAVE10"
    Then the cart has no discount

  Scenario: An unknown coupon is refused
    Given the shop sells "pen" for 10.00 and "book" for 20.00
    And the customer database is loaded
    And a registered customer "Ann"
    And Ann is logged in
    When Ann adds "pen" to the cart
    And Ann tries the coupon "WINTER"
    Then the coupon is refused

  Scenario: Checks written as Given and When steps
    Given the shop sells "pen" for 10.00 and "book" for 20.00
    And the shop is open
    And the shop is open for business
    When a guest puts "pen" in the cart
    And the cart total is 10.00
    Then the number of items in the cart is 1
