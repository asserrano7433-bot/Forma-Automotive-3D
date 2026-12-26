"""Opt-in automotive PBR presets; preserve UVs and existing texture maps."""
import copy
import trimesh

PRESETS = {
    'chrome': dict(metallicFactor=1.0, roughnessFactor=0.15),
    'glass': dict(baseColorFactor=[0.8, 0.9, 1.0, 0.25], metallicFactor=0.0, roughnessFactor=0.08, alphaMode='BLEND'),
    'rubber': dict(metallicFactor=0.0, roughnessFactor=0.9),
}

def apply_preset(scene, geometry_name, preset):
    settings = PRESETS[preset]
    mesh = scene.geometry[geometry_name]
    if not isinstance(mesh.visual, trimesh.visual.texture.TextureVisuals) or not isinstance(mesh.visual.material, trimesh.visual.material.PBRMaterial):
        raise ValueError('PBR texture visuals required')
    material = copy.deepcopy(mesh.visual.material)
    for key, value in settings.items():
        setattr(material, key, value)
    mesh.visual.material = material
    return scene
