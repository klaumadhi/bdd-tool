Feature: More kinds of redundant steps

  Scenario: Customer logs in twice in other words
    Given the shop sells "pen" for 10.00 and "book" for 20.00
    And the customer database is loaded
    And a registered customer "Bob"
    And Bob is logged in
    And Bob signs in
    When Bob adds "book" to the cart
    And Bob applies the coupon "SAVE10"
    Then the cart total is 18.00

  Scenario: A step that does nothing
    Given the shop has a logo
    And the shop sells "pen" for 10.00 and "book" for 20.00
    When a guest puts "pen" in the cart
    Then the cart total is 10.00

  @accounts_hook
  Scenario: A hook that loads the customer database
    Given the shop sells "pen" for 10.00 and "book" for 20.00
    And the customer database is loaded
    And a registered customer "Ann"
    And Ann is logged in
    When Ann adds "pen" to the cart
    And Ann applies the coupon "SAVE10"
    Then the cart total is 9.00

  Scenario: Two books that are added and removed again
    Given the shop sells "pen" for 10.00 and "book" for 20.00
    And the delivery fee is 0.00
    When Ann adds "book" to the cart
    And Ann adds "pen" to the cart
    And Ann adds "book" to the cart
    And Ann removes 2 "book" from the cart
    Then the order total is 10.00

  Scenario: An order that is confirmed a moment later
    Given the shop sells "pen" for 10.00 and "book" for 20.00
    When Ann adds "pen" to the cart
    And Ann places the order
    And Ann waits 1 second
    Then the order is confirmed
