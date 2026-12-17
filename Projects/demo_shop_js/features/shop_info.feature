Feature: Shop information

  Scenario: The price list comes from a table
    Given the shop sells these items:
      | item   | price |
      | pen    | 10.00 |
      | pencil | 2.00  |
    And the opening hours are:
      | day    | open  |
      | Monday | 09:00 |
      | Friday | 10:00 |
    When a guest puts "pencil" in the cart
    Then the cart total is 2.00

  Scenario: A welcome text that nobody reads
    Given the shop sells "pen" for 10.00 and "book" for 20.00
    And the welcome text is:
      """
      Welcome to our little shop.
      """
    When a guest puts "pen" in the cart
    Then the cart total is 10.00

  Scenario: A review is written
    Given the shop is open
    When a guest writes a review:
      """
      Great pens!
      """
    Then the shop has 1 review

  Scenario: The shop opens in the morning
    Given the shop is open
    Then the shop is open for business
