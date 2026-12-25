![Arch AI](assets/kali-banner.svg)

# Arch AI: Autonomous Assistant

An assistant being designed from a clean foundation, one verified module at a time.

**Status:** Architecture in review. Not approved, and implementation has not started.

> **No Evidence, No PASS.** Nothing is marked complete without proof.

## First Module: Digital Sensory Input System

It will accept:

- Text
- JSON
- `.txt` and `.json` files

```mermaid
flowchart LR
    I[Text / JSON / files] --> V[Validation]
    V --> Q[(SQLite FIFO queue)]
    Q --> N[Next modules]
```

## Planned Stack

| Item | Choice |
|---|---|
| Language | Python |
| Queue | SQLite (durable FIFO) |
| Validation | JSON Schema 2020-12 |
| Tests | unittest |
| Target | Android Termux and Kali NetHunter (ARM64) |

## Documents

- [Architecture overview](docs/architecture.md)
- [Roadmap](docs/roadmap.md)
