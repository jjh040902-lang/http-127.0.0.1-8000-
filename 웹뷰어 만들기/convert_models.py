import bpy
import sys
from pathlib import Path


def reset_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials, bpy.data.images):
        for block in list(datablocks):
            datablocks.remove(block)


def import_model(source):
    if source.suffix.lower() == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(source))
    elif source.suffix.lower() == ".obj":
        bpy.ops.wm.obj_import(filepath=str(source))
    else:
        raise ValueError(f"Unsupported format: {source.suffix}")


def add_texture_nodes(color_path, normal_path=None, roughness_path=None):
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if not meshes:
        raise RuntimeError("No mesh objects were imported")

    material = bpy.data.materials.new(name="HeritageMaterial")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    principled = nodes.get("Principled BSDF")

    color_node = nodes.new("ShaderNodeTexImage")
    color_node.image = bpy.data.images.load(str(color_path), check_existing=True)
    color_node.image.colorspace_settings.name = "sRGB"
    links.new(color_node.outputs["Color"], principled.inputs["Base Color"])

    if normal_path and normal_path.exists():
        normal_texture = nodes.new("ShaderNodeTexImage")
        normal_texture.image = bpy.data.images.load(str(normal_path), check_existing=True)
        normal_texture.image.colorspace_settings.name = "Non-Color"
        normal_map = nodes.new("ShaderNodeNormalMap")
        normal_map.inputs["Strength"].default_value = 0.7
        links.new(normal_texture.outputs["Color"], normal_map.inputs["Color"])
        links.new(normal_map.outputs["Normal"], principled.inputs["Normal"])

    if roughness_path and roughness_path.exists():
        roughness_texture = nodes.new("ShaderNodeTexImage")
        roughness_texture.image = bpy.data.images.load(str(roughness_path), check_existing=True)
        roughness_texture.image.colorspace_settings.name = "Non-Color"
        links.new(roughness_texture.outputs["Color"], principled.inputs["Roughness"])
    else:
        principled.inputs["Roughness"].default_value = 0.72

    for mesh in meshes:
        mesh.data.materials.clear()
        mesh.data.materials.append(material)


def normalize_scene():
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.shade_smooth_by_angle()


def convert(source, destination, color, normal=None, roughness=None):
    reset_scene()
    import_model(source)
    add_texture_nodes(color, normal, roughness)
    normalize_scene()
    destination.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(destination),
        export_format="GLB",
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
    )
    print(f"EXPORTED: {destination}", flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    source_root = Path(args[0])
    output_root = Path(args[1])

    convert(
        source_root / "사람모양_Low.fbx",
        output_root / "models" / "person-1.glb",
        source_root / "서라벌_천년왕경_토우_001_서비스" / "T_AR10001_C.png",
        source_root / "서라벌_천년왕경_토우_001_서비스" / "T_AR10001_N.png",
        source_root / "서라벌_천년왕경_토우_001_서비스" / "T_AR10001_R.png",
    )
    convert(
        source_root / "사람모양 토우_Low.fbx",
        output_root / "models" / "person-2.glb",
        source_root / "서라벌_천년왕경_토우편_서비스" / "T_AR10004_C.png",
        source_root / "서라벌_천년왕경_토우편_서비스" / "T_AR10004_N.png",
        source_root / "서라벌_천년왕경_토우편_서비스" / "T_AR10004_R.png",
    )
    convert(
        source_root / "개모양 토우.obj",
        output_root / "models" / "dog.glb",
        source_root / "개모양_토우_원본" / "T_24AR0003_C.png",
        source_root / "개모양_토우_원본" / "T_24AR0003_N.png",
        source_root / "개모양_토우_원본" / "T_24AR0003_P.png",
    )
