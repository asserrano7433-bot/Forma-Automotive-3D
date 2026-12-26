"""Opaque matte clay material, without image textures."""
def apply_clay(scene):
    from trimesh.visual.texture import TextureVisuals
    from trimesh.visual.material import PBRMaterial
    import trimesh
    for mesh in scene.geometry.values():
        if isinstance(mesh,trimesh.Trimesh):
            mesh.visual=TextureVisuals(material=PBRMaterial(name='Forma Matte Clay',baseColorFactor=[160,160,160,255],metallicFactor=0.0,roughnessFactor=0.9,alphaMode='OPAQUE'))
    return scene
