# STL to Pointcloud Worker

This service is a dummy 3D scanner microservice that replaces a camera worker in environments where point cloud data is required instead of image-based capture.

It scans a dedicated STL directory, loads a random STL model, converts it to a point cloud, applies optional noise, performs backface culling based on a camera direction, and publishes the resulting culled point cloud over MQTT.

## Purpose

- Replace image-only camera processing in dummy or test environments
- Generate point cloud data from STL files
- Publish a realistic point cloud payload over MQTT for downstream consumers
- Work from a local STL library without requiring a physical 3D scanner

## How it works

1. The service looks for STL files in the configured STL directory.
2. Each file is loaded as a triangle mesh.
3. The mesh is converted into a point cloud using vertex positions.
4. A random STL is selected from the available list for each trigger.
5. The point cloud is optionally noised and culled to remove back-facing geometry.
6. The resulting point cloud is published to the configured MQTT output topic.

## Project structure

- `app/` — microservice application code
- `app/dependencies/` — STL processing, config loading, and MQTT helpers
- `test/` — test files and sample assets
- `docs/` — project documentation and license
- `tools/` — utility scripts

## Quick start

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Update the configuration values in `app/dependencies/config.yaml` as needed.

4. Run the service:

```powershell
python app/main.py
```

## Configuration

The worker reads configuration values such as:

- MQTT broker IP and port
- trigger topic
- publish topic
- STL directory
- camera position / direction metadata

## Notes

- This is intended as a dummy or simulation service, not a real scanner replacement.
- The service publishes a culled point cloud over MQTT from a random selection of STL files in the configured STL directory.

