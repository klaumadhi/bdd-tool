Feature: Delivery and changes to the cart

  Background:
    Given the shop sells "pen" for 10.00 and "book" for 20.00
    And the customer database is loaded
    And a registered customer "Ann"

  Scenario: A delivery fee that is set twice
    Given the delivery fee is 4.00
    And the delivery fee is 2.50
    When Ann adds "pen" to the cart
    Then the order total is 12.50
    And the number of items in the cart is 1
    But the cart has no discount

  Scenario: Looking at a product changes nothing
    Given Ann is logged in
    And the delivery fee is 0.00
    When Ann looks at the product page of "book"
    And Ann adds "pen" to the cart
    Then the order total is 10.00

  Scenario: A book that is added and removed again
    Given the delivery fee is 0.00
    When Ann adds "pen" to the cart
    And Ann adds "book" to the cart
    And Ann removes "book" from the cart
    Then the order total is 10.00
