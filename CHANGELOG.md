# Changelog

## 1.0.1

No functional change.

- Repository is now public with an MIT license; README installation via HACS custom repository or manual copy.
- No user-visible texts exist, so no translation files are needed.

## 1.0.0

First release.

- Websocket command `ma_queue/items`: list the queue of a Music Assistant player starting at the current item.
- Websocket command `ma_queue/action`: delete, play next, move up/down and jump to an item.
- Reuses the connection of the Home Assistant Music Assistant integration; YAML-enabled, no entities or services.
