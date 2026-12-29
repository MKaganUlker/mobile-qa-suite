Feature: Login
  Only customers with a valid account get in.

  Scenario Outline: The form says what is wrong
    Given I am on the login screen
    When I log in as "<user>" with password "<password>"
    Then I see the login error "<message>"

    Examples:
      | user              | password | message                             |
      |                   |          | Username is required                |
      |                   | 10203040 | Username is required                |
      | bod@example.com   |          | Enter Password                      |
      | alice@example.com | 10203040 | Sorry this user has been locked out. |

  @smoke
  Scenario: A valid customer gets in and out
    Given I am on the login screen
    When I log in as "bod@example.com" with password "10203040"
    Then I am logged in
    When I log out
    Then I am logged out

  @known_bug
  Scenario: A wrong password is refused
    Given I am on the login screen
    When I log in as "bod@example.com" with password "not-the-password"
    Then I am not let in
