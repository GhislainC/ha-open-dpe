"""Constants."""

from datetime import timedelta

DOMAIN = "open_dpe"

TEMPO_URL = "https://open-dpe.fr/assets/tempo_days.json"
SITE_URL = "https://open-dpe.fr/tempo-forecast/"
USER_AGENT = "home-assistant-open-dpe"
ATTRIBUTION = "Data from open-dpe.fr (CC BY 4.0)"

COLOURS = ("bleu", "blanc", "rouge")

# One entry only, so one file.
STORAGE_KEY = f"{DOMAIN}.history"
STORAGE_VERSION = 1

UPDATE_INTERVAL = timedelta(hours=1)
# How long the last good forecast stays usable when the site cannot be read.
MAX_AGE = timedelta(hours=24)
# How many days ahead get a sensor of their own.
CONF_DAYS = "days"
DEFAULT_DAYS = 9
MAX_DAYS = 12
# A Tempo day runs from 6:00 to 6:00 the next morning.
DAY_START_HOUR = 6
# A forecast is reliable when its first colour leads the second by this much,
# in percentage points.
CONF_MIN_MARGIN = "min_margin"
DEFAULT_MIN_MARGIN = 15
