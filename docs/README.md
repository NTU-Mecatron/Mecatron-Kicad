# Mecatron Kicad
https://ntu-mecatron.github.io/Mecatron-Kicad/pcm/repository.json
This repository contains a KiCad PCM library for Mecatron's custom KiCad footprints, and their attached symbols and 3d-Models.

The org-wide EE rules (file structure, schematics, PCB, components, review) live in [Mecatron-EE-Rules](https://github.com/NTU-Mecatron/Mecatron-EE-Rules), included here as the `ee-rules/` submodule. Frequently used parts and their JLCPCB part numbers are in [`parts-db/`](../parts-db/README.md).


## Installation

See [Installation Guide](PCM_INSTALLATION.md) for installing this library via KiCad's Plugin and Content Manager

## Contents

- `footprints/` -- KiCad PCB footprints
- `symbols/` -- KiCad schematic symbols
- `3dmodels/` -- 3D models associated with footprints
- `resources/` -- Images and other PCM resources
- `metadata.json` -- KiCad PCM package metadata
- `plugin/` -- Mecatron EE tools KiCad plugin source
- `scripts/` -- library validation and catalog generation
- `pcm/` -- PCM repository metadata
- `dist/` -- Generated release packages

## Documentation
- Org-wide EE rules: [Mecatron-EE-Rules](https://github.com/NTU-Mecatron/Mecatron-EE-Rules), included here as the `ee-rules/` submodule
- [Component catalog](CATALOG.md) (generated)
- [Contributing](CONTRIBUTING.md) · [Releasing](RELEASING.md) · [Changelog](CHANGELOG.md)
- AI agents / future maintainers: see [`AGENTS.md`](../AGENTS.md) and the [audit log](../AUDIT_LOG.md)

## License

Licensed under the CERN Open Hardware Licence Version 2 -- Strongly Reciprocal (CERN-OHL-S-2.0).

<!-- ![](./assets/pink.png) -->

