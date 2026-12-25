![Arch AI](assets/kali-banner.svg)

# Arch AI: Autonomous Assistant

An assistant being designed from a clean foundation, one verified module at a time.

**Status:** Early prototype of the first module. The full Master Architecture is still in review.

LISA and Arch AI are the same assistant. Earlier planning is in the [LISA repository](https://github.com/surajarch02-prog/Lisa); code is developed here.

> **No Evidence, No PASS.** Nothing is marked complete without proof.

## First Module: Digital Sensory Input System

It accepts:

- Text
- JSON
- `.txt` and `.json` files

```mermaid
flowchart LR
    I[Text / JSON / files] --> V[Validation]
    V --> Q[(SQLite FIFO queue)]
    Q --> N[Next modules]
```

## Run It

Needs Python 3.9 or newer. No extra packages.

```bash
git clone https://github.com/surajarch02-prog/Arch_AI-Autonomous_Assistant.git
cd Arch_AI-Autonomous_Assistant
export PYTHONPATH=src
python3 -m arch_ai text "hello"
python3 -m arch_ai json '{"task":"study"}'
python3 -m arch_ai next
python3 -m unittest discover -s tests -v
```

Use `python3 -m arch_ai file notes.txt` for a file.

Limits: 64 KB per input, JSON depth 16, 5000 JSON values.

The queue is a local file (`arch_ai.db`) and is not encrypted. Do not put passwords in it.

## Not Built Yet

- AI model
- JSON Schema 2020-12 validation
- Memory, tools and voice

## Stack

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
