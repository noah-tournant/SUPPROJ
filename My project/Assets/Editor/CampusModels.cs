using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;

// Modèles du campus faits dans Blender (Assets/Models/Campus, générés par blender/build_assets.py) et leur mise en place :
// - Model : l'objet visible (maillage + matériau commun CampusProps), sans collision ;
// - Solid : une boîte de collision invisible, de la taille du meuble ;
// - Shadow / WallFoot : ombres de contact au sol (le bâtiment n'a pas d'ombres temps réel).
// Repère des modèles : origine au sol, mètres. Meubles contre un mur et objets muraux : dos en z = 0, face vers -Z, donc
// yaw = direction dans laquelle regarde celui qui les voit de face (comme Sign et Display).
public static partial class CampusMapBuilder
{
    const string ModelsDir = "Assets/Models/Campus";
    const string ModelTextures = ModelsDir + "/Textures/";
    const float ShadowHeight = 0.02f; // juste au-dessus des sols des salles

    static readonly Dictionary<string, Mesh> meshes = new Dictionary<string, Mesh>();

    // Rectangles de sol de l'étage en cours (x0, x1, z0, z1) : pas d'ombre de mur au-dessus du vide
    static readonly List<Vector4> floors = new List<Vector4>();

    static Mesh LoadMesh(string model)
    {
        if (meshes.TryGetValue(model, out Mesh mesh) && mesh != null) return mesh;
        string path = ModelsDir + "/" + model + ".fbx";
        mesh = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Mesh>().FirstOrDefault();
        if (mesh == null) Debug.LogError("Modèle introuvable : " + path + " (relancer blender/build_assets.py)");
        meshes[model] = mesh;
        return mesh;
    }

    static GameObject Model(string model, Vector3 position, float yaw = 0f, string group = "Furniture", bool shadow = false, Vector3? scale = null)
    {
        var go = new GameObject(model);
        go.transform.SetParent(Group(group), false);
        go.transform.SetPositionAndRotation(position, Quaternion.Euler(0f, yaw, 0f));
        go.transform.localScale = scale ?? Vector3.one;
        Mesh mesh = LoadMesh(model);
        go.AddComponent<MeshFilter>().sharedMesh = mesh;
        go.AddComponent<MeshRenderer>().sharedMaterial = props;
        go.isStatic = true;
        if (shadow && mesh != null)
        {
            // Un peu plus large que l'objet, centrée dessous
            Bounds b = mesh.bounds;
            Vector3 center = position + Quaternion.Euler(0f, yaw, 0f) * new Vector3(b.center.x, 0f, b.center.z);
            Shadow(center, yaw, b.size.x + 0.3f, b.size.z + 0.3f, group);
        }
        return go;
    }

    // Boîte de collision invisible
    static GameObject Solid(string name, Vector3 center, Vector3 size, string group = "Furniture", float yaw = 0f)
    {
        var go = new GameObject(name + " Collider");
        go.transform.SetParent(Group(group), false);
        go.transform.SetPositionAndRotation(center, Quaternion.Euler(0f, yaw, 0f));
        go.AddComponent<BoxCollider>().size = size;
        go.isStatic = true;
        return go;
    }

    // Meuble posé au sol : modèle, ombre et boîte de collision de ses dimensions
    static GameObject Prop(string model, Vector3 position, float yaw = 0f, string group = "Furniture")
    {
        GameObject go = Model(model, position, yaw, group, true);
        Mesh mesh = LoadMesh(model);
        if (mesh != null)
            Solid(model, position + Quaternion.Euler(0f, yaw, 0f) * mesh.bounds.center, mesh.bounds.size, group, yaw);
        return go;
    }

    // Objet accroché à un mur (affiche, horloge, extincteur...) : point au sol sur la face du mur, pas de collision
    static void WallItem(string model, float x, float z, float yaw, float y = 0f) => Model(model, new Vector3(x, y, z), yaw, "Decor");

    static void Shadow(Vector3 position, float yaw, float sizeX, float sizeZ, string group) =>
        Ground("Shadow", position + Vector3.up * ShadowHeight, yaw, sizeX, sizeZ, contactShadow, group);

