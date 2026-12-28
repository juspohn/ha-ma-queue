# ha-ma-queue

Home Assistant custom integration `ma_queue` (version 1.0.1): a small websocket bridge to the Music Assistant player queue.

## What it is

A YAML-configured integration without entities. It registers two websocket commands in Home Assistant's websocket API so a dashboard card (or any websocket client) can list and edit the queue of a Music Assistant player. It reuses the connection that the Home Assistant Music Assistant integration already holds, so it needs no token of its own.

## What it does

- `ma_queue/items`: returns the queue of a player starting at the current item: queue id, current index, buffered index, total, shuffle and repeat state, and for each item id, index, name, title, artists, duration, image URL (only browser-loadable `http(s)` images), media type and a `locked` flag (items already in the player buffer).
- `ma_queue/action`: `delete`, `next` (move to play next), `up`, `down` (move one position) and `play` (jump to an index) for a queue item.
- Errors are returned to the websocket client with the code `ma_queue_error`.

## Supported in the current version (1.0.1)

Exactly the two commands above. No entities, no services, no frontend card is included.

## Based on / extends

- The core Music Assistant integration offers the read-only action `music_assistant.get_queue` but no way to edit a queue.
- The community integration `mass_queue` (Music Assistant Queue Actions) provides richer queue actions and is used by several queue cards. This project is much smaller: it only wraps the existing Music Assistant connection, has no setup flow and exists because a specific dashboard card needed exactly these calls. If you need a broad, maintained feature set, `mass_queue` is likely the better choice.

## Requirements

- Home Assistant with the core `music_assistant` integration set up and connected to a Music Assistant server.
- The `websocket_api` integration (always present).

## Installation

Via HACS (custom repository):

1. In HACS open the menu -> Custom repositories, add `https://github.com/juspohn/ha-ma-queue` with type "Integration".
2. Install it from HACS and restart Home Assistant.

Manual: copy the folder `custom_components/ma_queue` of this repository into the `custom_components` folder of your Home Assistant configuration and restart Home Assistant.

## Setup

Add `ma_queue:` to `configuration.yaml` and restart Home Assistant.

There are no options: None (an empty config schema).

## Known limits

- It reads the Music Assistant client from the config entry's `runtime_data`, which is an internal detail of the core integration and may change between releases.
- Any authenticated Home Assistant websocket user can call the commands (no admin restriction).
- Only the first connected Music Assistant config entry is used.
- No automated tests are shipped in this repository.
- There are no user-visible texts (no entities, services or dialogs), so there is nothing to translate.

## Credentials

No credentials are needed and none are stored. The integration has no setup dialog (it is enabled with `ma_queue:` in `configuration.yaml`) and reuses the connection of the Home Assistant Music Assistant integration, which you configure there. This repository contains no secrets.

## Update

Install a newer release: replace the whole folder `custom_components/ma_queue` with the one from the release tag (delete files that no longer exist) and restart Home Assistant. Read `CHANGELOG.md` first.

## Rollback

Install an older release tag the same way (replace the whole folder, restart). Take a backup of your Home Assistant configuration before updating; if a newer version changed stored data, restore that backup.

## Removal

Remove `ma_queue:` from `configuration.yaml`, delete the folder `custom_components/ma_queue` and restart Home Assistant. No data is stored.

## License

MIT License. See the [LICENSE](LICENSE) file.
