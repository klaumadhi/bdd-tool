Feature: Coupon codes

  Scenario Outline: Prices with and without a coupon
    Given the shop sells "pen" for 10.00 and "book" for 20.00
    And the customer database is loaded
    And a registered customer "Ann"
    And Ann is logged in
    And the shop is open
    When Ann adds "<item>" to the cart
    And Ann uses the coupon "<code>"
    Then the cart total is <total>

    Examples: with a coupon
      | item | code   | total |
      | pen  | SAVE10 | 9.00  |
      | book | SAVE10 | 18.00 |

    Examples: without a coupon
      | item | code | total |
      | pen  | none | 10.00 |
      | book | none | 20.00 |