    static void Ground(string name, Vector3 position, float yaw, float sizeX, float sizeZ, Material material, string group)
    {
        Renderer r = Part(name, PrimitiveType.Quad, position, Quaternion.Euler(90f, yaw, 0f), new Vector3(sizeX, sizeZ, 1f), material, Group(group));
        r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
    }

    // Plinthe et ombre au pied d'un pan de mur (des deux côtés). bottomCenter / size : comme WallSegment
    static void WallFoot(Vector3 bottomCenter, Vector3 size)
    {
        if (wallGroup == "Stairs") return;
        const float plinthHeight = 0.12f, plinthDepth = 0.015f, shadowDepth = 0.45f;
        bool alongX = size.x > size.z;
        Vector3 extra = alongX ? new Vector3(0f, 0f, 2f * plinthDepth) : new Vector3(2f * plinthDepth, 0f, 0f);
        Part("Plinth", PrimitiveType.Cube, new Vector3(bottomCenter.x, plinthHeight / 2f, bottomCenter.z), Quaternion.identity,
            new Vector3(size.x, plinthHeight, size.z) + extra, plinth, Group(wallGroup));

        float length = alongX ? size.x : size.z;
        for (float yaw = alongX ? 0f : 90f; yaw < 360f; yaw += 180f)
        {
            Vector3 outward = Quaternion.Euler(0f, yaw, 0f) * Vector3.forward;
            Vector3 center = new Vector3(bottomCenter.x, ShadowHeight, bottomCenter.z) + outward * (WallThickness / 2f + shadowDepth / 2f);
            if (floors.Any(f => center.x > f.x && center.x < f.y && center.z > f.z && center.z < f.w))
                Ground("Wall Shadow", center, yaw, length, shadowDepth, wallShadow, wallGroup);
        }
    }

    // Sol d'un étage ou d'une salle, qui peut recevoir les ombres des murs (à construire avant les murs)
    static void FloorSlab(string name, float x0, float x1, float z0, float z1, float y, Material material)
    {
        Block(name, new Vector3((x0 + x1) / 2f, y, (z0 + z1) / 2f), new Vector3(x1 - x0, 0.1f, z1 - z0), material);
        floors.Add(new Vector4(x0, x1, z0, z1));
    }

    // Aménagement commun des salles de cours : horloge au-dessus du tableau, vidéoprojecteur, corbeille, et au fond
    // porte-manteaux et affiches. facingYaw : vers le tableau
    static void ClassroomDecor(Vector3 center, float facingYaw, float halfDepth, float halfWidth, int variant)
    {
        Quaternion rotation = Quaternion.Euler(0f, facingYaw, 0f);
        Vector3 forward = rotation * Vector3.forward, right = rotation * Vector3.right;
        Vector3 front = center + forward * (halfDepth - WallThickness / 2f), back = center - forward * (halfDepth - WallThickness / 2f);
        WallItem("WallClock", front.x, front.z, facingYaw);
        Model("Projector", center + forward * (halfDepth - 3.2f) + Vector3.up * (WallHeight - 0.05f), facingYaw, "Ceiling");
        Model("Bin", front - forward * 0.35f + right * (halfWidth - 0.45f), 0f, "Decor", true);

        string[] items = { "Poster" + (variant % 4 + 1), "CoatRack", "Poster" + ((variant + 1) % 4 + 1) };
        for (int i = 0; i < items.Length; i++)
        {
            Vector3 p = back + right * ((i - 1) * 1.25f);
            WallItem(items[i], p.x, p.z, facingYaw + 180f);
        }
    }

    // ---------- Import ----------

