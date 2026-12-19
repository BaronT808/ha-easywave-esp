"""Talks to the ESPHome easywave gateway: send via an ESPHome action, receive via events.

Copyright (C) 2026 BaronT808 - GPL-3.0
"""

from __future__ import annotations

import logging
import re
import secrets
from collections.abc import Mapping
from typing import Any

from homeassistant.config_entries import ConfigSubentry
from homeassistant.const import ATTR_DEVICE_ID
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.dispatcher import async_dispatcher_send

from .const import BUTTONS, CONF_BUTTONS, DOMAIN, ESPHOME_EVENT, SIGNAL_RECEIVED

_LOGGER = logging.getLogger(__name__)


def normalize_button(button: str) -> str | None:
    """Return the button as the ESP writes it (A, b, c, D), or None."""
    for b in BUTTONS:
        if button.lower() == b.lower():
            return b
    return None


# The ESP always writes the 22-bit address as exactly 6 lowercase hex digits, e.g. "3e2e50"
ADDRESS_RE = re.compile(r"[0-9a-f]{6}")


def parse_press(data: Mapping[str, Any]) -> tuple[str, str] | None:
    """Address and button of a received telegram, or None if the event data is not valid."""
    address = str(data.get("address", "")).lower()
    button = normalize_button(str(data.get("button", "")))
    if button is None or not ADDRESS_RE.fullmatch(address) or int(address, 16) > 0x3FFFFF:
        return None
    return address, button


def with_pair(buttons: list[str], button: str) -> list[str]:
    """Add a heard button plus all buttons before it.

    Transmitters number their buttons from A: one button = A, two = A and B, three = A to C, four = A to D.
    So hearing B means there is an A as well, but hearing A alone does not mean there is a B.
    """
    known = [BUTTONS.index(b) for b in buttons if b in BUTTONS]
    highest = max([*known, BUTTONS.index(button)])
    return BUTTONS[: highest + 1]


def transmitter_buttons(subentry: ConfigSubentry) -> list[str]:
    """Buttons of a learned transmitter (older entries: A and B)."""
    return list(subentry.data.get(CONF_BUTTONS) or ["A", "b"])


# The telegram checksum is not known for 3 of the 22 address bits (in the ESP component's
# protocol.h: positions 6, 7 and 10 counted from the left). The ESP can only send addresses
# where these bits have the value of its reference frame: bit 15 = 0, bit 14 = 0, bit 11 = 1.
# Its own 16 channel addresses follow the same rule.
FIXED_BITS_MASK = (1 << 15) | (1 << 14) | (1 << 11)
FIXED_BITS_VALUE = 1 << 11


def sendable(address: int) -> bool:
    """True if the ESP can build a telegram (with checksum) for this address."""
    return 0 <= address <= 0x3FFFFF and address & FIXED_BITS_MASK == FIXED_BITS_VALUE


def new_address(used: set[int]) -> int:
    """Pick a random 22-bit transmitter address that the ESP can send and that is not in use yet."""
    while True:
        address = (secrets.randbits(22) & ~FIXED_BITS_MASK) | FIXED_BITS_VALUE
        # avoid all-zero / all-one patterns, they look like noise
        if address not in used and 0xFF < address < 0x3FFF00:
            return address


class EasywaveGateway:
    """One ESP running the easywave ESPHome component."""

    def __init__(self, hass: HomeAssistant, node: str, send_service: str) -> None:
        """Initialize."""
        self.hass = hass
        self.node = node  # ESPHome device name, e.g. "easywave-gateway"
        self.send_service = send_service
        self._unsub = None

    def _device_ids(self) -> set[str]:
        """Home Assistant device ids of our ESP (from the ESPHome integration)."""
        devices = dr.async_get(self.hass)
        ids: set[str] = set()
        for entry in self.hass.config_entries.async_entries("esphome"):
            if entry.data.get("device_name") == self.node:
                ids.update(d.id for d in dr.async_entries_for_config_entry(devices, entry.entry_id))
        return ids

    @callback
    def parse_event(self, event: Event) -> tuple[str, str] | None:
        """Address and button of a press reported by OUR gateway, else None.

        Home Assistant adds the id of the ESP that sent it to every esphome.* event, so
        events fired by hand, by an automation or by another ESPHome device are ignored.
        """
        if event.data.get(ATTR_DEVICE_ID) not in self._device_ids():
            return None
        return parse_press(event.data)

    @callback
    def async_start(self) -> None:
        """Start listening to received telegrams."""
        self._unsub = self.hass.bus.async_listen(ESPHOME_EVENT, self._handle_event)

    @callback
    def async_stop(self) -> None:
        """Stop listening."""
        if self._unsub:
            self._unsub()
            self._unsub = None

    @callback
    def _handle_event(self, event: Event) -> None:
        if (press := self.parse_event(event)) is None:
            return
        address, button = press
        _LOGGER.debug("Received %s %s", address, button)
        async_dispatcher_send(self.hass, SIGNAL_RECEIVED.format(address), button)

    @property
    def available(self) -> bool:
        """True if the ESPHome action is registered (ESP connected to HA)."""
        return self.hass.services.has_service("esphome", self.send_service)

    async def async_send(self, address: int, button: str, repeats: int = 0) -> None:
        """Send one telegram (button press) with the given address."""
        if not self.available:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="gateway_unavailable",
                translation_placeholders={"service": f"esphome.{self.send_service}"},
            )
        if not sendable(address):
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="address_not_sendable",
                translation_placeholders={"address": f"{address:06x}"},
            )
        _LOGGER.debug("Send %06x %s (repeats %s)", address, button, repeats)
        await self.hass.services.async_call(
            "esphome",
            self.send_service,
            {"address": address, "key": button, "repeats": repeats},
            blocking=True,
        )
