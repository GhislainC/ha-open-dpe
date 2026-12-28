"""What the demo sets up, and the screenshots of the documentation.

The demo reads the real feed of open-dpe.fr, once at start and then hourly: keep
it running rather than restarting it.
"""

from .browser import browse
from .client import Demo, yaml_blocks

PORT = 8125
# The first one is the language of the demo between screenshots
LANGUAGES = ["en", "fr"]

SETTINGS = {"days": 9, "min_margin": 15}
CONFIGURE = {"en": "Configure", "fr": "Configurer"}
SENSORS = {"en": "Sensors", "fr": "Capteurs"}


async def setup(demo: Demo) -> None:
    """Add the integration. Run at each start, so it must be repeatable."""
    await demo.add_integration("open_dpe", SETTINGS)
    await demo.wait_for("sensor.open_dpe_tempo_forecast")


async def set_language(demo: Demo) -> None:
    """Change the language of the instance, which names the entities, then the
    account's and the dashboard."""
    await demo.ws("config/core/update", language=demo.lang)
    await demo.ws(
        "frontend/set_user_data",
        key="language",
        value={
            "language": demo.lang,
            "number_format": "language",
            "time_format": "24",
            "date_format": "DMY",
            "time_zone": "local",
            "first_weekday": "language",
        },
    )
    entry = (await demo.ws("config_entries/get", domain="open_dpe"))[0]
    await demo.api(
        "POST", f"/api/config/config_entries/entry/{entry['entry_id']}/reload"
    )
    await demo.wait_for("sensor.open_dpe_tempo_forecast")
    cards = yaml_blocks(f"{demo.lang}/dashboards.md")[:2]
    await demo.dashboard(f"tempo-{demo.lang}", "Tempo", cards)


async def dashboard(demo: Demo) -> None:
    async with browse(demo, 860, 590) as page:
        await page.go(f"/tempo-{demo.lang}/0", "D+1" if demo.lang == "en" else "J+1")
        await page.save("dashboard")


async def entities(demo: Demo) -> None:
    devices = await demo.ws("config/device_registry/list")
    device = next(d for d in devices if d["manufacturer"] == "Open DPE")
    async with browse(demo, 1200, 800) as page:
        await page.go(f"/config/devices/device/{device['id']}", SENSORS[demo.lang])
        await page.save("entities")


async def configure(demo: Demo) -> None:
    async with browse(demo, 1200, 900) as page:
        await page.go("/config/integrations/integration/open_dpe", "Open DPE")
        await page.page.get_by_role("button", name=CONFIGURE[demo.lang]).first.click()
        await page.page.get_by_role("dialog").first.wait_for()
        await page.settle()
        await page.save("configure")


# name of the image -> how to take it
SHOTS = {"dashboard": dashboard, "entities": entities, "configure": configure}
