"""Screen objects: steps talk to these, never to element ids."""

from appium.webdriver import Remote
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webelement import WebElement
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.wait import WebDriverWait

APP = "com.saucelabs.mydemoapp.android"
WAIT = 20  # emulators in CI are slow; a wait ends as soon as its condition holds


class Screen:
    def __init__(self, driver: Remote):
        self.driver = driver
        ignored = [NoSuchElementException, StaleElementReferenceException]
        self.wait = WebDriverWait(driver, WAIT, ignored_exceptions=ignored)

    def by_id(self, name: str) -> tuple[str, str]:
        return AppiumBy.ID, f"{APP}:id/{name}"

    def by_text(self, text: str) -> tuple[str, str]:
        return AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().text("{text}")'

    def find(self, name: str) -> WebElement:
        return self.wait.until(ec.visibility_of_element_located(self.by_id(name)))

    def all(self, name: str) -> list[WebElement]:
        self.find(name)
        return self.driver.find_elements(*self.by_id(name))

    def tap(self, name: str) -> None:
        self.wait.until(ec.element_to_be_clickable(self.by_id(name))).click()

    def tap_text(self, text: str) -> None:
        self.wait.until(ec.element_to_be_clickable(self.by_text(text))).click()

    def confirm(self) -> None:
        """The button that agrees in any Android dialog, whatever it is called."""
        self.wait.until(ec.element_to_be_clickable((AppiumBy.ID, "android:id/button1"))).click()

    def scroll_to(self, name: str) -> WebElement:
        """Scrolls the page, not a list inside it, until the element is on screen."""
        if found := self.driver.find_elements(*self.by_id(name)):
            return found[0]
        self.driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            "new UiScrollable(new UiSelector().scrollable(true).instance(0))"
            f'.scrollIntoView(new UiSelector().resourceId("{APP}:id/{name}"))',
        )
        return self.find(name)

    def type(self, name: str, value: str) -> None:
        field = self.scroll_to(name)
        field.clear()
        if value:
            field.send_keys(value)
        if self.driver.is_keyboard_shown():
            self.driver.hide_keyboard()


class Header(Screen):
    def open_cart(self) -> None:
        self.tap("cartRL")

    def open_menu(self) -> None:
        if not self.driver.find_elements(*self.by_id("menuRV")):
            self.tap("menuIV")
        self.find("menuRV")

    def menu_entry(self, text: str) -> WebElement:
        self.open_menu()
        return self.driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiScrollable(new UiSelector().resourceId("{APP}:id/menuRV"))'
            f'.scrollIntoView(new UiSelector().text("{text}"))',
        )


class Catalog(Screen):
    def names(self) -> list[str]:
        return [e.text for e in self.all("titleTV")]

    def prices(self) -> list[float]:
        return [float(e.text.removeprefix("$").strip()) for e in self.all("priceTV")]

    def sort_by(self, order: str) -> None:
        self.tap("sortIV")
        self.tap_text(order)
        self.wait.until(ec.invisibility_of_element_located(self.by_id("sortTV")))

    def open(self, product: str) -> None:
        """A tap on the name does nothing in this app; the picture above it opens the product."""
        position = self.names().index(product)
        self.all("productIV")[position].click()


class Product(Screen):
    def add_to_cart(self, quantity: int) -> None:
        self.scroll_to("cartBt")
        for _ in range(quantity - 1):
            self.tap("plusIV")
        self.wait.until(ec.text_to_be_present_in_element(self.by_id("noTV"), str(quantity)))
        self.tap("cartBt")
        self.wait.until(ec.text_to_be_present_in_element(self.by_id("cartTV"), str(quantity)))


class Cart(Screen):
    def count(self) -> str:
        return self.find("itemsTV").text

    def total(self) -> str:
        return self.find("totalPriceTV").text

    def add_one(self) -> None:
        before = self.total()
        self.tap("plusIV")
        self.wait.until(lambda _: self.total() != before)

    def remove(self) -> None:
        self.tap("removeBt")

    def is_empty(self) -> bool:
        self.wait.until(
            ec.any_of(
                *(ec.visibility_of_element_located(self.by_id(i)) for i in ("noItemTitleTV", "itemsTV"))
            )
        )
        return bool(self.driver.find_elements(*self.by_id("noItemTitleTV")))

    def checkout(self) -> None:
        self.tap("cartBt")


class Login(Screen):
    def open(self) -> None:
        Header(self.driver).menu_entry("Log In").click()
        self.find("nameET")

    def submit(self, user: str, password: str) -> None:
        self.type("nameET", user)
        self.type("passwordET", password)
        self.scroll_to("loginBtn").click()

    def lets_in(self, seconds: int = 8) -> bool:
        """Does the catalog open? Waits for it, because "nothing happened yet" is not a refusal."""
        try:
            WebDriverWait(self.driver, seconds).until(
                ec.visibility_of_element_located(self.by_id("productRV"))
            )
        except TimeoutException:
            return False
        return True


class Form(Screen):
    """The address and payment forms: one text field per name, one button below."""

    def fill(self, values: dict[str, str]) -> None:
        for name, value in values.items():
            self.type(f"{name}ET", value)

    def submit(self) -> None:
        self.scroll_to("paymentBtn").click()


class Order(Screen):
    def total(self) -> str:
        return self.scroll_to("totalAmountTV").text

    def place(self) -> None:
        self.scroll_to("paymentBtn").click()

    def confirmation(self) -> str:
        return self.find("completeTV").text
