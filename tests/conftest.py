import os
import re
from pathlib import Path

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options

from mobile.screens import APP, Catalog

EVIDENCE = Path("evidence")
DRIVER = pytest.StashKey()
STEPS = pytest.StashKey()


@pytest.fixture(scope="session")
def session(request):
    """One Appium session for the whole run; installing the app again for each scenario would take minutes."""
    options = UiAutomator2Options()
    options.app = str(Path(os.getenv("APP_APK", "app.apk")).resolve())
    options.app_wait_activity = f"{APP}.*"
    options.auto_grant_permissions = True
    options.new_command_timeout = 300
    options.set_capability("appium:uiautomator2ServerLaunchTimeout", 90_000)
    options.set_capability("appium:adbExecTimeout", 90_000)
    options.set_capability("appium:disableWindowAnimation", True)
    driver = webdriver.Remote(os.getenv("APPIUM_URL", "http://127.0.0.1:4723"), options=options)
    request.config.stash[DRIVER] = driver
    yield driver
    driver.quit()


@pytest.fixture
def driver(session):
    """Every scenario starts from a fresh app: cart and login live in memory, so a restart clears them."""
    session.terminate_app(APP)
    session.activate_app(APP)
    Catalog(session).find("productRV")
    return session


def pytest_collection_modifyitems(items):
    """A known bug must keep failing. When it is fixed, the run turns red and the scenario loses its tag."""
    for item in items:
        if item.get_closest_marker("known_bug"):
            item.add_marker(
                pytest.mark.xfail(strict=True, raises=AssertionError, reason="known bug, see README")
            )


def save_screen(driver, name: str) -> None:
    EVIDENCE.mkdir(exist_ok=True)
    name = re.sub(r"\W+", "-", name).strip("-")
    driver.get_screenshot_as_file(str(EVIDENCE / f"{name}.png"))
    (EVIDENCE / f"{name}.xml").write_text(driver.page_source, encoding="utf-8")


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """Keeps a screenshot and the element tree for every scenario that does not pass, known bugs included."""
    report = yield
    driver = item.config.stash.get(DRIVER, None)
    if report.when == "call" and not report.passed and driver:
        save_screen(driver, item.name)
    return report


def pytest_bdd_after_step(request, scenario, step):
    """The purchase is also kept step by step: it shows a reviewer the whole path at a glance."""
    if scenario.name == "Buying two backpacks":
        done = request.config.stash.setdefault(STEPS, [])
        done.append(step.name)
        save_screen(request.config.stash[DRIVER], f"purchase-{len(done):02}-{step.name}"[:60])
