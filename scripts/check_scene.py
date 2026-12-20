"""Verify release camera cuts and check the tracking camera's view through the bridge.

blender -b scenes/north-british-express.blend --python-exit-code 1 -P scripts/check_scene.py
"""
import json

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


# Locomotive-local points: door, chimney, steam dome, boiler jacket, cab,
# driver, running plate and headstock. All distances are in metres.
LANDMARKS = (
    (3.15, 0, 2.30), (2.54, 0, 3.93), (0.20, 0, 3.40),
    (1, -0.70, 2.24), (-2.98, -0.80, 3.10), (-1, -0.90, 0.92),
    (0.50, 0, 1.50), (3.80, -0.85, 1.12),
)


def nearby_steel(scene):
    scene.frame_set(275)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    steel = bpy.data.collections["Forth Bridge · steelwork and permanent way"]
    trees = []
    for obj in steel.all_objects:
        if obj.type != "MESH" or obj.hide_render:
            continue
        bounds = [obj.matrix_world @ Vector(p) for p in obj.bound_box]
        if min(p.x for p in bounds) > 210 or max(p.x for p in bounds) < -200:
            continue
        trees.append((BVHTree.FromObject(obj, depsgraph), obj.matrix_world.inverted()))
    return trees


def has_clear_view(eye, target, trees):
    for tree, inverse in trees:
        origin = inverse @ eye
        ray = (inverse @ target) - origin
        hit, _, _, _ = tree.ray_cast(origin, ray.normalized(), ray.length - 0.04)
        if hit is not None:
            return False
    return True


def check():
    scene = bpy.context.scene
    assert (scene.frame_start, scene.frame_end, scene.render.fps) == (1, 768, 24)
    markers = sorted(scene.timeline_markers, key=lambda m: m.frame)
    assert [m.frame for m in markers] == [1, 57, 145, 231, 333, 411, 477, 573, 617, 667]
    for marker in markers:
        scene.frame_set(marker.frame + 1)
        assert scene.camera == marker.camera, f"Wrong camera after frame {marker.frame}"
    images = [im for im in bpy.data.images if im.type == "IMAGE" and im.source == "FILE"]
    assert images and all(im.packed_file for im in images), "Missing packed scene image"
    train = bpy.data.objects["NBR • motion above the Forth"]
    trees = nearby_steel(scene)
    assert trees
    for frame in range(231, 333):
        scene.frame_set(frame)
        eye = scene.camera.matrix_world.translation
        assert abs(train.matrix_world.translation.x - (-109 + (frame - 145) * .48)) < .001
        for point in LANDMARKS:
            target = train.matrix_world @ Vector(point)
            assert has_clear_view(eye, target, trees), f"Steel obscures {point} at frame {frame}"
    print(json.dumps({
        "frames": scene.frame_end, "cuts": len(markers), "packed_images": len(images),
        "tracking_frames_checked": 102, "visible_landmarks_per_frame": len(LANDMARKS)
    }))


if __name__ == "__main__":
    check()
