import trimesh

scene = trimesh.load("Spirit_AV1.glb", force="scene")

print("Модель успешно загружена!")
print("Количество объектов:", len(scene.geometry))
print("Габариты модели:", scene.extents)

for name, mesh in scene.geometry.items():
    print(name, "| Вершин:", len(mesh.vertices))