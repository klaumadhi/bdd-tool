Feature: Page cache

  Scenario: First visit
    Given the cache is warmed up
    When a visitor opens the start page
    Then the visitor sees the start page

  Scenario: Second visit is served from the cache
    When a visitor opens the start page
    Then the page is served from the cache
