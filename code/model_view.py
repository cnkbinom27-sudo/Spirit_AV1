import trimesh

scene = trimesh.load("Spirit_AV1.glb", force="scene")

print("Открытие 3D-модели Spirit AV-1")

scene.show()