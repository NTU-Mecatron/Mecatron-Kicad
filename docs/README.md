# Mecatron KiCad Library

PCM repository: https://ntu-mecatron.github.io/Mecatron-Kicad/pcm/repository.json

This repo is a KiCad library for Mecatron. It has custom footprints, their symbols and their 3D models.

## Install
Read the [installation guide](PCM_INSTALLATION.md).

## Documentation
- [Component catalog](CATALOG.md) (generated)
- [Contributing](CONTRIBUTING.md)
- [Releasing](RELEASING.md)
- [Changelog](CHANGELOG.md)
- Org rules: [Mecatron-EE-Rules](https://github.com/NTU-Mecatron/Mecatron-EE-Rules). The submodule `ee-rules/` has a copy.
- Frequent parts and JLCPCB numbers: [`parts-db/`](../parts-db/README.md)
- AI agents and new maintainers: [`AGENTS.md`](../AGENTS.md) and the [audit log](../AUDIT_LOG.md)

## Contents
- `footprints/`: PCB footprints
- `symbols/`: schematic symbols
- `3dmodels/`: 3D models
- `resources/`: images and other PCM resources
- `metadata.json`: PCM package data
- `plugin/`: source of the Mecatron EE tools KiCad plugin
- `scripts/`: library checks and catalog generator
- `pcm/`: PCM repository data (generated)
- `dist/`: release packages (generated)

## License
CERN Open Hardware Licence Version 2, Strongly Reciprocal (CERN-OHL-S-2.0).
