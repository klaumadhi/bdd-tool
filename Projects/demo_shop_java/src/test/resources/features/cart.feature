Feature: Cart totals

  Scenario Outline: Totals for different items
    Given the shop sells "pen" for 10.00 and "book" for 20.00
    And the customer database is loaded
    When a guest puts "<item>" in the cart
    Then the cart total is <total>

    Examples:
      | item | total |
      | pen  | 10.00 |
      | book | 20.00 |
