# Forma Automotive 3D V2.3 — Universal Edition

An AI-assisted automotive 3D toolkit for geometry repair, material enhancement, procedural component generation and GLB model refinement.

## Features

- Automotive geometry inspection and repair.
- PaintLock color, texture and UV change detection.
- Chrome, glass and rubber material presets.
- Procedural wheels, tires, bumpers, mirrors, headlights and grilles.
- Reference photo organization in batches of 10.
- Versioned model checkpoints.
- GLB export and validation.
- Original-file overwrite protection.
- AI-agent integration.
- No mandatory paid AI services.

## Platform Compatibility

| Platform | Interface |
|---|---|
| macOS Intel | Python / Terminal |
| macOS Apple Silicon | Python / Terminal |
| Windows | Python / PowerShell |
| Android | Termux |
| iPhone and iPad | Safari GLB inspector |
| Linux | Python / Terminal |

## Installation

### macOS and Linux

```bash
python3 -m venv ~/forma-env
source ~/forma-env/bin/activate
python -m pip install --upgrade pip
python -m pip install git+https://github.com/asserrano7433-bot/Forma-Automotive-3D.git
forma doctor
```

### Windows

```powershell
py -m venv forma-env
.\forma-env\Scripts\python.exe -m pip install git+https://github.com/asserrano7433-bot/Forma-Automotive-3D.git
.\forma-env\Scripts\forma.exe doctor
```

### Android

Install Termux, clone the repository and run:

```bash
pkg install python git
git clone https://github.com/asserrano7433-bot/Forma-Automotive-3D.git
cd Forma-Automotive-3D
bash install-android.sh
```

### iPhone and iPad

Enable GitHub Pages in the repository settings and open the published website in Safari.

The mobile interface currently supports GLB inspection.

## Usage

### System diagnostics

```bash
forma doctor
```

### Inspect a model

```bash
forma verify car.glb
```

### Repair geometry

```bash
forma repair car.glb --out repaired.glb
```

### Inspect available materials

```bash
forma material car.glb
```

### Apply chrome

```bash
forma material car.glb --mesh trim --preset chrome --out chrome.glb
```

### PaintLock comparison

```bash
forma paintlock original.glb upgraded.glb
```

### Generate automotive components

```bash
forma parts tire --size 0.65 --out tire.glb
forma parts bumper --size 1.8 --out bumper.glb
```

## Testing

```bash
python -m unittest discover -v
```

## AI Integration

AI assistants can reference SKILL.md for supported workflows, model preservation requirements and validation procedures.

## Development Roadmap

- Advanced automotive component geometry.
- Automatic photo-based reconstruction.
- Texture projection and refinement.
- Native Android and iOS applications.
- Apple LiDAR, ARKit and Core ML integration.
- USDZ export.
- GPU acceleration.
- Game-ready model optimization.

## Current Limitations

PaintLock detects appearance changes rather than automatically preventing them. Procedural components provide preliminary geometry. Mobile inspection is not equivalent to desktop editing.

Physical cross-platform compatibility and live deployment require further testing.

## Author

Armando Sergio Serrano

## Repository

https://github.com/asserrano7433-bot/Forma-Automotive-3D
