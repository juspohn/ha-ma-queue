# ha-ma-queue

Home Assistant custom integration `ma_queue` (version 1.0.0): a small websocket bridge to the Music Assistant player queue.

## What it is

A YAML-configured integration without entities. It registers two websocket commands in Home Assistant's websocket API so a dashboard card (or any websocket client) can list and edit the queue of a Music Assistant player. It reuses the connection that the Home Assistant Music Assistant integration already holds, so it needs no token of its own.

## What it does

- `ma_queue/items`: returns the queue of a player starting at the current item: queue id, current index, buffered index, total, shuffle and repeat state, and for each item id, index, name, title, artists, duration, image URL (only browser-loadable `http(s)` images), media type and a `locked` flag (items already in the player buffer).
- `ma_queue/action`: `delete`, `next` (move to play next), `up`, `down` (move one position) and `play` (jump to an index) for a queue item.
- Errors are returned to the websocket client with the code `ma_queue_error`.

## Supported in the current version (1.0.0)

Exactly the two commands above. No entities, no services, no frontend card is included.

## What it adds compared to existing integrations

- The core Music Assistant integration offers the read-only action `music_assistant.get_queue` but no way to edit a queue.
- The community integration `mass_queue` (Music Assistant Queue Actions) provides richer queue actions and is used by several queue cards. This project is much smaller: it only wraps the existing Music Assistant connection, has no setup flow and exists because a specific dashboard card needed exactly these calls. If you need a broad, maintained feature set, `mass_queue` is likely the better choice.

## Requirements

- Home Assistant with the core `music_assistant` integration set up and connected to a Music Assistant server.
- The `websocket_api` integration (always present).

## Installation / setup

This repository is private and is not a default HACS repository, so install manually:

1. Copy the folder `custom_components/ma_queue` into the `custom_components` folder of your Home Assistant configuration.
2. Add `ma_queue:` to `configuration.yaml`.
3. Restart Home Assistant.

## Configuration / options

None (an empty config schema).

## Limitations / known issues

- It reads the Music Assistant client from the config entry's `runtime_data`, which is an internal detail of the core integration and may change between releases.
- Any authenticated Home Assistant websocket user can call the commands (no admin restriction).
- Only the first connected Music Assistant config entry is used.
- No automated tests are shipped in this repository.

## License

Not yet specified.
