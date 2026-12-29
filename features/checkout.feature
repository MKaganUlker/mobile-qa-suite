Feature: Checkout
  A purchase from the cart to the confirmation.

  @smoke
  Scenario: Buying two backpacks
    Given the app is open
    And I have 2 of "Sauce Labs Backpack" in the cart
    When I go to checkout and log in as "bod@example.com"
    And I ship to
      | field    | value          |
      | fullName | Rebecca Winter |
      | address1 | Mandorley 112  |
      | city     | Truro          |
      | zip      | 89750          |
      | country  | United Kingdom |
    And I pay by card
      | field          | value            |
      | name           | Rebecca Winter   |
      | cardNumber     | 3258125675687891 |
      | expirationDate | 03/30            |
      | securityCode   | 123              |
    Then the order total is "$ 65.97" with delivery
    When I place the order
    Then the order is confirmed

  Scenario: An address without a name is not accepted
    Given the app is open
    And I have 1 of "Sauce Labs Backpack" in the cart
    When I go to checkout and log in as "bod@example.com"
    And I ship to
      | field    | value          |
      | address1 | Mandorley 112  |
      | city     | Truro          |
      | zip      | 89750          |
      | country  | United Kingdom |
    Then the form asks for "Please provide your full name."

  @known_bug
  Scenario: The cart is empty after the purchase
    Given the app is open
    And I have bought 1 of "Sauce Labs Backpack"
    When I open the cart
    Then the cart is empty
