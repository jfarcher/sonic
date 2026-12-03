# Home Assistant Sonic custom integration
[![hacs_badge](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/integration)

This is a beta version of a custom integration for Sonic smart water shutoff valve, more features are still to be added.  Additionally I am exploring local access to the sonic device to remove the need to communicate with the cloud API.

It utilises the [herolabsapi python library](https://pypi.org/project/herolabsapi/) that I have written to interact with Sonic devices using the official Hero Labs API (cloud based).

# Integration Development
[Full commit history](https://github.com/markvader/HAcore/tree/sonic-dev/homeassistant/components/sonic) 

# Installation

Ideally this will be adopted as an inbuilt integration, however while development and testing are ongoing the recommended way to install `Sonic` is through [HACS](https://hacs.xyz/).

## To install it: 
1. Open `HACS` within `Home Assistant`
2. Click the `Integrations` section, then `Explore and Download Repositories` button.
3. Search for `Sonic` then click on the `download` button
4. Select the latest version (or latest beta version) and download
5. Then `restart Home Assistant`
6. Go to `Settings` / `Devices & Services (Integrations Tab)` / `Add Integration` and search for `Sonic (Hero Labs)` then follow the configuration steps below

## Configuration

7. Choose how you sign in:
   - **Email and password**: enter your Hero Labs / Watergate account details.
   - **Sign in with Apple / Google (access token)**: accounts created with Apple or Google have no password, so paste an access token taken from the Watergate app instead (see below).
8. Any sonic devices on your account should be discovered, an additional device will be setup for each property registered to your account (e.g. if you have 2 properties with a sonic device at each property you will have 4 devices setup).
9. You can assign each device to an area within your home.

### Getting an access token (Apple / Google accounts)
The Watergate app sends your token in an `Authorization: Bearer <token>` header on every request to `api.watergate.ai`. To copy it:
1. Install an HTTPS debugging proxy that can inspect your phone's traffic (e.g. Proxyman or Charles), install and trust its certificate on the phone, and enable SSL proxying for `api.watergate.ai`.
2. Open the Watergate app and refresh the device screen.
3. Find a request to `api.watergate.ai` and copy the value of the `Authorization` header (with or without the `Bearer ` prefix).
4. Paste it into the integration. Turn the proxy off on your phone afterwards.

The integration asks the API to refresh the token every 12 hours and saves any new token it is given. If the token is ever rejected, Home Assistant will show a "Reauthenticate" notice asking for a new one. Treat the token like a password: anyone who has it can control your valve.

## To update the integration
As development happens there will be updates to the integration, so it will be good to periodically update, 
## In HACS:
1. Click on Integrations, 
2. Scroll down and find the "Sonic"
3. Click the 3 dots on the lower right corner and click "Redownload"

# How you can help?
Please file issues within the [github repository](https://github.com/markvader/sonic_hacs/issues) for anything that you think could be broken, is broken, could be improved or is a requested feature.

