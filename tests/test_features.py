"""The steps behind the feature files."""

from pytest_bdd import given, parsers, scenarios, then, when
from selenium.webdriver.support import expected_conditions as ec

from mobile.screens import Cart, Catalog, Form, Header, Login, Order, Product

scenarios("catalog.feature", "cart.feature", "login.feature", "checkout.feature")


def as_dict(datatable: list[list[str]]) -> dict[str, str]:
    return {name: value for name, value in datatable[1:]}


# --- given


@given("the app is open")
def app_is_open(driver):
    pass


@given("I am on the login screen")
def on_the_login_screen(driver):
    Login(driver).open()


@given(parsers.parse('I have {quantity:d} of "{product}" in the cart'))
@when(parsers.parse('I add {quantity:d} of "{product}" to the cart'))
def add_to_cart(driver, quantity, product):
    Catalog(driver).open(product)
    Product(driver).add_to_cart(quantity)


@given(parsers.parse('I have bought {quantity:d} of "{product}"'))
def bought(driver, quantity, product):
    add_to_cart(driver, quantity, product)
    go_to_checkout(driver, "bod@example.com")
    form = Form(driver)
    form.fill({"fullName": "Rebecca Winter", "address1": "Mandorley 112", "city": "Truro"})
    form.fill({"zip": "89750", "country": "United Kingdom"})
    form.submit()
    form.find("cardNumberET")
    form.fill({"name": "Rebecca Winter", "cardNumber": "3258125675687891"})
    form.fill({"expirationDate": "03/30", "securityCode": "123"})
    form.submit()
    Order(driver).place()
    order_is_confirmed(driver)


# --- when


@when(parsers.parse('I sort the catalog by "{order}"'))
def sort_the_catalog(driver, order):
    Catalog(driver).sort_by(order)


@when("I open the cart")
def open_the_cart(driver):
    Header(driver).open_cart()


@when("I add one more in the cart")
def add_one_more(driver):
    Cart(driver).add_one()


@when("I remove the product from the cart")
def remove_the_product(driver):
    Cart(driver).remove()


@when(parsers.re(r'I log in as "(?P<user>.*)" with password "(?P<password>.*)"'))
def log_in(driver, user, password):
    Login(driver).submit(user, password)


@when("I log out")
def log_out(driver):
    header = Header(driver)
    header.menu_entry("Log Out").click()
    header.confirm()


@when(parsers.parse('I go to checkout and log in as "{user}"'))
def go_to_checkout(driver, user):
    Header(driver).open_cart()
    Cart(driver).checkout()
    Login(driver).submit(user, "10203040")
    Form(driver).find("fullNameET")


@when("I ship to")
def ship_to(driver, datatable):
    form = Form(driver)
    form.fill(as_dict(datatable))
    form.submit()


@when("I pay by card")
def pay_by_card(driver, datatable):
    form = Form(driver)
    form.find("cardNumberET")
    form.fill(as_dict(datatable))
    form.submit()


@when("I place the order")
def place_the_order(driver):
    Order(driver).place()


# --- then


@then("the catalog shows products with a name and a price")
def catalog_shows_products(driver):
    catalog = Catalog(driver)
    assert all(catalog.names())
    assert all(price > 0 for price in catalog.prices())


@then(parsers.parse("the visible products are sorted by {field}, {direction}"))
def products_are_sorted(driver, field, direction):
    catalog = Catalog(driver)
    values = catalog.names() if field == "name" else catalog.prices()
    assert len(values) > 1
    assert values == sorted(values, reverse=direction == "descending")


@then("the cart is empty")
def cart_is_empty(driver):
    assert Cart(driver).is_empty()


@then(parsers.parse('the cart has {quantity:d} items for "{total}"'))
def cart_has(driver, quantity, total):
    cart = Cart(driver)
    assert (cart.count(), cart.total()) == (f"{quantity} Items", total)


@then(parsers.parse('the item count reads "{text}"'))
def item_count_reads(driver, text):
    assert Cart(driver).count().lower() == text


@then(parsers.parse('I see the login error "{message}"'))
@then(parsers.parse('the form asks for "{message}"'))
def see_message(driver, message):
    login = Login(driver)
    login.wait.until(ec.visibility_of_element_located(login.by_text(message)))


@then("I am logged in")
def logged_in(driver):
    Catalog(driver).find("productRV")
    assert Header(driver).menu_entry("Log Out").is_displayed()


@then("I am logged out")
def logged_out(driver):
    assert Login(driver).find("loginBtn").is_displayed()
    assert Header(driver).menu_entry("Log In").is_displayed()


@then("I am not let in")
def not_let_in(driver):
    assert not Login(driver).lets_in()


@then(parsers.parse('the order total is "{total}" with delivery'))
def order_total(driver, total):
    assert Order(driver).total() == total


@then("the order is confirmed")
def order_is_confirmed(driver):
    assert Order(driver).confirmation() == "Checkout Complete"
