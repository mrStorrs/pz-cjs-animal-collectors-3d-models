# CJS Animal Collectors 3D Models

Project Viewpoint models for the milk, egg, wool, feather and manure collectors
and the carcass freezer. Build the machines through the Farming menu of the
required CJS Animal Collectors mod. The same sprite bindings cover machines
already placed in a save.

The five models use 1,576 triangles in total and one 128 × 64 material atlas.
They register once per game start. All five use the original sprite IDs and
one-tile footprint. The meshes are authored in their placed orientation.

Run `python3 tools/build.py` from this pack to rebuild from the original sprite
pack and tile definitions. The builder uses the workspace model tools and
Pillow. `coverage.json` records every sprite, build facing, geometry count,
and the source asset hashes. The native loader audit in
`tests/ModelPackAudit.java` takes the model directory followed by all five
sprite IDs and runs with the installed Viewpoint and game JARs.
