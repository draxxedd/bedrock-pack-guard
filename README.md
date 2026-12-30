# Bedrock Pack Guard (v0.1)

A lightweight CLI validator and `.mcaddon` packager for Minecraft Bedrock add-ons.

Built to catch the boring issues that silently break packs—invalid UUIDs, duplicate UUIDs across Behavior/Resource packs, bad `format_version`, and missing `min_engine_version`—before you import them into a world or Realm.

## Usage

```bash
# Validate all manifest.json files in a folder
python validator.py ./path-to-addon

# Validate and bundle into release.mcaddon
python validator.py ./path-to-addon --pack
