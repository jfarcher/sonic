"""Constants for the Sonic Water Shut-off Valve integration."""
import logging
from datetime import timedelta

LOGGER = logging.getLogger(__package__)

CLIENT = "client"
DOMAIN = "sonic"

# How often to ask the API to refresh a user-supplied access token so it doesn't expire.
TOKEN_REFRESH_INTERVAL = timedelta(hours=12)
