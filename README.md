# Forma Automotive 3D
Reusable assistant instructions: SKILL.md. Local CLI: forma.py.
Install dependencies: python3 -m pip install -r requirements.txt
Inspect: python3 forma.py verify car.glb
Conservative cleanup: python3 forma.py repair car.glb --out car_v2.glb
Re-export: python3 forma.py export car.glb --out car_v3.glb
Cleanup removes duplicate and degenerate faces and unused vertices; it does not reconstruct missing parts or guarantee texture fidelity. No paid services are called. Keep original files. The CLI is not a complete photo-to-3D engine or installed ChatGPT plugin.
