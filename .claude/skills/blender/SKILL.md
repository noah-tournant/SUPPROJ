---
name: blender
description: Créer, modifier ou vérifier les modèles 3D du campus (meubles, portes, façades, rue, textures) avec Blender, en arrière-plan par scripts Python ou en direct par le serveur MCP « blender ». À utiliser dès qu'on parle de Blender, de FBX, d'un asset de la carte ou de son style visuel.
---

# Blender pour la carte du campus

Tous les objets de la carte viennent de scripts Python (`blender/`), exportés dans `My project/Assets/Models/Campus/`, puis posés par `My project/Assets/Editor/Campus*.cs`. Pour un changement durable, modifier les scripts : une retouche faite à la main dans Blender ou sur un FBX est perdue à la génération suivante.

## Générer (sans ouvrir Blender)

Blender 5.3 est installé par Steam : `D:\SteamLibrary\steamapps\common\Blender\blender.exe`.

```bash
B=/d/SteamLibrary/steamapps/common/Blender/blender.exe
"$B" -b --factory-startup --python blender/build_assets.py -- --only DeskStudent,Sofa --no-textures  # quelques modèles
"$B" -b --factory-startup --python blender/build_assets.py -- --textures                             # textures
"$B" -b --factory-startup --python blender/build_assets.py -- --part 0/4 --no-textures                       # un quart du tout (lancer 0 à 3 en parallèle)
"$B" -b --factory-startup --python blender/preview.py -- <dossier temporaire>/planche.png --only Sofa # image de contrôle
```

Toujours regarder l'image de contrôle après une modification. Ne jamais fermer une fenêtre Blender ouverte par l'utilisateur.

| Fichier | Contenu |
|---|---|
| `campus_lib.py` | formes de base (`Model.box`, `cushion`, `cyl`, `tube`, `lathe`...), palette, occlusion, export |
| `assets_rooms.py` / `assets_life.py` | intérieur / objets de vie et rue |
| `surfaces.py` | textures répétées des murs et des sols |

## Conventions

- Écrire en coordonnées Unity : mètres, Y vers le haut, Z devant. L'export convertit.
- Origine au sol. Meuble contre un mur ou objet mural : dos en z = 0, face vers -Z. Chaises face à +Z.
- Un seul matériau (`CampusProps`) : les couleurs viennent de la palette, l'occlusion de la couleur de sommet. Pas de texture par objet.
- Style : low-poly soigné, arêtes chanfreinées, couleurs unies, comme les personnages CityPeople. Repères : chaise 1 000 à 2 000 triangles, immeuble moins de 9 000.
- Garder les dimensions des modèles de bureau : `deskWidth`, `deskDepth`, `deskHeight` dans `CampusMapBuilder.cs` placent les sièges, numérotés en réseau.

## Poser un objet dans la carte (`CampusModels.cs`)

`Prop` : modèle + ombre + collision. `Model` : visuel seul. `Solid` : collision seule. `WallItem` : objet accroché. `yaw` d'un objet mural = direction du regard de celui qui le voit de face.

Ensuite, dans Unity : **Tools > Multijoueur > Créer le menu et la scène de jeu**. Cela réécrit `Game.unity` et `MainMenu.unity` : les retouches manuelles de ces scènes sont perdues.

## En direct (MCP)

Le serveur `blender` est déclaré dans `.mcp.json`. Pour s'en servir :

1. Dans Blender : Edit > Preferences > Add-ons, cocher « MCP for Blender ». Le serveur local démarre seul (port 9876).
2. Dans Claude Code : `/mcp`, et approuver `blender` la première fois.
3. Commencer par `get_scene_info`, puis `execute_blender_code` et `look`.

`execute_blender_code` agit sur le fichier ouvert de l'utilisateur : faire enregistrer avant, ne pas vider sa scène. Utile pour essayer une forme ; reporter ensuite le résultat dans `blender/`. Les outils `generate_*`, `search_assets` et `render_cloud` passent par des services en ligne : demander avant.
