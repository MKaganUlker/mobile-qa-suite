# mobile-qa-suite

[![mobile](https://github.com/MKaganUlker/mobile-qa-suite/actions/workflows/ci.yml/badge.svg)](https://github.com/MKaganUlker/mobile-qa-suite/actions/workflows/ci.yml)

Android test automation with **Appium** and **Gherkin** (pytest-bdd). CI installs a real shopping app on an emulator
and runs every scenario on Android 11 and Android 14.

<img src="docs/purchase.gif" width="260" align="right" alt="The purchase scenario on Android 14: catalog, cart, login, address, payment, confirmation">

```gherkin
@smoke
Scenario: Buying two backpacks
  Given the app is open
  And I have 2 of "Sauce Labs Backpack" in the cart
  When I go to checkout and log in as "bod@example.com"
  And I ship to
    | field    | value          |
    | fullName | Rebecca Winter |
    | city     | Truro          |
    ...
  Then the order total is "$ 65.97" with delivery
  When I place the order
  Then the order is confirmed
```

The app under test is Sauce Labs' [My Demo App](https://github.com/saucelabs/my-demo-app-android), made for
practising test automation. It is downloaded in CI and checked against a known SHA-256; it is not part of this repository.

<br clear="right">

## Bugs the suite found

| Bug | What happens | Scenario |
|---|---|---|
| **Any password is accepted** | Every password that is not empty logs a customer in | `login.feature`: A wrong password is refused |
| **A finished order stays in the cart** | Until "Continue Shopping" is tapped, the cart can be opened and ordered again | `checkout.feature`: The cart is empty after the purchase |
| **"1 Items"** | The count has no singular | `cart.feature`: One product is counted in the singular |

These scenarios describe the correct behaviour and carry the tag `@known_bug`. They are expected to fail, and only for
that reason: the day one of them passes, the run turns red and the tag has to go.

## What is covered

| Feature | Examples |
|---|---|
| Catalog | First screen, sorting by name and price |
| Cart | Total follows the quantity, changing it, removing the last product |
| Login | Missing user, missing password, locked account, login and logout |
| Checkout | A whole purchase, an address without a name |

## How it is built

- **Three layers:** `features/` says what in plain sentences, `tests/test_features.py` holds the steps, `mobile/screens.py`
  knows the screens. No step contains an element id.
- **No sleeps:** every action waits for its own condition, so a slow emulator makes a run longer, not red.
- **Fresh app each time:** the app keeps cart and login in memory, so a restart isolates scenarios in seconds instead of
  the minutes a reinstall takes.
- **Evidence:** a screenshot and the element tree of every scenario that did not pass are kept as a CI artifact, next to the
  Appium log and a step-by-step record of the purchase.

## Run

Needs an Android emulator or device, Node 24 and Python 3.11 or newer.

```bash
pip install -r requirements.txt && npm install
bash scripts/get_app.sh
npx appium &
pytest                 # everything, about 5 minutes
pytest -m smoke        # the short round
```

## Limits

- Android only; no iOS and no physical devices.
- One Appium session runs the scenarios one after another. More would need more emulators.

## How it was built

Written with AI coding agents (Claude Code).