    // Réglages d'import des FBX et des textures. Appliqués ici (et pas par un AssetPostprocessor) pour qu'ils soient bons
    // même si Unity a importé les fichiers avant d'avoir compilé les scripts ; ne réimporte que ce qui doit changer
    static void PrepareModels()
    {
        meshes.Clear();
        foreach (string guid in AssetDatabase.FindAssets("t:Model", new[] { ModelsDir }))
        {
            var importer = AssetImporter.GetAtPath(AssetDatabase.GUIDToAssetPath(guid)) as ModelImporter;
            if (importer == null || importer.materialImportMode == ModelImporterMaterialImportMode.None) continue;
            importer.materialImportMode = ModelImporterMaterialImportMode.None;
            importer.animationType = ModelImporterAnimationType.None;
            importer.importAnimation = importer.importCameras = importer.importLights = importer.importBlendShapes = false;
            importer.importTangents = ModelImporterTangents.None;
            importer.SaveAndReimport();
        }

        // Repère de référence : le battant de porte va de x = -1 à 0, le frigo est du côté z < 0 et mesure 1,85 m
        Mesh leaf = LoadMesh("DoorLeaf"), fridge = LoadMesh("Fridge");
        if (leaf != null && fridge != null &&
            (Mathf.Abs(leaf.bounds.center.x + 0.5f) > 0.05f || fridge.bounds.center.z > -0.3f || Mathf.Abs(fridge.bounds.size.y - 1.85f) > 0.05f))
            Debug.LogError($"Orientation ou échelle inattendue des modèles : porte {leaf.bounds}, frigo {fridge.bounds}. Vérifier l'export FBX (blender/campus_lib.py).");
    }

    enum TextureUse { Color, Data, Normal }

    static Texture2D ModelTexture(string name, TextureUse use, bool repeat, bool compressed = true)
    {
        string path = ModelTextures + name + ".png";
        var importer = AssetImporter.GetAtPath(path) as TextureImporter;
        if (importer == null)
        {
            Debug.LogError("Texture introuvable : " + path + " (relancer blender/build_assets.py)");
            return null;
        }
        TextureImporterType type = use == TextureUse.Normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
        TextureWrapMode wrap = repeat ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
        TextureImporterCompression compression = compressed ? TextureImporterCompression.CompressedHQ : TextureImporterCompression.Uncompressed;
        bool sRGB = use == TextureUse.Color;
        if (importer.textureType != type || importer.wrapMode != wrap || importer.textureCompression != compression
            || importer.sRGBTexture != sRGB || importer.anisoLevel != 4)
        {
            importer.textureType = type;
            importer.sRGBTexture = sRGB;
            importer.wrapMode = wrap;
            importer.textureCompression = compression;
            importer.alphaIsTransparency = false;
            importer.mipmapEnabled = true;
            importer.filterMode = FilterMode.Trilinear;
            importer.anisoLevel = 4;
            importer.SaveAndReimport();
        }
        return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
    }

    static Material MaterialAsset(string name, string shaderName)
    {
        string path = MaterialsDir + "/" + name + ".mat";
        Shader shader = Shader.Find(shaderName);
        var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (mat == null)
        {
            mat = new Material(shader);
            AssetDatabase.CreateAsset(mat, path);
        }
        mat.shader = shader;
        EditorUtility.SetDirty(mat);
        return mat;
    }

    static Material PropsMaterial()
    {
        Material mat = MaterialAsset("CampusProps", "Campus/Props");
        mat.SetTexture("_MainTex", ModelTexture("CampusPalette", TextureUse.Color, false, false));
        mat.SetTexture("_MaskTex", ModelTexture("CampusPaletteMask", TextureUse.Data, false, false));
        return mat;
    }

    static Material ShadowMaterial(string name)
    {
        Material mat = MaterialAsset(name, "Campus/Shadow");
        mat.SetTexture("_MainTex", ModelTexture(name, TextureUse.Data, false, false));
        return mat;
    }

    // Mur ou sol : textures <name> et <name>_N répétées tous les tiling mètres (shader Campus/Triplanar)
    static Material SurfaceMaterial(string materialName, string texture, float tiling, float smoothness, Color color)
    {
        Material mat = MaterialAsset(materialName, "Campus/Triplanar");
        mat.enableInstancing = true;
        mat.color = color;
        mat.SetTexture("_MainTex", ModelTexture(texture, TextureUse.Color, true));
        mat.SetTexture("_BumpMap", ModelTexture(texture + "_N", TextureUse.Normal, true));
        mat.SetFloat("_Tiling", tiling);
        mat.SetFloat("_Glossiness", smoothness);
        return mat;
    }
}
