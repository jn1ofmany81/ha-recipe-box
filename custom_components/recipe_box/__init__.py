"""Recipe Box."""
from pathlib import Path

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.frontend import add_extra_js_url, remove_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.helpers import config_validation as cv

from . import store

DOMAIN = "recipe_box"
SCRIPT = f"/{DOMAIN}/recipe-box-card.js?v=0.1.0"
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config) -> bool:
    db = hass.config.path("recipe_box.db")

    async def handle_import(call: ServiceCall):
        return await hass.async_add_executor_job(
            store.import_keep, db,
            hass.config.path("recipe_box_import"), call.data["label"],
        )

    hass.services.async_register(
        DOMAIN, "import_keep", handle_import,
        schema=vol.Schema({vol.Optional("label", default="Cooking"): str}),
        supports_response=SupportsResponse.OPTIONAL,
    )
    await hass.http.async_register_static_paths(
        [StaticPathConfig(f"/{DOMAIN}", str(Path(__file__).parent / "www"), False)]
    )
    websocket_api.async_register_command(hass, ws_list)
    return True


@websocket_api.websocket_command({vol.Required("type"): "recipe_box/list"})
@websocket_api.async_response
async def ws_list(hass, connection, msg):
    recipes = await hass.async_add_executor_job(
        store.list_recipes, hass.config.path("recipe_box.db")
    )
    connection.send_result(msg["id"], recipes)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    add_extra_js_url(hass, SCRIPT)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    remove_extra_js_url(hass, SCRIPT)
    return True
