"""Small bridge to the Music Assistant queue (list, remove, move, jump) over the Home Assistant websocket API.

Uses the connection the Home Assistant Music Assistant integration already has - no token of its own.
Built for a dashboard music card. Enable with `ma_queue:` in configuration.yaml.
"""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv

_LOGGER = logging.getLogger(__name__)
DOMAIN = "ma_queue"
CONFIG_SCHEMA = cv.empty_config_schema(DOMAIN)


def _mass(hass: HomeAssistant):
    for entry in hass.config_entries.async_entries("music_assistant"):
        data = getattr(entry, "runtime_data", None)
        mass = getattr(data, "mass", None) or (data.get("mass") if isinstance(data, dict) else None)
        if mass is not None:
            return mass
    raise ValueError("Music Assistant is not connected")


async def _queue_id(hass: HomeAssistant, entity_id: str) -> str:
    resp = await hass.services.async_call(
        "music_assistant", "get_queue", {}, blocking=True, target={"entity_id": entity_id}, return_response=True)
    q = (resp or {}).get(entity_id) or {}
    if not q.get("queue_id"):
        raise ValueError("No queue for this player")
    return q["queue_id"]


def _plain(obj: Any) -> Any:
    if hasattr(obj, "to_dict"):
        return obj.to_dict()
    return obj


def _image(item: dict) -> str | None:
    """Image URL the browser can load directly (e.g. streaming-service cover art)."""
    cands = [item.get("image")]
    mi = item.get("media_item") or {}
    cands.append(mi.get("image"))
    cands += list(((mi.get("metadata") or {}).get("images")) or [])
    cands += list((((mi.get("album") or {}).get("metadata") or {}).get("images")) or [])
    for src in cands:
        if isinstance(src, dict) and str(src.get("path") or "").startswith("http") and src.get("remotely_accessible", True):
            return src["path"]
    return None


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    websocket_api.async_register_command(hass, ws_items)
    websocket_api.async_register_command(hass, ws_action)
    return True


@websocket_api.websocket_command({
    vol.Required("type"): "ma_queue/items", vol.Required("entity_id"): str, vol.Optional("limit", default=40): int,
})
@websocket_api.async_response
async def ws_items(hass, connection, msg):
    try:
        mass = _mass(hass)
        qid = await _queue_id(hass, msg["entity_id"])
        q = _plain(await mass.send_command("player_queues/get", queue_id=qid)) or {}
        if not isinstance(q, dict):
            q = {}
        cur = q.get("current_index") or 0
        buf = q.get("index_in_buffer")
        buf = cur if buf is None else buf
        raw = await mass.send_command("player_queues/items", queue_id=qid, limit=msg["limit"], offset=max(0, cur))
        items = []
        for i, it in enumerate(raw or []):
            it = _plain(it) or {}
            if not isinstance(it, dict):
                continue
            idx = cur + i  # position in the queue (the "index" field of the items is always 0)
            mi = it.get("media_item") or {}
            items.append({
                "id": it.get("queue_item_id"), "index": idx, "name": it.get("name") or mi.get("name"),
                "title": mi.get("name") or it.get("name"),
                "artist": ", ".join(a.get("name", "") for a in (mi.get("artists") or []) if isinstance(a, dict)),
                "duration": it.get("duration"), "image": _image(it), "media_type": mi.get("media_type"),
                "locked": idx <= buf,
            })
        connection.send_result(msg["id"], {
            "queue_id": qid, "current_index": cur, "buffer_index": buf, "total": q.get("items"),
            "shuffle": q.get("shuffle_enabled"), "repeat": q.get("repeat_mode"), "items": items,
        })
    except Exception as err:  # noqa: BLE001 - report the error to the frontend, not only to the log
        connection.send_error(msg["id"], "ma_queue_error", str(err))


@websocket_api.websocket_command({
    vol.Required("type"): "ma_queue/action", vol.Required("entity_id"): str,
    vol.Required("action"): vol.In(["delete", "next", "up", "down", "play"]), vol.Required("item_id"): str,
    vol.Optional("index"): int,
})
@websocket_api.async_response
async def ws_action(hass, connection, msg):
    try:
        mass = _mass(hass)
        qid = await _queue_id(hass, msg["entity_id"])
        a, item = msg["action"], msg["item_id"]
        if a == "delete":
            await mass.send_command("player_queues/delete_item", queue_id=qid, item_id_or_index=item)
        elif a == "next":
            await mass.send_command("player_queues/move_item", queue_id=qid, queue_item_id=item, pos_shift=0)
        elif a == "up":
            await mass.send_command("player_queues/move_item", queue_id=qid, queue_item_id=item, pos_shift=-1)
        elif a == "down":
            await mass.send_command("player_queues/move_item", queue_id=qid, queue_item_id=item, pos_shift=1)
        elif a == "play":
            await mass.send_command("player_queues/play_index", queue_id=qid, index=msg.get("index", item))
        connection.send_result(msg["id"], {"ok": True})
    except Exception as err:  # noqa: BLE001
        connection.send_error(msg["id"], "ma_queue_error", str(err))
