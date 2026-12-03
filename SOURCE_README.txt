UDREAM 3D house sources (The 202 for Remington Rebuilds, The 850 for Horizon ADU)

Keep this folder layout. The .blend files load their textures by relative path
(//../../assets/tex/...), so houses/<house>/ must stay two levels below assets/.

houses/<house>/house.blend       the original house model: walls, floors, kitchen, baths,
                                 furniture, materials, interior lights and world (Blender 5.2)
houses/<house>/hero_scene.blend  exterior "blue hour" render scene: lighting, sky, grass,
                                 planting and path lights (made from house.blend)
houses/<house>/trees.blend,
houses/<house>/twigs.blend       the trees used around the house
houses/<house>/build.py, parts/, plan.py
                                 the Python that builds house.blend from the floor plan
                                 (plan.py holds the traced plan in metres)
houses/<house>/*_scene.py, *_render.py, *_post.py, stills_*.py
                                 render scene, render and post scripts for stills and covers
houses/horizon-850/art/          wall art pictures used in the 850
assets/<model>/                  furniture and decor models (glTF + textures), Poly Haven, CC0
assets/tex/                      PBR textures (diffuse, roughness, normal), Poly Haven, CC0
kit/scene/                       shared helpers (render, bake/export, cooktop, GPU setup)

Materials and lighting live inside the .blend files (73 lights in the 202). Some textures are
packed into the .blend; the rest load from assets/tex.
The walkable web tours (exported, baked) are separate: remington-202-walk.zip, horizon-850-walk.zip.
