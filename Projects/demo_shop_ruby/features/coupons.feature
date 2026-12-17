Feature: Coupons in the shop

  Background:
    Given the shop sells "pen" for 10.00 and "book" for 20.00
    And the shop is open
    And the customer database is loaded

  Scenario: Customer pays with a coupon
    Given a registered customer "Ann"
    And Ann is logged in
    And Ann has an empty cart
    When Ann adds "pen" to the cart
    And Ann applies the coupon "SAVE10"
    Then the cart total is 9.00

  Scenario: Guest sees the full price
    When a guest puts "book" in the cart
    Then the cart total is 20.00

  Scenario: Customer logs in twice by copy and paste
    Given a registered customer "Bob"
    And Bob is logged in
    And Bob is logged in
    When Bob adds "book" to the cart
    And Bob applies the coupon "SAVE10"
    Then the cart total is 18.00
