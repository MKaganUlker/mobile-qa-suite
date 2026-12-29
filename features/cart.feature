Feature: Shopping cart
  The cart shows what will be paid.

  Scenario: A new cart is empty
    Given the app is open
    When I open the cart
    Then the cart is empty

  @smoke
  Scenario: The total follows the quantity
    Given the app is open
    When I add 2 of "Sauce Labs Backpack" to the cart
    And I open the cart
    Then the cart has 2 items for "$ 59.98"

  Scenario: Changing the quantity in the cart
    Given the app is open
    When I add 2 of "Sauce Labs Backpack" to the cart
    And I open the cart
    And I add one more in the cart
    Then the cart has 3 items for "$ 89.97"

  Scenario: Removing the only product empties the cart
    Given the app is open
    When I add 1 of "Sauce Labs Backpack" to the cart
    And I open the cart
    And I remove the product from the cart
    Then the cart is empty

  @known_bug
  Scenario: One product is counted in the singular
    Given the app is open
    When I add 1 of "Sauce Labs Backpack" to the cart
    And I open the cart
    Then the item count reads "1 item"
