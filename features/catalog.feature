Feature: Product catalog
  Shoppers find a product by name or price.

  @smoke
  Scenario: The catalog is the first screen
    Given the app is open
    Then the catalog shows products with a name and a price

  Scenario Outline: Sorting the catalog
    Given the app is open
    When I sort the catalog by "<order>"
    Then the visible products are sorted by <field>, <direction>

    Examples:
      | order              | field | direction  |
      | Name - Descending  | name  | descending |
      | Price - Ascending  | price | ascending  |
      | Price - Descending | price | descending |
