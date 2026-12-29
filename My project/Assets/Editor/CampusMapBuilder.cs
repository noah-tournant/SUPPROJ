using System.Linq;
using UnityEditor;
using UnityEngine;

// Carte de la scène de jeu : rez-de-chaussée (étage 0) du campus SUPINFO Lille, d'après le plan plan/Sans titre.png.
// Le nord du plan est +Z, la rue Colson est au sud (z < 0), 1 unité = 1 m.
// Les positions du plan sont relevées en "unités plan" (~0,06 m par pixel du dessin) puis multipliées par Scale :
// changer Scale agrandit ou rétrécit tout le bâtiment (les meubles, les portes et la hauteur des murs ne changent pas,
// les salles se remplissent avec plus ou moins de bureaux).
//
//  plan 30 ┌──────────┬────────┬──────────────┬──────────┬────────┐  (salles du fond : RoomDepth m de profondeur)
//          │ Stockage │ tables │   Salle S.01 │  Bureau  │  S.03  │
//  plan 25 ├──────────┘        └──────[]──────┴───[]─────┴──[]────┤
//          │ Escalier │      Salle de pause            │          │
//  plan~20 │          │  ┌─────────┐ ┌────[]─────────────────────┤
//          │          │  │Toilettes│ │                           │
//  plan 13 │ Comptoir │  └─────────┘ []        Amphithéâtre      │
//          │      Hall d'entrée      │                   estrade │
//  plan 7  └──┤entrée├───────────────┴───────────────────────────┘
//                           RUE COLSON (zone d'apparition)
//       plan x -2                  plan x 16.3                  plan x 34
//
// Les portes WoodDoors (S.01, Bureau, S.03 et les deux de l'amphi) sont pilotées par le réseau (SyncedDoor) :
// seul l'admin peut les ouvrir. Chaque chaise de bureau est un siège (Seat). Les bureaux des élèves ont un écran de PC,
// et les tableaux / le grand écran de l'amphi un écran (ScreenDisplay) : tous affichent le partage de l'organisateur.
// Les objets visibles sont des modèles faits dans Blender (dossier blender/), chargés et posés par CampusModels.cs.
// Appelé par Tools > Multijoueur > Créer le menu et la scène de jeu.
public static partial class CampusMapBuilder
{
    const string MaterialsDir = "Assets/Materials/Map";
    const string ThirdParty = "Assets/ThirdParty/";
    const string DoorPrefab = ThirdParty + "WoodDoors/Prefab/Wood/Door_1/Door_1_Venge.prefab";
    // Modèles de bureaux (Assets/Models/Campus) et leur emprise au sol
    const string DeskWhite = "DeskStudent", DeskBlack = "DeskTeacher", DeskBlue = "DeskOffice";
    const float deskWidth = 1.8720621f, deskDepth = 1.04878f, deskHeight = 0.76f;
    const float ChairGap = 0.35f; // espace entre le bord du bureau et la chaise

    const float WallHeight = 3.2f; // hauteur des murs = hauteur du plafond
    const float WallThickness = 0.2f;
    const float Floor1Y = WallHeight + 0.2f; // altitude du sol de l'étage 1 (dalle de 20 cm sur les murs du rez-de-chaussée)

    // ---------- Plan de l'étage 0 ----------
    const float Scale = 2f; // mètres par unité plan

    // Enveloppe du bâtiment
    const float MinX = Scale * -2f, MaxX = Scale * 34f;
    const float FrontZ = Scale * 8.5f;                          // façade rue Colson
    const float EntranceX = 0f, EntranceWidth = 4.8f;
    // Rangée du fond : Stockage (fermé) | grande table | S.01 | Bureau | S.03
    const float BackRowZ = ToiletsZ1 + CorridorWidth;
    const float CorridorWidth = 6f;                             // couloir entre l'amphi / les toilettes et les salles du fond
    const float RoomDepth = 10f;                                // profondeur des salles du fond (mètres)
    const float BackZ = BackRowZ + RoomDepth;                   // mur du fond
    const float StorageX1 = Scale * 5f, StorageZ0 = 46f;
    const float NookX0 = -0.2f;                                 // fond (à l'ouest) du coin repas, entre l'escalier et le stockage
    const float S01X0 = Scale * 10.3f, S01X1 = Scale * 20.5f;
    const float OfficeX1 = Scale * 27.9f;
    // Comptoir d'accueil et mur derrière lui
    const float CounterZ = 24f, CounterWallZ = 26.5f;
    // Escalier (vers l'étage 1) et comptoir d'accueil, contre le mur ouest
    const float StairsX1 = Scale * 4.6f, StairsZ0 = 30.5f, StairsZ1 = 40.1f; // les étages 1 et 4 suivent la cage
    // Bloc toilettes et amphithéâtre (le mur x = AmphiX0 est partagé)
    const float ToiletsX0 = 16.3f, ToiletsZ0 = 26f, ToiletsZ1 = 36.6f;
    const float AmphiX0 = 27.4f, AmphiZ1 = ToiletsZ1; // toilettes et amphi alignés le long du couloir
    const float StageDepth = Scale * 4f;
    // Rue
    const float SidewalkZ0 = 10f, RoadZ0 = 2f; // les joueurs apparaissent sur le trottoir (NetworkGameManager.spawnCenter)

    // Positions des portes (centre le long du mur)
    const float S01DoorX = Scale * 15.7f, OfficeDoorX = Scale * 23f, S03DoorX = Scale * 30.5f;
    const float AmphiSideDoorZ = Scale * 11.5f, AmphiTopDoorX = Scale * 17.8f;

    // Espacement du mobilier (ne dépend pas de Scale)
    const float ClassRowSpacing = 4.4f; // entre deux rangées de bureaux collés
    const float AmphiRowSpacing = 2.5f, AmphiSeatSpacing = 2.1f, AmphiAisle = 2.4f;

    static Transform root;
    static string wallGroup = "Building";
    static Material wall, hallFloor, roomFloor, stage, accent, monitor, display, tile, road, sidewalk, marking, ceiling, stone, plinth, signText, glass;
    static Material props, contactShadow, wallShadow; // modèles Blender et ombres au sol (CampusModels)
    static float doorWidth, doorHeight;
    static int doorCount, seatCount;

    public static void Build()
    {
        Begin("Campus");

        BuildShell();
        BuildHall();
        BuildStairs();
        BuildToilets();
        BuildAmphitheater();
        BuildBreakRoom();
        BuildStorage();
        BuildClassroom("Salle S.01", S01X0, S01X1);
        BuildOffice();
        BuildClassroom("Salle S.03", OfficeX1, MaxX);
        BuildStreet();
        BuildPlants();
        BuildCeiling();

        var level = root.gameObject.AddComponent<FloorLevel>();
        level.level = 0;
        level.baseHeight = 0f;
        Finish();
    }

    // Début de construction d'un étage : racine, matériaux, mesures des portes et des bureaux.
    // firstFloor = false : les portes et sièges continuent la numérotation de l'étage précédent (même scène, même réseau)
    static void Begin(string rootName, bool firstFloor = true)
    {
        root = new GameObject(rootName).transform;
        wallGroup = "Building";
        if (firstFloor)
        {
            doorCount = 0;
            seatCount = 0;
        }
        floors.Clear();
        PrepareModels();
        CreateMaterials();
        MeasureDoor();
    }

    // Fin de construction : matériau des écritures, pas d'ombres, lumière ambiante
    static void Finish()
    {
        // La texture de la police peut changer en jeu : le matériau des écritures la suit
        var signs = Group("Signs").gameObject.AddComponent<SignText>();
        signs.material = signText;
        signs.font = MenuStyle.Font;

        // Aucune ombre dans le bâtiment : ni portée par les murs et le mobilier, ni reçue (intérieur uniformément éclairé) ;
        // les immeubles de la rue gardent les leurs
        Transform street = Group("Street");
        foreach (Renderer r in root.GetComponentsInChildren<Renderer>(true))
        {
            if (r.transform.IsChildOf(street)) continue;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
        }

        // Décor immobile regroupé en gros maillages (static batching) : beaucoup moins d'appels de rendu.
        // Pas les portes ni les battants d'ascenseur (ils bougent), les écrans (images changées en jeu) ni les écritures (TextMesh)
        Transform doors = Group("Doors");
        foreach (Renderer r in root.GetComponentsInChildren<Renderer>(true))
        {
            if (r.transform.IsChildOf(doors) || r.GetComponentInParent<ScreenDisplay>() != null || r.GetComponent<TextMesh>() != null
                || r.GetComponentInParent<ElevatorStop>() != null)
                continue;
            GameObjectUtility.SetStaticEditorFlags(r.gameObject, StaticEditorFlags.BatchingStatic);
        }

        // Lumière ambiante forte et venant de partout : les faces des murs à contre-jour restent claires (pas de murs noirs)
        RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
        RenderSettings.ambientSkyColor = new Color(0.82f, 0.84f, 0.88f);
        RenderSettings.ambientEquatorColor = new Color(0.74f, 0.75f, 0.78f);
        RenderSettings.ambientGroundColor = new Color(0.6f, 0.6f, 0.62f);
    }

    // ---------- Murs, sols, portes ----------

    static (float, float, float) DoorGap(float center) => (center, doorWidth, doorHeight);

    // Vitres : ouverture entre l'allège et le haut de la fenêtre, avec un vitrage transparent (qui bloque le passage)
    const float WindowWidth = 2.4f, WindowSill = 0.35f, WindowTop = WallHeight - 0.3f;

    // Centres des vitres d'une salle entre x0 et x1 sur son mur de couloir, de part et d'autre de sa porte
    static float[] WindowsAround(float x0, float x1, float doorX)
    {
        const float wallMargin = 0.8f, doorMargin = 1.3f, spacing = WindowWidth + 0.8f;
        var centers = new System.Collections.Generic.List<float>();
        foreach (var (a, b) in new[] { (x0 + wallMargin, doorX - doorMargin), (doorX + doorMargin, x1 - wallMargin) })
            if (b - a >= WindowWidth)
                centers.AddRange(Spread(a + WindowWidth / 2f, b - WindowWidth / 2f, spacing));
        return centers.ToArray();
    }

    // Allège + vitrage dans une ouverture de mur le long de X (le linteau est fait par WallAlongX)
    static void Window(float x, float z)
    {
        Block("Window Sill", new Vector3(x, WindowSill / 2f, z), new Vector3(WindowWidth, WindowSill, WallThickness), wall);
        WallFoot(new Vector3(x, 0f, z), new Vector3(WindowWidth, WindowSill, WallThickness));
        Model("WindowFrame", new Vector3(x, 0f, z), 0f, "Building");
        Block("Window Glass", new Vector3(x, (WindowSill + WindowTop) / 2f, z), new Vector3(WindowWidth, WindowTop - WindowSill, 0.03f), glass);
    }
    static (float, float, float) Opening(float center, float width) => (center, width, WallHeight);

    static void BuildShell()
    {
        FloorSlab("Floor", MinX, MaxX, FrontZ, BackZ, -0.04f, hallFloor);

        // Enveloppe : façade avec l'entrée (sans porte) côté rue Colson
        WallAlongX("Wall Front", FrontZ, MinX, MaxX, Opening(EntranceX, EntranceWidth));
        WallAlongX("Wall Back", BackZ, MinX, MaxX);
        WallAlongZ("Wall West", MinX, FrontZ, BackZ);
        WallAlongZ("Wall East", MaxX, FrontZ, BackZ);

        // Rangée du fond : stockage (fermé), puis (après le coin des distributeurs) S.01, bureau, S.03
        WallAlongX("Wall Storage", StorageZ0, MinX, StorageX1); // stockage fermé (BuildStorage)
        WallAlongZ("Wall Storage E", StorageX1, StorageZ0, BackZ);
        WallAlongZ("Wall Nook W", NookX0, StairsZ1, StorageZ0); // fond du coin repas (fermé derrière)
        // Mur des salles du fond sur le couloir : portes + grandes vitres (on voit dans S.01, le bureau et S.03)
        var roomWindows = new[] { (S01X0, S01X1, S01DoorX), (S01X1, OfficeX1, OfficeDoorX), (OfficeX1, MaxX, S03DoorX) }
            .SelectMany(r => WindowsAround(r.Item1, r.Item2, r.Item3)).ToArray();
        WallAlongX("Wall Rooms", BackRowZ, S01X0, MaxX,
            new[] { DoorGap(S01DoorX), DoorGap(OfficeDoorX), DoorGap(S03DoorX) }
                .Concat(roomWindows.Select(x => (x, WindowWidth, WindowTop))).ToArray());
        foreach (float x in roomWindows) Window(x, BackRowZ);
        WallAlongZ("Wall S.01 W", S01X0, BackRowZ, BackZ);
        WallAlongZ("Wall S.01 E", S01X1, BackRowZ, BackZ);
        WallAlongZ("Wall S.03 W", OfficeX1, BackRowZ, BackZ);

        // Amphithéâtre : porte côté hall (mur ouest) et porte côté salle de pause (mur nord)
        WallAlongZ("Wall Amphi W", AmphiX0, FrontZ, AmphiZ1, DoorGap(AmphiSideDoorZ));
        WallAlongX("Wall Amphi N", AmphiZ1, AmphiX0, MaxX, DoorGap(AmphiTopDoorX));

        Door(new Vector3(S01DoorX, 0f, BackRowZ), 0f, "Salle S.01");
        Door(new Vector3(OfficeDoorX, 0f, BackRowZ), 0f, "Bureau");
        Door(new Vector3(S03DoorX, 0f, BackRowZ), 0f, "Salle S.03");
        Door(new Vector3(AmphiX0, 0f, AmphiSideDoorZ), 90f, "Amphithéâtre");
        Door(new Vector3(AmphiTopDoorX, 0f, AmphiZ1), 180f, "Amphithéâtre"); // on entre vers le sud

        Facades();

        // Portique d'entrée, et enseigne posée au bord de l'auvent pour être lisible depuis le trottoir
        const float signY = WallHeight + 0.7f, signZ = FrontZ - 1.5f;
        Model("EntrancePortal", new Vector3(EntranceX, 0f, FrontZ), 0f, "Building", false, new Vector3(EntranceWidth / 6f, 1f, 1f)); // modèle de 6 m
        Block("Facade Sign", new Vector3(EntranceX, signY, signZ), new Vector3(EntranceWidth + 1.4f, 1.1f, 0.25f), accent);
        Sign("SUPINFO", new Vector3(EntranceX, signY, signZ - 0.15f), 0.75f, Color.white);
    }

    // Habillage extérieur du rez-de-chaussée : travées de briques avec fenêtres, sur la rue et les deux côtés
    static void Facades()
    {
        const float bay = 4f, portalHalf = EntranceWidth / 2f + 0.3f, face = WallThickness / 2f;
        void Bays(Vector3 a, Vector3 b, float yaw)
        {
            float length = Vector3.Distance(a, b);
            int count = Mathf.Max(1, Mathf.RoundToInt(length / bay));
            for (int i = 0; i < count; i++)
                Model("FacadeBay", Vector3.Lerp(a, b, (i + 0.5f) / count), yaw, "Facade", false, new Vector3(length / count / bay, 1f, 1f));
        }
        Bays(new Vector3(EntranceX + portalHalf, 0f, FrontZ - face), new Vector3(MaxX + face, 0f, FrontZ - face), 0f);
        // Sur les côtés, seulement après les immeubles voisins (9 m de profondeur)
        Bays(new Vector3(MinX - face, 0f, FrontZ + 10f), new Vector3(MinX - face, 0f, BackZ), 90f);
        Bays(new Vector3(MaxX + face, 0f, FrontZ + 10f), new Vector3(MaxX + face, 0f, BackZ), -90f);
        // Pan trop étroit pour une travée, à gauche de l'entrée
        const float x0 = MinX - face, x1 = EntranceX - portalHalf;
        Part("Facade Pillar", PrimitiveType.Cube, new Vector3((x0 + x1) / 2f, 1.7f, FrontZ - face - 0.04f), Quaternion.identity,
            new Vector3(x1 - x0, 3.4f, 0.08f), stone, Group("Facade"));
        UpperFacade();
    }

    // Les quatre étages au-dessus de la façade, vus depuis la rue. Décor du rez-de-chaussée : affiché à la première personne,
    // et en vue du dessus seulement quand le joueur est dehors (dedans, il cacherait l'intérieur)
    static void UpperFacade()
    {
        Transform group = Group("Upper Facade");
        var visibility = group.gameObject.AddComponent<FirstPersonOnly>();
        visibility.maxLevel = 0;
        visibility.showFromOutside = true;
        visibility.buildingMin = new Vector2(MinX, FrontZ);
        visibility.buildingMax = new Vector2(MaxX, BackZ);
        const float bay = 4f, face = WallThickness / 2f, x0 = MinX - face, x1 = MaxX + face, top = 17.95f;
        int count = Mathf.RoundToInt((x1 - x0) / bay);
        float width = (x1 - x0) / count;
        for (int i = 0; i < count; i++)
            Model("FacadeUpper", new Vector3(x0 + (i + 0.5f) * width, 0f, FrontZ - face), 0f, "Upper Facade", false, new Vector3(width / bay, 1f, 1f));
        // Murs de côté, visibles au-dessus des immeubles voisins, et toit
        foreach (float x in new[] { x0 + 0.05f, x1 - 0.05f })
            Part("Upper Side", PrimitiveType.Cube, new Vector3(x, (Floor1Y + top) / 2f, (FrontZ + BackZ) / 2f), Quaternion.identity,
                new Vector3(0.1f, top - Floor1Y, BackZ - FrontZ), stone, group);
        // Masqué dans la scène enregistrée, comme les plafonds ; FirstPersonOnly l'affiche en jeu
        foreach (Renderer r in group.GetComponentsInChildren<Renderer>()) r.enabled = false;
    }

    // Mur le long de X (à z fixe), avec des ouvertures (centre x, largeur, hauteur). Au-dessus d'une ouverture
    // moins haute que le mur, un linteau complète le mur.
    // Les murs vont d'un peu sous le sol (WallBottom) jusque sous le sol de l'étage du dessus (WallTop) : ceux d'un étage
    // rejoignent ceux de l'étage du dessous sans fente, même dans la cage d'escalier où il n'y a pas de dalle ;
    // le plafond reste à WallHeight
    const float WallTop = Floor1Y - 0.08f, WallBottom = -0.1f;

    static void WallAlongX(string name, float z, float x0, float x1, params (float center, float width, float height)[] gaps)
    {
        // Prolongé jusqu'à la face extérieure des murs perpendiculaires (sinon il manque un coin à chaque angle) ;
        // 1 mm de moins pour ne pas scintiller avec leur face
        const float corner = WallThickness / 2f - 0.001f;
        float x = x0 - corner;
        x1 += corner;
        foreach (var gap in gaps.OrderBy(g => g.center))
        {
            float left = gap.center - gap.width / 2f, right = gap.center + gap.width / 2f;
            WallSegment(name, new Vector3((x + left) / 2f, 0f, z), new Vector3(left - x, WallTop, WallThickness));
            if (gap.height < WallTop)
                Block(name + " Lintel", new Vector3(gap.center, (gap.height + WallTop) / 2f, z),
                    new Vector3(gap.width, WallTop - gap.height, WallThickness), wall, wallGroup);
            x = right;
        }
        WallSegment(name, new Vector3((x + x1) / 2f, 0f, z), new Vector3(x1 - x, WallTop, WallThickness));
    }

    // Mur le long de Z (à x fixe), mêmes ouvertures que WallAlongX (centre z, largeur, hauteur)
    static void WallAlongZ(string name, float x, float z0, float z1, params (float center, float width, float height)[] gaps)
    {
        float z = z0;
        foreach (var gap in gaps.OrderBy(g => g.center))
        {
            float low = gap.center - gap.width / 2f, high = gap.center + gap.width / 2f;
            WallSegment(name, new Vector3(x, 0f, (z + low) / 2f), new Vector3(WallThickness, WallTop, low - z));
            if (gap.height < WallTop)
                Block(name + " Lintel", new Vector3(x, (gap.height + WallTop) / 2f, gap.center),
                    new Vector3(WallThickness, WallTop - gap.height, gap.width), wall, wallGroup);
            z = high;
        }
        WallSegment(name, new Vector3(x, 0f, (z + z1) / 2f), new Vector3(WallThickness, WallTop, z1 - z));
    }

    // Pan de mur plein : de WallBottom à la hauteur donnée
    static void WallSegment(string name, Vector3 bottomCenter, Vector3 size)
    {
        if (size.x <= 0.01f || size.z <= 0.01f) return;
        WallFoot(bottomCenter, size);
        size.y -= WallBottom;
        Block(name, bottomCenter + Vector3.up * (WallBottom + size.y / 2f), size, wall, wallGroup);
    }

    // Taille du cadre de porte, pour découper les murs à la bonne largeur
    static void MeasureDoor()
    {
        var door = (GameObject)PrefabUtility.InstantiatePrefab(Load(DoorPrefab));
        Bounds b = WorldBounds(door);
        doorWidth = b.size.x;
        doorHeight = b.size.y;
        Object.DestroyImmediate(door);
    }

    // Porte réseau. yaw = direction dans laquelle on entre (0 : vers +Z, 90 : vers +X, 180 : vers -Z) ; le nom est affiché côté extérieur.
    // La porte s'ouvre vers celui qui entre, ou vers l'intérieur de la salle si opensInside (porte retournée)
    static void Door(Vector3 position, float yaw, string label, bool opensInside = false)
    {
        float doorYaw = opensInside ? yaw + 180f : yaw;
        // Le prefab WoodDoors donne le mécanisme (gonds, script, sons, collisions) ; battant et cadre viennent de Blender
        GameObject prefab = Load(DoorPrefab);
        if (prefab == null) return;
        var door = (GameObject)PrefabUtility.InstantiatePrefab(prefab, Group("Doors"));
        PrefabUtility.UnpackPrefabInstance(door, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        door.transform.SetPositionAndRotation(position, Quaternion.Euler(0f, doorYaw, 0f));
        Transform leaf = door.transform.Find("Door"), frame = door.transform.Find("Frame");
        leaf.Find("Knob").gameObject.SetActive(false); // la poignée fait partie du modèle
        leaf.GetComponent<MeshFilter>().sharedMesh = LoadMesh("DoorLeaf");
        leaf.GetComponent<MeshRenderer>().sharedMaterials = new[] { props };
        frame.GetComponent<MeshRenderer>().enabled = false; // garde sa collision
        Model("DoorFrame", position, doorYaw, "Doors");
        Transform pane = Part("Door Glass", PrimitiveType.Cube, Vector3.zero, Quaternion.identity, Vector3.one, glass, leaf).transform;
        pane.localPosition = new Vector3(-0.69f, 1.45f, 0.018f);
        pane.localRotation = Quaternion.identity;
        pane.localScale = new Vector3(0.22f, 0.8f, 0.008f);
        var synced = door.AddComponent<SyncedDoor>();
        synced.index = doorCount++;
        synced.label = label;

        // Son de porte en 3D : entendu seulement à proximité
        foreach (var source in door.GetComponentsInChildren<AudioSource>())
        {
            source.spatialBlend = 1f;
            source.maxDistance = 18f;
            source.rolloffMode = AudioRolloffMode.Linear;
            source.playOnAwake = false;
        }

        // Nom de la salle au-dessus de la porte, côté couloir
        Vector3 outside = Quaternion.Euler(0f, yaw, 0f) * Vector3.back * (WallThickness / 2f + 0.02f);
        Sign(label.ToUpperInvariant(), position + outside + Vector3.up * (doorHeight + WallHeight) / 2f, 0.16f, WallText, yaw);
    }

    // Objets de taille size collés les uns aux autres, autant que possible dans [from, to], centrés
    static float[] Glued(float from, float to, float size)
    {
        int count = Mathf.Max(1, Mathf.FloorToInt((to - from) / size));
        float start = (from + to) / 2f - (count - 1) * size / 2f;
        return Enumerable.Range(0, count).Select(i => start + i * size).ToArray();
    }

    // Positions régulièrement espacées dans [from, to] (au moins une, centrée si la place manque)
    static float[] Spread(float from, float to, float spacing)
    {
        int count = Mathf.Max(1, Mathf.FloorToInt((to - from) / spacing) + 1);
        float start = (from + to) / 2f - (count - 1) * spacing / 2f;
        return Enumerable.Range(0, count).Select(i => start + i * spacing).ToArray();
    }

    // ---------- Pièces ----------

    // Hall d'entrée : comptoir d'accueil à gauche de l'entrée, mur avec affichage derrière
    static void BuildHall()
    {
        const float counterX0 = MinX + 0.2f, counterX1 = Scale * 3.6f, counterZ = CounterZ, shelfZ = CounterWallZ;
        float counterCenter = (counterX0 + counterX1) / 2f;
        Model("ReceptionCounter", new Vector3(counterCenter, 0f, counterZ), 0f, "Hall", true);
        Solid("Counter", new Vector3(counterCenter, 0.56f, counterZ), new Vector3(counterX1 - counterX0, 1.12f, 0.8f), "Hall");
        // Mur derrière le comptoir, sur toute la hauteur, depuis le mur ouest
        WallAlongX("Wall Counter", shelfZ, MinX, counterX1 + 0.6f);
        float shelfWall = shelfZ - WallThickness / 2f;
        WallItem("NoticeBoard", counterCenter - 0.9f, shelfWall, 0f);
        WallItem("Poster1", counterCenter + 0.8f, shelfWall, 0f);
        WallItem("WallClock", counterCenter, shelfWall, 0f);

        // Banc pouf en U dans le hall, à droite (près du mur de l'amphi) : les deux bras collés au mur de façade,
        // le fond du U côté intérieur (ouvert vers la façade)
        const float poufDepth = 0.8f, poufLength = 6f, poufArm = 2.4f;
        float poufX1 = AmphiX0 - WallThickness / 2f - 4.5f, poufX0 = poufX1 - poufLength;
        float poufZ0 = FrontZ + WallThickness / 2f;
        foreach (float x in new[] { poufX0 + poufDepth / 2f, poufX1 - poufDepth / 2f })
            Prop("BenchArm", new Vector3(x, 0f, poufZ0 + poufArm / 2f), 0f, "Hall");
        Prop("BenchBack", new Vector3((poufX0 + poufX1) / 2f, 0f, poufZ0 + poufArm + poufDepth / 2f), 0f, "Hall");

        // Murs du hall : toilettes (au nord) et amphi (à l'est)
        const float toiletsWall = ToiletsZ0 - WallThickness / 2f, amphiWall = AmphiX0 - WallThickness / 2f;
        WallItem("Poster2", ToiletsX0 + 2f, toiletsWall, 0f);
        WallItem("Poster4", ToiletsX0 + 3.1f, toiletsWall, 0f);
        WallItem("NoticeBoard", ToiletsX0 + 5.5f, toiletsWall, 0f);
        Prop("RecyclingBins", new Vector3(ToiletsX0 + 8f, 0f, toiletsWall), 0f, "Hall");
        WallItem("Extinguisher", ToiletsX0 + 9.5f, toiletsWall, 0f);
        WallItem("Poster3", amphiWall, FrontZ + 2.2f, 90f);
        WallItem("Poster1", amphiWall, FrontZ + 3.3f, 90f);
        WallItem("Radiator", amphiWall, ToiletsZ0 - 1.2f, 90f);
    }

    // Escalier en deux volées côte à côte avec un demi-tour (180°) sur un palier au fond (nord), répété à chaque étage
    // (même cage, les volées empilées) : on entre par le sud dans la moitié ouest, palier plat au pied, on monte vers le nord,
    // demi-tour sur le palier, on monte vers le sud par la moitié est jusqu'au palier plat du haut, au niveau de l'étage :
    // on y tourne vers l'est pour entrer dans l'étage, ou on traverse vers l'ouest pour continuer à monter.
    // Chaque tronçon est affiché sur les deux étages qu'il relie (AlwaysVisible).
    const float StairsLandingDepth = 3f, StairsFlatDepth = 2f;
    const int StairsStepsPerFlight = 8;
    const float StairsX0 = MinX + WallThickness / 2f, StairsInnerX1 = StairsX1 - WallThickness / 2f;
    const float StairsMidX = (StairsX0 + StairsInnerX1) / 2f;
    const float StairsMidLandingZ0 = StairsZ1 - WallThickness / 2f - StairsLandingDepth;
    const float StairsFlightZ0 = StairsZ0 + StairsFlatDepth;    // fin des paliers plats du bas et du haut

    static void BuildStairs()
    {
        wallGroup = "Stairs";
        WallAlongZ("Wall Stairs E", StairsX1, StairsZ0, StairsZ1);
        WallAlongX("Wall Stairs N", StairsZ1, MinX, StairsX1);
        WallAlongZ("Wall Stairs Mid", StairsMidX, StairsZ0, StairsMidLandingZ0); // entre les volées, depuis l'entrée
        wallGroup = "Building";
        StairsRun(0f, true, 0, 1);

        // Panneau à l'entrée, sur la face sud du palier du haut
        Sign("ESCALIER", new Vector3((StairsMidX + StairsInnerX1) / 2f, 1.6f, StairsZ0 - 0.02f), 0.2f, WallText);
    }

    // Un tronçon d'escalier d'un étage au suivant, dont le pied est à l'altitude locale baseY, dans le groupe "Stairs"
    // de l'étage en cours (affiché des étages minLevel à maxLevel). solid : marches pleines jusqu'au sol (rez-de-chaussée) ;
    // sinon dalles, pour laisser passer sous le tronçon du dessous, avec un palier bas qui rejoint le palier d'arrivée.
    static void StairsRun(float baseY, bool solid, int minLevel, int maxLevel)
    {
        Transform group = Group("Stairs");
        var range = group.GetComponent<AlwaysVisible>();
        if (range == null) range = group.gameObject.AddComponent<AlwaysVisible>();
        range.minLevel = minLevel;
        range.maxLevel = maxLevel;

        const float slab = 0.25f;
        float rise = Floor1Y / (2 * StairsStepsPerFlight + 2); // paliers du milieu et du haut = une marche chacun
        float run = (StairsMidLandingZ0 - StairsFlightZ0) / StairsStepsPerFlight;
        float upX0 = StairsX0, upX1 = StairsMidX - WallThickness / 2f, backX0 = StairsMidX + WallThickness / 2f, backX1 = StairsInnerX1;

        void Tread(string name, float x0, float x1, float z0, float z1, float top)
        {
            float bottom = solid ? 0f : Mathf.Max(0f, top - slab);
            Block(name, new Vector3((x0 + x1) / 2f, baseY + (top + bottom) / 2f, (z0 + z1) / 2f),
                new Vector3(x1 - x0, top - bottom, z1 - z0), stone, "Stairs");
        }

        for (int i = 0; i < StairsStepsPerFlight; i++)
        {
            float z = StairsFlightZ0 + run * i;                 // volée 1 : vers le nord, depuis le palier du bas
            Tread("Step A" + (i + 1), upX0, upX1, z, z + run, rise * (i + 1));
            z = StairsMidLandingZ0 - run * (i + 1);             // volée 2 : vers le sud, après le palier du milieu
            Tread("Step B" + (i + 1), backX0, backX1, z, z + run, rise * (StairsStepsPerFlight + 2 + i));
        }
        Tread("Landing", StairsX0, StairsInnerX1, StairsMidLandingZ0, StairsZ1 - WallThickness / 2f, rise * (StairsStepsPerFlight + 1));
        // Marches en bois et mains courantes posées sur les blocs (modèle aux dimensions d'une volée)
        Model("StairFlight", new Vector3((upX0 + upX1) / 2f, baseY, StairsFlightZ0), 0f, "Stairs");
        Model("StairFlight", new Vector3((backX0 + backX1) / 2f, baseY + rise * (StairsStepsPerFlight + 1), StairsMidLandingZ0), 180f, "Stairs");
        // Palier plat du haut, au niveau du sol de l'étage suivant
        Tread("Landing Top", backX0, backX1, StairsZ0, StairsFlightZ0, Floor1Y);
        if (!solid)
        {
            // Palier plat du bas (au-dessus de l'entrée du tronçon du dessous), relié au palier d'arrivée de ce dessous
            Block("Landing Bottom", new Vector3((upX0 + backX0) / 2f, baseY - slab / 2f, (StairsZ0 + StairsFlightZ0) / 2f),
                new Vector3(backX0 - upX0, slab, StairsFlatDepth), stone, "Stairs");
            // Mur entre les deux volées
            Block("Wall Stairs Mid", new Vector3(StairsMidX, baseY + (WallBottom + WallTop) / 2f, (StairsFlightZ0 + StairsMidLandingZ0) / 2f),
                new Vector3(WallThickness, WallTop - WallBottom, StairsMidLandingZ0 - StairsFlightZ0), wall, "Stairs");
        }
    }

    // Toilettes : entrée sans porte côté hall (mur ouest), surmontée d'un linteau avec le nom, lavabos au nord, cabines le long du mur côté amphi
    static void BuildToilets()
    {
        float x1 = AmphiX0, z1 = ToiletsZ1;
        FloorSlab("Toilets Floor", ToiletsX0, x1, ToiletsZ0, z1, -0.035f, tile);
        const float entranceZ = Scale * 14.3f, entranceWidth = Scale * 2f;
        WallAlongZ("Wall Toilets W", ToiletsX0, ToiletsZ0, z1, (entranceZ, entranceWidth, doorHeight),
            (ElevatorZ, ElevatorOpening, ElevatorOpeningHeight));
        WallAlongX("Wall Toilets S", ToiletsZ0, ToiletsX0, x1);
        WallAlongX("Wall Toilets N", z1, ToiletsX0, x1);
        // Le mur est est le mur ouest de l'amphi (BuildShell)
        Model("Passage", new Vector3(ToiletsX0, 0f, entranceZ), 90f, "Building", false, new Vector3(entranceWidth / 2f, 1f, 1f));

        Sign("TOILETTES", new Vector3(ToiletsX0 - WallThickness / 2f - 0.02f, (doorHeight + WallHeight) / 2f, entranceZ), 0.18f, WallText, 90f);

        // Ascenseur dans le coin nord-ouest de la pièce, porte sur le couloir ouest
        BuildElevator();

        // Lavabos + miroirs le long du mur sud (à droite en entrant), loin des cabines
        const float southFace = ToiletsZ0 + WallThickness / 2f;
        SinkRow(new Vector3(ToiletsX0 + 0.6f, 0f, southFace), new Vector3(ToiletsX0 + 5.6f, 0f, southFace), 180f);
        WallItem("HandDryer", ToiletsX0 + WallThickness / 2f, ToiletsZ0 + 5.8f, -90f);
        WallItem("HandDryer", ToiletsX0 + WallThickness / 2f, ToiletsZ0 + 6.6f, -90f);

        // Cabines de 1,6 m x 2 m le long du mur est
        int stalls = Mathf.FloorToInt((z1 - ToiletsZ0) / StallWidth);
        Stalls(new Vector3(x1 - WallThickness / 2f, 0f, ToiletsZ0 + stalls * StallWidth / 2f), 90f, stalls);
    }

    // Lavabos et miroirs côte à côte de a à b, sur la face d'un mur (yaw : vers le mur)
    static void SinkRow(Vector3 a, Vector3 b, float yaw)
    {
        float length = Vector3.Distance(a, b);
        int count = Mathf.Max(1, Mathf.RoundToInt(length));
        for (int i = 0; i < count; i++)
            Model("SinkUnit", Vector3.Lerp(a, b, (i + 0.5f) / count), yaw, "Toilets", false, new Vector3(length / count, 1f, 1f));
        Vector3 center = (a + b) / 2f - Quaternion.Euler(0f, yaw, 0f) * Vector3.forward * 0.25f;
        Solid("Sinks", center + Vector3.up * 0.45f, new Vector3(length, 0.9f, 0.5f), "Toilets", yaw);
        Shadow(center, yaw, length + 0.2f, 0.8f, "Toilets");
    }

    // Rangée de cabines : cloisons, façade avec porte entrouverte, cuvette. wallCenter : milieu de la rangée sur la face
    // du mur du fond ; yaw : vers ce mur
    const float StallWidth = 1.6f, StallDepth = 2f;

    static void Stalls(Vector3 wallCenter, float yaw, int count)
    {
        Quaternion rotation = Quaternion.Euler(0f, yaw, 0f);
        Vector3 At(float along, float depth) => wallCenter + rotation * new Vector3(along, 0f, -depth);
        for (int i = 0; i <= count; i++)
        {
            float edge = (i - count / 2f) * StallWidth;
            Model("StallPartition", At(edge, 0f), yaw, "Toilets");
            Solid("Stall Wall", At(edge, StallDepth / 2f) + Vector3.up, new Vector3(0.06f, 2f, StallDepth), "Toilets", yaw);
            if (i == count) break;
            float middle = edge + StallWidth / 2f;
            Model("StallFront", At(middle, StallDepth - 0.02f), yaw, "Toilets");
            Model("Toilet", At(middle, 0f), yaw, "Toilets", true);
            Solid("Toilet", At(middle, 0.35f) + Vector3.up * 0.4f, new Vector3(0.42f, 0.8f, 0.6f), "Toilets", yaw);
        }
    }

    // Cage d'ascenseur : un carré dans le coin nord-ouest des toilettes, portes sur le couloir ouest (ouverture dans BuildToilets)
    const float ElevatorDepth = 3f, ElevatorWidth = 3.4f; // en x (vers l'est) et en z
    const float ElevatorX1 = ToiletsX0 + ElevatorDepth, ElevatorZ0 = ToiletsZ1 - ElevatorWidth;
    const float ElevatorZ = ToiletsZ1 - ElevatorWidth / 2f; // centre des portes
    const float ElevatorOpening = 1.6f, ElevatorOpeningHeight = 2.1f;

    static void BuildElevator()
    {
        WallAlongX("Wall Elevator S", ElevatorZ0, ToiletsX0, ElevatorX1);
        WallAlongZ("Wall Elevator E", ElevatorX1, ElevatorZ0, ToiletsZ1);
        var face = new Vector3(ToiletsX0 - WallThickness / 2f, 0f, ElevatorZ);
        ElevatorShaftRoof(face, -90f, ElevatorWidth, ElevatorDepth);
        ElevatorDoors(face, -90f, 0, 0, "RDC", "Accueil, amphi, salles S.01 et S.03");

        // Affiches sur le mur nord des toilettes, côté couloir du fond
        const float postersX = (ToiletsX0 + AmphiX0) / 2f, wallZ = ToiletsZ1 + WallThickness / 2f;
        WallItem("Poster3", postersX - 1.6f, wallZ, 180f);
        WallItem("NoticeBoard", postersX, wallZ, 180f);
        WallItem("Poster1", postersX + 1.6f, wallZ, 180f);
    }

    // Toit de la cage autour de la cabine : la cabine reste ouverte dessus, pour s'y voir en vue du dessus.
    // face, yaw : comme ElevatorDoors ; width x depth : taille de la cage, murs compris
    static void ElevatorShaftRoof(Vector3 face, float yaw, float width, float depth)
    {
        const float cabinHalf = 1f, cabinBack = 2f;
        Quaternion rotation = Quaternion.Euler(0f, yaw, 0f);
        void Lid(float x0, float x1, float z0, float z1)
        {
            if (x1 - x0 < 0.02f || z1 - z0 < 0.02f) return;
            Part("Elevator Roof", PrimitiveType.Cube, face + rotation * new Vector3((x0 + x1) / 2f, WallHeight + 0.05f, -(z0 + z1) / 2f),
                rotation, new Vector3(x1 - x0, 0.1f, z1 - z0), wall, Group("Building"));
        }
        Lid(-width / 2f, -cabinHalf, WallThickness, depth);
        Lid(cabinHalf, width / 2f, WallThickness, depth);
        Lid(-cabinHalf, cabinHalf, cabinBack, depth);
    }

    // Portes d'ascenseur utilisables (ElevatorStop) : encadrement en acier, deux battants coulissants, cabine où l'on entre, panneau.
    // face : centre de la porte sur la face du mur, au sol ; yaw : direction du couloir (vers l'extérieur de la cabine)
    static void ElevatorDoors(Vector3 face, float yaw, int level, int number, string label, string description)
    {
        const float leafWidth = 0.8f, leafHeight = 2.1f;
        Quaternion rotation = Quaternion.Euler(0f, yaw, 0f);
        var stopGo = new GameObject("Elevator " + label);
        stopGo.transform.SetParent(Group("Elevators"), false);
        stopGo.transform.SetPositionAndRotation(face, rotation);

        Transform Piece(string model, Vector3 local)
        {
            GameObject piece = Model(model, Vector3.zero, 0f, "Elevators");
            piece.isStatic = false;
            piece.transform.SetParent(stopGo.transform, false);
            piece.transform.localPosition = local;
            return piece.transform;
        }
        Piece("ElevatorFrame", Vector3.zero);
        Piece("ElevatorCabin", Vector3.zero);
        void Collide(float x0, float x1, float y0, float y1, float z0, float z1)
        {
            var solid = stopGo.AddComponent<BoxCollider>();
            solid.center = new Vector3((x0 + x1) / 2f, (y0 + y1) / 2f, (z0 + z1) / 2f);
            solid.size = new Vector3(x1 - x0, y1 - y0, z1 - z0);
        }
        foreach (float side in new[] { -1f, 1f })
        {
            Collide(side * 1.21f - 0.41f, side * 1.21f + 0.41f, 0f, leafHeight + 0.1f, 0f, 0.08f); // panneaux du couloir
            Collide(side * 1.05f - 0.1f, side * 1.05f + 0.1f, 0f, 2.3f, -2.05f, -WallThickness);   // côtés de la cabine
        }
        Collide(-1.1f, 1.1f, 0f, 2.3f, -2.15f, -1.95f); // fond de la cabine
        // Les battants coulissent derrière les panneaux latéraux du modèle
        var leaves = new Transform[2];
        for (int i = 0; i < 2; i++)
            leaves[i] = Piece("ElevatorLeaf", new Vector3((i == 0 ? -1f : 1f) * leafWidth / 2f, leafHeight / 2f, 0.05f));
        Sign("ASCENSEUR  ·  " + label.ToUpperInvariant(), face + rotation * new Vector3(0f, (leafHeight + WallHeight) / 2f + 0.05f, 0.03f),
            0.16f, WallText, yaw + 180f);

        var stop = stopGo.AddComponent<ElevatorStop>();
        stop.level = level;
        stop.number = number;
        stop.label = label;
        stop.description = description;
        stop.leaves = leaves;
        stop.leafWidth = leafWidth;
    }

    // Amphithéâtre : estrade + grand écran contre le mur est, rangées de bureaux tournées vers l'est avec une allée au centre
    static void BuildAmphitheater()
    {
        float centerZ = (FrontZ + AmphiZ1) / 2f;
        FloorSlab("Amphi Floor", AmphiX0, MaxX, FrontZ, AmphiZ1, -0.035f, roomFloor);
        Block("Stage", new Vector3(MaxX - StageDepth / 2f, 0.125f, centerZ), new Vector3(StageDepth - WallThickness, 0.25f, AmphiZ1 - FrontZ - WallThickness), stage);
        Part("Stage Edge", PrimitiveType.Cube, new Vector3(MaxX - StageDepth + WallThickness / 2f, 0.23f, centerZ), Quaternion.identity,
            new Vector3(0.05f, 0.05f, AmphiZ1 - FrontZ - WallThickness), monitor, Group("Building"));
        Prop("Lectern", new Vector3(MaxX - StageDepth + 1.4f, 0.25f, centerZ - 5f), -90f);

        // Grand écran de 12 m, enceintes de chaque côté
        float wallX = MaxX - WallThickness / 2f;
        const float screenY = 1.9f; // assez haut pour être vu du fond de la salle
        Model("AmphiScreen", new Vector3(wallX, 0f, centerZ), 90f);
        Sign("SUPINFO", new Vector3(wallX - 0.07f, screenY + 0.2f, centerZ), 0.5f, Color.white, 90f);
        Sign("AMPHITHÉÂTRE", new Vector3(wallX - 0.07f, screenY - 0.35f, centerZ), 0.2f, new Color(1f, 1f, 1f, 0.8f), 90f);
        Display("Screen Display", new Vector3(wallX - 0.1f, screenY, centerZ), 90f, 1.7f, true);

        Desk(DeskBlack, new Vector3(MaxX - StageDepth / 2f, 0.25f, centerZ), -90f, 1);

        // Mur du fond et radiateurs des murs latéraux
        const float back = AmphiX0 + WallThickness / 2f;
        WallItem("Poster2", back, centerZ + 4f, -90f);
        WallItem("CoatRack", back, centerZ + 2f, -90f);
        WallItem("CoatRack", back, centerZ + 0.7f, -90f);
        WallItem("Extinguisher", back, centerZ - 1.5f, -90f);
        foreach (float x in Spread(AmphiX0 + 6f, MaxX - StageDepth - 2f, 5f))
        {
            WallItem("Radiator", x, FrontZ + WallThickness / 2f, 180f);
            if (Mathf.Abs(x - AmphiTopDoorX) > 1.6f) WallItem("Radiator", x, AmphiZ1 - WallThickness / 2f, 0f);
        }

        // Bureaux en demi-cercles autour de l'estrade, comme un théâtre romain (sol plat) : arcs de plus en plus grands
        // centrés sur le bord de l'estrade, chaque bureau tourné vers le centre, allée dans l'axe de l'estrade.
        var center = new Vector2(MaxX - StageDepth, centerZ);
        // 6 arcs : le premier à 6,4 m de l'estrade, le dernier à 18,9 m (couloir libre devant les entrées)
        const float firstRadius = 6.4f, maxAngle = 80f, deskMargin = 1.1f; // deskMargin : place de la chaise derrière
        const int arcs = 6;
        float halfWidth = (AmphiZ1 - FrontZ) / 2f - WallThickness / 2f - 1.2f;
        for (int arc = 0; arc < arcs; arc++)
        {
            float radius = firstRadius + arc * AmphiRowSpacing;
            float step = AmphiSeatSpacing / radius * Mathf.Rad2Deg;
            int perSide = Mathf.FloorToInt(maxAngle / step);
            var seats = new System.Collections.Generic.List<(int i, Vector3 position, float yaw)>();
            for (int i = -perSide; i <= perSide; i++)
            {
                float angle = i * step * Mathf.Deg2Rad;
                var position = new Vector3(center.x - radius * Mathf.Cos(angle), 0f, center.y + radius * Mathf.Sin(angle));
                float offset = position.z - center.y;
                if (Mathf.Abs(offset) < AmphiAisle / 2f + 0.5f) continue;                       // allée centrale
                if (Mathf.Abs(offset) + deskMargin * Mathf.Abs(Mathf.Sin(angle)) > halfWidth) continue; // trop près des murs
                Vector3 toCenter = new Vector3(center.x, 0f, center.y) - position;
                seats.Add((i, position, Mathf.Atan2(toCenter.x, toCenter.z) * Mathf.Rad2Deg));
            }
            // Pas de bureau au bout de chaque arc (trop serré contre les murs nord et sud)
            int lastLeft = seats.Where(s => s.i < 0).Select(s => s.i).DefaultIfEmpty(0).Min();
            int lastRight = seats.Where(s => s.i > 0).Select(s => s.i).DefaultIfEmpty(0).Max();
            foreach (var seat in seats)
                if (seat.i != lastLeft && seat.i != lastRight)
                    Desk(DeskWhite, seat.position, seat.yaw, arc + seat.i, true, "ChairVisitor");
        }
    }

    // Salle de pause : espace ouvert (passage libre) entre l'escalier / les toilettes et la rangée de salles du fond.
    // Renfoncement entre le stockage et S.01 : grande table ronde au centre, tables rectangulaires collées entre elles
    // contre le mur de S.01, et une rangée de tables collées contre le mur du stockage
    static void BuildBreakRoom()
    {
        const float roundDiameter = 4f, tableLength = 1.8f, tableDepth = 0.9f;
        float centerX = (StorageX1 + S01X0) / 2f, centerZ = (BackRowZ + BackZ) / 2f;
        RoundTable(new Vector3(centerX, 0f, centerZ), roundDiameter);
        Sign("SALLE DE PAUSE", new Vector3(centerX, 2f, BackZ - WallThickness / 2f - 0.02f), 0.24f, WallText);

        // Contre le mur ouest de S.01 : tables tournées de 90° (le long du mur)
        float wallX = S01X0 - WallThickness / 2f - tableDepth / 2f;
        foreach (float z in Glued(BackRowZ + 0.5f, BackZ - 1f, tableLength))
            RectTable(new Vector3(wallX, 0f, z), tableDepth, tableLength);

        // Au fond, derrière la table ronde : à gauche des frigos, puis des tables collées contre le mur avec un micro-ondes
        float backZ = BackZ - WallThickness / 2f - tableDepth / 2f;
        float[] backX = Glued(StorageX1 + WallThickness / 2f + 0.3f, wallX - tableDepth / 2f - 0.2f, tableLength);
        const int fridgeTables = 2; // places de table prises par les frigos
        const float fridgeWidth = 0.85f;
        float fridgesX0 = backX[0] - tableLength / 2f, fridgesX1 = backX[fridgeTables - 1] + tableLength / 2f;
        foreach (float x in Glued(fridgesX0, fridgesX1, fridgeWidth))
            Fridge(new Vector3(x, 0f, BackZ - WallThickness / 2f), fridgeWidth);
        foreach (float x in backX.Skip(fridgeTables))
        {
            RectTable(new Vector3(x, 0f, backZ), tableLength, tableDepth);
            Microwave(new Vector3(x, 0.75f, backZ + 0.1f));
        }

        // Coin repas : tables contre le mur du stockage, et en face, contre le mur de l'escalier, 2 tables collées avec 4 chaises
        float storageZ = StorageZ0 - WallThickness / 2f - tableDepth / 2f;
        foreach (float x in Glued(NookX0 + 0.3f, StorageX1 - 0.4f, tableLength))
            RectTable(new Vector3(x, 0f, storageZ), tableLength, tableDepth);
        CoffeeMachine(new Vector3(NookX0 + 1.2f, 0.75f, storageZ + 0.15f));
        float eatZ = StairsZ1 + WallThickness / 2f + tableDepth / 2f;
        const float eatX = (NookX0 + StairsX1) / 2f;
        foreach (float x in new[] { eatX - tableLength / 2f, eatX + tableLength / 2f })
        {
            RectTable(new Vector3(x, 0f, eatZ), tableLength, tableDepth);
            foreach (float side in new[] { -0.45f, 0.45f })
                Chair("ChairVisitor", new Vector3(x + side, 0f, eatZ + tableDepth / 2f + ChairGap), 180f, 0.75f);
        }

        // Distributeurs, tri et affiches contre le mur nord de l'amphi, tournés vers la salle de pause
        const float amphiWall = AmphiZ1 + WallThickness / 2f;
        Prop("VendingMachine", new Vector3(AmphiTopDoorX + 4f, 0f, amphiWall), 180f, "Break Room");
        Prop("VendingMachine", new Vector3(AmphiTopDoorX + 5.05f, 0f, amphiWall), 180f, "Break Room");
        Prop("WaterCooler", new Vector3(AmphiTopDoorX + 6.1f, 0f, amphiWall), 180f, "Break Room");
        Prop("RecyclingBins", new Vector3(AmphiTopDoorX + 7.5f, 0f, amphiWall), 180f, "Break Room");
        WallItem("Extinguisher", AmphiTopDoorX + 1.6f, amphiWall, 180f);
        string[] posters = { "Poster4", "Poster1", "NoticeBoard", "Poster3", "Poster2" };
        for (int i = 0; i < posters.Length; i++) WallItem(posters[i], AmphiTopDoorX + 12f + i * 3.4f, amphiWall, 180f);
        WallItem("Poster3", StorageX1 + WallThickness / 2f, centerZ - 1f, -90f);
        WallItem("Poster2", StorageX1 + WallThickness / 2f, centerZ + 0.2f, -90f);
        WallItem("ExitSign", StairsX1 + WallThickness / 2f, StairsZ0 + 4f, -90f, 2.6f);
    }

    // Frigo dos au mur (wallPosition = face du mur, frigo vers le sud)
    static void Fridge(Vector3 wallPosition, float width)
    {
        const float height = 1.85f, depth = 0.7f;
        Model("Fridge", wallPosition, 0f, "Break Room", true);
        Solid("Fridge", wallPosition + new Vector3(0f, height / 2f, -depth / 2f), new Vector3(width - 0.03f, height, depth), "Break Room");
    }

    // Appareils posés sur une table (position = milieu du dessous), tournés vers le sud
    static void Microwave(Vector3 position) => Tabletop("Microwave", position);
    static void CoffeeMachine(Vector3 position) => Tabletop("CoffeeMachine", position);

    static void Tabletop(string model, Vector3 position)
    {
        Model(model, position, 0f, "Break Room");
        Shadow(position - Vector3.up * (ShadowHeight - 0.004f), 0f, 0.65f, 0.55f, "Break Room");
    }

    // Table rectangulaire de 1,8 x 0,9 m, long côté le long de X ou de Z
    static void RectTable(Vector3 position, float sizeX, float sizeZ)
    {
        const float height = 0.75f;
        Model("Table", position, sizeZ > sizeX ? 90f : 0f, "Break Room", true);
        Solid("Table", position + Vector3.up * height / 2f, new Vector3(sizeX, height, sizeZ), "Break Room");
    }

    // Table ronde de 4 m ou 1,6 m, collision (cylindre) sur toute la surface du plateau
    static void RoundTable(Vector3 position, float diameter)
    {
        const float height = 0.75f;
        Model(diameter > 2f ? "RoundTableBig" : "RoundTableSmall", position, 0f, "Break Room");
        Shadow(position, 0f, diameter * 0.85f, diameter * 0.85f, "Break Room"); // carrée : ne doit pas dépasser du rond

        var solid = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
        solid.name = "Round Table Collider";
        solid.transform.SetParent(Group("Break Room"), false);
        solid.transform.position = position + Vector3.up * height / 2f;
        solid.transform.localScale = new Vector3(diameter, height / 2f, diameter); // cylindre Unity : 2 m de haut
        Object.DestroyImmediate(solid.GetComponent<Collider>());
        solid.AddComponent<MeshCollider>().convex = true;
        Object.DestroyImmediate(solid.GetComponent<MeshRenderer>());
        solid.isStatic = true;
    }

    // Salle de stockage : vide et fermée (pas de porte), un plafond la cache depuis la vue du dessus
    static void BuildStorage()
    {
        Block("Storage Ceiling", new Vector3((MinX + StorageX1) / 2f, WallHeight + 0.05f, (StorageZ0 + BackZ) / 2f),
            new Vector3(StorageX1 - MinX + WallThickness, 0.1f, BackZ - StorageZ0 + WallThickness), wall);
        Block("Nook Ceiling", new Vector3((MinX + NookX0) / 2f, WallHeight + 0.05f, (StairsZ1 + StorageZ0) / 2f),
            new Vector3(NookX0 - MinX + WallThickness, 0.1f, StorageZ0 - StairsZ1 + WallThickness), wall);
    }

    // Bureau administratif entre S.01 et S.03 (on entre par le sud) :
    // 2 bureaux collés contre le mur de droite (est, dos au mur), et au fond 2 paires de bureaux collés, tournées vers la porte
    static void BuildOffice()
    {
        float centerZ = (BackRowZ + BackZ) / 2f;
        FloorSlab("Office Floor", S01X1, OfficeX1, BackRowZ, BackZ, -0.035f, roomFloor);

        // Mur ouest : photocopieur, classeurs, étagère ; horloge et tableau d'affichage au fond
        const float west = S01X1 + WallThickness / 2f, north = BackZ - WallThickness / 2f, middleX = (S01X1 + OfficeX1) / 2f;
        Prop("Printer", new Vector3(west, 0f, BackRowZ + 2f), -90f);
        Prop("FilingCabinet", new Vector3(west, 0f, BackRowZ + 3f), -90f);
        Prop("FilingCabinet", new Vector3(west, 0f, BackRowZ + 3.55f), -90f);
        Prop("Bookshelf", new Vector3(west, 0f, BackRowZ + 5f), -90f);
        WallItem("WallClock", middleX, north, 0f);
        WallItem("NoticeBoard", middleX, north, 0f);

        float[] pairZ = { centerZ - deskWidth / 2f, centerZ + deskWidth / 2f };
        int variant = 0;

        // Contre le mur est : on tourne le dos au mur (dossier des chaises contre le mur), on regarde vers l'ouest
        const float chairDepth = 0.6f;
        float wallDeskX = OfficeX1 - WallThickness / 2f - chairDepth - ChairGap - deskDepth / 2f;
        foreach (float z in pairZ)
            Desk(DeskBlue, new Vector3(wallDeskX, 0f, z), -90f, variant++);

        // Au fond de la salle, face à la porte : 2 paires de bureaux collés, on y est assis tourné vers l'entrée (sud)
        float backZ = BackZ - WallThickness / 2f - 1.7f;
        float[] pairsX = { S01X1 + 2.5f + deskWidth, wallDeskX - deskDepth / 2f - 1.5f - deskWidth };
        foreach (float pairX in pairsX)
        foreach (float side in new[] { -0.5f, 0.5f })
            Desk(DeskBlue, new Vector3(pairX + side * deskWidth, 0f, backZ), 180f, variant++);
    }

    // Salle de cours entre x0 et x1 dans la rangée du fond : porte au sud, tableau sur le mur ouest,
    // rangées de bureaux collés les uns aux autres, tournées vers le tableau (vers l'ouest)
    static void BuildClassroom(string label, float x0, float x1)
    {
        float centerX = (x0 + x1) / 2f, z0 = BackRowZ, z1 = BackZ, centerZ = (z0 + z1) / 2f;
        FloorSlab(label + " Floor", x0, x1, z0, z1, -0.035f, roomFloor);

        float wallX = x0 + WallThickness / 2f;
        float boardHeight = Mathf.Min(1.4f, (z1 - z0) / 4.5f);
        Board(new Vector3(wallX, 0f, centerZ), -90f, Mathf.Min(BoardWidth, z1 - z0 - 2f));
        ClassroomDecor(new Vector3(centerX, 0f, centerZ), -90f, (x1 - x0) / 2f, (z1 - z0) / 2f, (int)x0);
        foreach (float x in Spread(x0 + 3f, x1 - 2f, 4f)) WallItem("Radiator", x, z1 - WallThickness / 2f, 0f);
        Sign(label.ToUpperInvariant(), new Vector3(wallX + 0.07f, 1.45f, centerZ), 0.22f, new Color(1f, 1f, 1f, 0.85f), -90f);
        // Le partage de l'organisateur s'affiche sur le tableau (par-dessus le nom de la salle)
        Display(label + " Board Display", new Vector3(wallX + 0.1f, 1.45f, centerZ), -90f, boardHeight, true);

        // Bureau du prof devant le tableau, tourné vers les élèves
        Desk(DeskBlack, new Vector3(x0 + 2.2f, 0f, centerZ), 90f, 2);

        // Rangées (à x fixe) de bureaux collés, en laissant le passage devant la porte (mur sud)
        float rowZ0 = z0 + 2f, rowZ1 = z1 - 1.2f;
        int perRow = Mathf.Max(1, Mathf.FloorToInt((rowZ1 - rowZ0) / deskWidth));
        float[] rowsX = Spread(x0 + 4.4f, x1 - 1.4f, ClassRowSpacing);
        for (int row = 0; row < rowsX.Length; row++)
        for (int i = 0; i < perRow; i++)
        {
            float z = (rowZ0 + rowZ1) / 2f + (i - (perRow - 1) / 2f) * deskWidth;
            Desk(DeskWhite, new Vector3(rowsX[row], 0f, z), -90f, row + i, true);
        }
    }

    // Tableau de 1,5 m de haut (modèle de 6 m, étiré à la largeur voulue). wallPoint : au sol, sur la face du mur ; yaw : vers le mur
    const float BoardWidth = 6f;

    static void Board(Vector3 wallPoint, float yaw, float width) =>
        Model("Blackboard", wallPoint, yaw, "Furniture", false, new Vector3(width / BoardWidth, 1f, 1f));

    // Rue Colson devant la façade (zone d'apparition des joueurs autour de l'origine) et immeubles voisins
    static void BuildStreet()
    {
        const float streetX0 = MinX - 38f, streetX1 = MaxX + 30f;
        float streetCenter = (streetX0 + streetX1) / 2f, streetLength = streetX1 - streetX0;
        Block("Sidewalk", new Vector3(streetCenter, -0.03f, (SidewalkZ0 + FrontZ) / 2f), new Vector3(streetLength, 0.08f, FrontZ - SidewalkZ0), sidewalk);
        Block("Road", new Vector3(streetCenter, -0.035f, (RoadZ0 + SidewalkZ0) / 2f), new Vector3(streetLength, 0.08f, SidewalkZ0 - RoadZ0), road);
        for (float x = streetX0 + 2f; x < streetX1; x += 6f)
            Block("Road Marking", new Vector3(x, 0.006f, (RoadZ0 + SidewalkZ0) / 2f), new Vector3(3f, 0.01f, 0.15f), marking);

        void Curb(float z) => Part("Curb", PrimitiveType.Cube, new Vector3(streetCenter, 0f, z), Quaternion.identity,
            new Vector3(streetLength, 0.05f, 0.3f), stone, Group("Street"));
        Curb(SidewalkZ0);
        Curb(RoadZ0);

        // Trottoir d'en face, puis immeubles bord à bord des deux côtés de la rue : en face, et de part et d'autre du campus
        const float farSidewalk = 3f;
        Block("Far Sidewalk", new Vector3(streetCenter, -0.03f, RoadZ0 - farSidewalk / 2f), new Vector3(streetLength, 0.08f, farSidewalk), sidewalk);
        string[] buildings = { "BuildingA", "BuildingB", "BuildingC", "BuildingD" };
        // De from vers to (le long de X) ; yaw 0 : façades vers +Z, 180 : vers -Z
        void Row(float from, float to, float z, float yaw, int first)
        {
            float direction = Mathf.Sign(to - from), edge = from;
            for (int i = first; (to - edge) * direction > 0f; i++)
            {
                Mesh mesh = LoadMesh(buildings[i % buildings.Length]);
                if (mesh == null) return;
                float left = yaw == 0f ? mesh.bounds.min.x : -mesh.bounds.max.x, right = yaw == 0f ? mesh.bounds.max.x : -mesh.bounds.min.x;
                Prop(buildings[i % buildings.Length], new Vector3(edge - (direction > 0f ? left : right), 0f, z), yaw, "Street");
                edge += (right - left) * direction;
            }
        }
        Row(streetX0, streetX1, RoadZ0 - farSidewalk, 0f, 0);
        Row(MinX - WallThickness / 2f, streetX0, FrontZ, 180f, 1);
        Row(MaxX + WallThickness / 2f, streetX1, FrontZ, 180f, 2);
        // Un immeuble ferme la vue à chaque bout de la rue
        const float streetMiddle = (FrontZ + RoadZ0 - farSidewalk) / 2f;
        Prop("BuildingA", new Vector3(streetX0, 0f, streetMiddle), 90f, "Street");
        Prop("BuildingC", new Vector3(streetX1, 0f, streetMiddle), -90f, "Street");

        // Plaque de rue, hors de la zone d'apparition
        const float plateX = -9f, plateZ = SidewalkZ0 + 1.2f;
        Prop("StreetSign", new Vector3(plateX, 0f, plateZ), 0f, "Street");
        Sign("RUE COLSON", new Vector3(plateX, 2.55f, plateZ - 0.04f), 0.2f, Color.white);
        Sign("RUE COLSON", new Vector3(plateX, 2.55f, plateZ + 0.04f), 0.2f, Color.white, 180f);

        // Arbres et lampadaires en alternance au bord du trottoir, voitures garées, bancs et jardinières devant la façade
        for (int i = 0; streetX0 + 6f + i * 8f < streetX1; i++)
        {
            float x = streetX0 + 6f + i * 8f;
            if (Mathf.Abs(x) < 7.5f || Mathf.Abs(x - plateX) < 2f) continue;
            bool tree = i % 2 == 0;
            var spot = new Vector3(x, 0f, SidewalkZ0 + 1f);
            Model(tree ? "StreetTree" : "LampPost", spot, tree ? i * 70f : 0f, "Street");
            Solid(tree ? "Tree" : "Lamp", spot + Vector3.up * 1.5f, new Vector3(0.3f, 3f, 0.3f), "Street");
        }
        string[] cars = { "CarBlue", "CarGrey", "CarRed" };
        float[] parked = { -34f, -24f, -14f, 12f, 19f, 33f, 47f, 54f, 75f };
        for (int i = 0; i < parked.Length; i++)
            Prop(cars[i % cars.Length], new Vector3(parked[i], 0f, SidewalkZ0 - 1.4f), i % 4 == 1 ? 180f : 0f, "Street");
        foreach (float x in new[] { 18f, 34f, 50f }) Prop("BenchPark", new Vector3(x, 0f, FrontZ - 0.8f), -90f, "Street");
        foreach (float x in new[] { 26f, 42f, 58f }) Prop("PlanterBox", new Vector3(x, 0f, FrontZ - 0.6f), 0f, "Street");
        Prop("RecyclingBins", new Vector3(22f, 0f, FrontZ - 0.35f), 0f, "Street");

        // Devant l'entrée
        Prop("Bicycle", new Vector3(EntranceX + EntranceWidth / 2f + 6f, 0f, FrontZ - 0.8f), 5f, "Street");
        Prop("PlanterBox", new Vector3(EntranceX - EntranceWidth / 2f - 0.9f, 0f, FrontZ - 0.8f), 0f, "Street");
        Prop("PlanterBox", new Vector3(EntranceX + EntranceWidth / 2f + 1.1f, 0f, FrontZ - 0.8f), 0f, "Street");
    }

    // Grandes plantes en pot dans les coins libres du hall, des couloirs, de la salle de pause, du bureau et de l'amphi
    static void BuildPlants()
    {
        const float m = 0.7f; // distance aux murs
        Vector3[] spots =
        {
            // Hall : devant le comptoir côté mur ouest, de part et d'autre du banc, coin de l'amphi, devant les toilettes
            new Vector3(MinX + m, 0f, CounterZ - 1.5f),
            new Vector3(AmphiX0 - 3.8f, 0f, FrontZ + m),
            new Vector3(AmphiX0 - 4.5f - 6f - 0.9f, 0f, FrontZ + m),
            new Vector3(AmphiX0 - m, 0f, FrontZ + m),
            new Vector3(ToiletsX0 - m, 0f, ToiletsZ0 - m),
            // Couloir entre l'escalier et les toilettes
            new Vector3(StairsX1 + m, 0f, StairsZ0 + m),
            // Salle de pause
            new Vector3(StairsX1 + m, 0f, StairsZ1 + m + 0.5f),
            new Vector3(MaxX - m, 0f, AmphiZ1 + m),
            new Vector3(MaxX - m, 0f, BackRowZ - m),
            new Vector3((AmphiTopDoorX + MaxX) / 2f, 0f, AmphiZ1 + m),
            // Bureau
            new Vector3(OfficeX1 - m, 0f, BackRowZ + m),
            new Vector3(S01X1 + m, 0f, BackZ - m),
            // Amphithéâtre, côté entrées
            new Vector3(AmphiX0 + m, 0f, FrontZ + m),
            new Vector3(AmphiX0 + m, 0f, AmphiZ1 - m),
        };
        for (int i = 0; i < spots.Length; i++) TallPlant(spots[i], i);
    }

    // Plante haute (~1,9 m), trois espèces ; collision du pot seulement
    static void TallPlant(Vector3 position, int variant)
    {
        string[] plants = { "PlantFicus", "PlantMonstera", "PlantPalm" };
        string plant = plants[variant % plants.Length];
        // Les plantes les plus larges sont réduites pour que le feuillage ne traverse pas les murs du coin (à 0,6 m du pot)
        Mesh mesh = LoadMesh(plant);
        float size = mesh != null ? Mathf.Min(1f, 0.6f / Mathf.Max(mesh.bounds.max.x, mesh.bounds.max.z, -mesh.bounds.min.x, -mesh.bounds.min.z)) : 1f;
        Model(plant, position, variant * 47f, "Plants", false, new Vector3(size, (1f + size) / 2f, size));
        Shadow(position, 0f, 0.9f, 0.9f, "Plants");
        Solid("Plant Pot", position + Vector3.up * 0.25f, new Vector3(0.45f, 0.5f, 0.45f), "Plants");
    }

    // Plafond + dalles lumineuses, visibles seulement en première personne (FirstPersonOnly) : en vue du dessus
    // on voit toujours l'intérieur. Pas de lampes temps réel (trop de lumières sur les grands sols, ça scintille) :
    // le plafond ne projette pas d'ombre, l'intérieur reste éclairé par le soleil et la lumière ambiante.
    // Pas de collision ; ouvert au-dessus de l'escalier (pour l'étage 1).
    static void BuildCeiling()
    {
        Transform group = Group("Ceiling");
        group.gameObject.AddComponent<FirstPersonOnly>();
        const float thickness = 0.05f;
        float y = WallHeight - thickness / 2f;

        void Panel(string name, float x0, float x1, float z0, float z1)
        {
            Renderer r = Part(name, PrimitiveType.Cube, new Vector3((x0 + x1) / 2f, y, (z0 + z1) / 2f), Quaternion.identity,
                new Vector3(x1 - x0, thickness, z1 - z0), ceiling, group);
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        Panel("Ceiling Front", MinX, MaxX, FrontZ, StairsZ0);
        Panel("Ceiling Back", MinX, MaxX, StairsZ1, BackZ);
        Panel("Ceiling Middle", StairsX1, MaxX, StairsZ0, StairsZ1);

        // Dalles lumineuses : une grille par pièce, à distance des murs
        var rooms = new (float x0, float x1, float z0, float z1)[]
        {
            (MinX, AmphiX0, FrontZ, ToiletsZ0),                  // hall
            (MinX, StairsX1, ToiletsZ0, StairsZ0),               // entre le comptoir et l'escalier
            (StairsX1, ToiletsX0, ToiletsZ0, AmphiZ1),           // couloir le long des toilettes
            (ElevatorX1, AmphiX0, ToiletsZ0, ToiletsZ1),         // toilettes
            (ToiletsX0, ElevatorX1, ToiletsZ0, ElevatorZ0),      // toilettes, devant l'ascenseur
            (AmphiX0, MaxX, FrontZ, AmphiZ1),                    // amphithéâtre
            (StairsX1, MaxX, AmphiZ1, BackRowZ),                 // salle de pause
            (NookX0, StairsX1, StairsZ1, StorageZ0),             // coin repas
            (StorageX1, S01X0, BackRowZ, BackZ),                 // renfoncement de la grande table
            (S01X0, S01X1, BackRowZ, BackZ),                     // S.01
            (S01X1, OfficeX1, BackRowZ, BackZ),                  // bureau
            (OfficeX1, MaxX, BackRowZ, BackZ),                   // S.03
        };
        const float spacing = 4.5f, margin = 1.2f;
        foreach (var room in rooms)
        foreach (float x in Spread(room.x0 + margin, room.x1 - margin, spacing))
        foreach (float z in Spread(room.z0 + margin, room.z1 - margin, spacing))
            Model("LightPanel", new Vector3(x, y - thickness / 2f, z), 0f, "Ceiling");

        // Masqués dans la scène enregistrée (vue du dessus dans l'éditeur) ; FirstPersonOnly les affiche en jeu
        foreach (Renderer r in group.GetComponentsInChildren<Renderer>()) r.enabled = false;
    }

    // ---------- Mobilier ----------

    // Bureau + chaise (siège). yaw = direction vers laquelle regarde la personne assise ; la chaise est placée derrière.
    // withMonitor : écran de PC tourné vers la chaise, clavier, souris et affaires. chair : modèle de chaise (vide : selon le bureau)
    static void Desk(string desk, Vector3 position, float yaw, int variant, bool withMonitor = false, string chair = null)
    {
        Quaternion rotation = Quaternion.Euler(0f, yaw, 0f);
        Model(desk, position, yaw, "Furniture", true);
        Solid("Desk", position + Vector3.up * deskHeight / 2f, new Vector3(deskWidth, deskHeight, deskDepth), "Furniture", yaw);

        Vector3 chairPosition = position + rotation * Vector3.back * (deskDepth / 2f + ChairGap);
        Seat seat = Chair(chair ?? (desk == DeskBlack ? "ChairExecutive" : "ChairTask"), chairPosition, yaw, deskHeight);

        if (withMonitor)
        {
            // Écran au fond du bureau, à hauteur des yeux d'une personne assise ; l'image se place devant la dalle du modèle
            Vector3 surface = position + Vector3.up * deskHeight, stand = surface + rotation * Vector3.forward * (deskDepth * 0.2f);
            string[] sets = { "DeskSetA", "DeskSetB", "DeskSetC" };
            Model(sets[Mathf.Abs(variant) % sets.Length], surface, yaw);
            Model("Monitor", stand, yaw);
            seat.monitor = Display("Monitor", stand + Vector3.up * 0.34f - rotation * Vector3.forward * 0.03f, yaw, 0.33f, false);
        }
    }

    // Chaise où l'on peut s'asseoir, à ChairGap d'un plateau de hauteur tableHeight ; yaw : direction du regard
    static Seat Chair(string model, Vector3 position, float yaw, float tableHeight)
    {
        var seat = Model(model, position, yaw, "Furniture", true).AddComponent<Seat>();
        seat.index = seatCount++;
        seat.point = position;
        seat.yaw = yaw;
        seat.deskHeight = tableHeight;
        seat.deskDistance = ChairGap;
        return seat;
    }

    // Écran 16:9 qui affiche le partage de l'organisateur, vu par quelqu'un qui regarde vers yaw.
    // Seulement l'image, masquée sans partage (l'écran lui-même est un modèle). Tableau / grand écran (bigScreen) :
    // la caméra est à côté au lieu d'être incrustée.
    static ScreenDisplay Display(string name, Vector3 center, float yaw, float height, bool bigScreen)
    {
        Quaternion rotation = Quaternion.Euler(0f, yaw, 0f);
        Vector3 forward = rotation * Vector3.forward, right = rotation * Vector3.right;
        float width = height * 16f / 9f;

        var go = new GameObject(name);
        go.transform.SetParent(Group("Screens"), false);
        go.transform.SetPositionAndRotation(center, rotation);
        var screenDisplay = go.AddComponent<ScreenDisplay>();

        screenDisplay.main = Part("Image", PrimitiveType.Quad, center, rotation, new Vector3(width, height, 1f), display, go.transform);
        float camHeight = bigScreen ? height * 0.5f : height * 0.32f;
        Vector3 camCenter = bigScreen
            ? center + right * (width / 2f + 0.1f + camHeight * 2f / 3f) - Vector3.up * (height - camHeight) / 2f
            : center + right * (width - camHeight * 4f / 3f) / 2f - Vector3.up * (height - camHeight) / 2f - forward * 0.002f;
        screenDisplay.inset = Part("Camera", PrimitiveType.Quad, camCenter, rotation, new Vector3(camHeight * 4f / 3f, camHeight, 1f), display, go.transform);
        screenDisplay.main.enabled = screenDisplay.inset.enabled = false;
        return screenDisplay;
    }

    // Primitive sans collision (décor posé sur un meuble ou un mur)
    static Renderer Part(string name, PrimitiveType type, Vector3 position, Quaternion rotation, Vector3 scale, Material material, Transform parent = null)
    {
        var go = GameObject.CreatePrimitive(type);
        go.name = name;
        Object.DestroyImmediate(go.GetComponent<Collider>());
        go.transform.SetParent(parent != null ? parent : Group("Screens"), false);
        go.transform.SetPositionAndRotation(position, rotation);
        go.transform.localScale = scale;
        var renderer = go.GetComponent<MeshRenderer>();
        renderer.sharedMaterial = material;
        return renderer;
    }

    static GameObject Load(string path)
    {
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
        if (prefab == null) Debug.LogWarning("Asset introuvable : " + path);
        return prefab;
    }

    static Bounds WorldBounds(GameObject go)
    {
        Renderer[] renderers = go.GetComponentsInChildren<Renderer>();
        if (renderers.Length == 0) return new Bounds(go.transform.position, Vector3.zero);
        Bounds b = renderers[0].bounds;
        foreach (Renderer r in renderers) b.Encapsulate(r.bounds);
        return b;
    }

    static Transform Group(string name)
    {
        Transform group = root.Find(name);
        if (group == null)
        {
            group = new GameObject(name).transform;
            group.SetParent(root, false);
        }
        return group;
    }

    // ---------- Primitives ----------

    static void Block(string name, Vector3 center, Vector3 size, Material material, string group = "Building")
    {
        var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
        go.name = name;
        go.transform.SetParent(Group(group), false);
        go.transform.position = center;
        go.transform.localScale = size;
        go.GetComponent<MeshRenderer>().sharedMaterial = material;
        go.isStatic = true;
    }

    // Texte 3D lisible par quelqu'un qui regarde vers yaw (0 : depuis le sud, comme la caméra vue du dessus)
    static readonly Color WallText = new Color32(0x1E, 0x2A, 0x52, 0xFF); // bleu nuit, lisible sur les murs clairs

    static void Sign(string text, Vector3 position, float height, Color color, float yaw = 0f)
    {
        var go = new GameObject("Sign " + text);
        go.transform.SetParent(Group("Signs"), false);
        go.transform.SetPositionAndRotation(position, Quaternion.Euler(0f, yaw, 0f));
        var mesh = go.AddComponent<TextMesh>();
        mesh.text = text;
        mesh.font = MenuStyle.Font;
        mesh.fontSize = 96;
        mesh.fontStyle = FontStyle.Bold;
        mesh.characterSize = height * 10f / mesh.fontSize; // characterSize 1 ≈ 0,1 m par point de police
        mesh.anchor = TextAnchor.MiddleCenter;
        mesh.alignment = TextAlignment.Center;
        mesh.color = color;
        go.GetComponent<MeshRenderer>().sharedMaterial = signText;
    }

    static void CreateMaterials()
    {
        CharacterSetup.EnsureFolder(MaterialsDir);

        // Murs, sols, plafonds : textures de blender/surfaces.py
        wall = SurfaceMaterial("Wall", "Paint", 2f, 0.12f, new Color32(0xF4, 0xF2, 0xEC, 0xFF));
        wall.SetFloat("_BumpScale", 0.25f); // peinture lisse, pas du crépi
        hallFloor = SurfaceMaterial("FloorHall", "HallTiles", 1.6f, 0.55f, Color.white);
        roomFloor = SurfaceMaterial("FloorRooms", "CarpetTiles", 1f, 0.05f, Color.white);
        tile = SurfaceMaterial("Tile", "BathTiles", 1.2f, 0.7f, new Color32(0xD8, 0xDE, 0xE4, 0xFF));
        stage = SurfaceMaterial("Stage", "Parquet", 1.2f, 0.4f, Color.white);
        stone = SurfaceMaterial("Stone", "Stone", 1.5f, 0.35f, Color.white);
        road = SurfaceMaterial("Road", "Asphalt", 2.5f, 0.12f, Color.white);
        sidewalk = SurfaceMaterial("Sidewalk", "Pavers", 1.8f, 0.1f, Color.white);
        ceiling = SurfaceMaterial("Ceiling", "CeilingTiles", 0.6f, 0.05f, Color.white);

        plinth = MapMaterial("Plinth", new Color32(0x4A, 0x4E, 0x57, 0xFF), Color.black, 0.35f);
        accent = MapMaterial("Accent", MenuStyle.Accent, MenuStyle.Accent * 0.6f, 0.5f);
        monitor = MapMaterial("Monitor", new Color32(0x16, 0x18, 0x1F, 0xFF), Color.black, 0.6f);
        marking = MapMaterial("Marking", new Color32(0xF2, 0xF2, 0xF2, 0xFF), Color.black, 0.2f);
        props = PropsMaterial();
        contactShadow = ShadowMaterial("ContactShadow");
        wallShadow = ShadowMaterial("WallShadow");
        display = DisplayMaterial();
        signText = SignMaterial();
        glass = GlassMaterial();
    }

    // Matériau des écritures : texture de la police, shader Campus/Text3D (caché par les murs)
    static Material SignMaterial()
    {
        string path = MaterialsDir + "/SignText.mat";
        Shader shader = Shader.Find("Campus/Text3D");
        if (shader == null) return MenuStyle.Font.material;
        var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (mat == null)
        {
            mat = new Material(shader);
            AssetDatabase.CreateAsset(mat, path);
        }
        mat.shader = shader;
        mat.mainTexture = MenuStyle.Font.material.mainTexture;
        EditorUtility.SetDirty(mat);
        return mat;
    }

    // Vitrage : Standard en mode transparent, légèrement teinté
    static Material GlassMaterial()
    {
        string path = MaterialsDir + "/Glass.mat";
        var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (mat == null)
        {
            mat = new Material(Shader.Find("Standard"));
            AssetDatabase.CreateAsset(mat, path);
        }
        mat.color = new Color(0.78f, 0.9f, 0.97f, 0.18f);
        mat.SetFloat("_Glossiness", 0.95f);
        mat.SetFloat("_Mode", 3f); // Transparent
        mat.SetOverrideTag("RenderType", "Transparent");
        mat.SetInt("_SrcBlend", (int)UnityEngine.Rendering.BlendMode.One);
        mat.SetInt("_DstBlend", (int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
        mat.SetInt("_ZWrite", 0);
        mat.DisableKeyword("_ALPHATEST_ON");
        mat.DisableKeyword("_ALPHABLEND_ON");
        mat.EnableKeyword("_ALPHAPREMULTIPLY_ON");
        mat.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
        EditorUtility.SetDirty(mat);
        return mat;
    }

    // Image des écrans : sans éclairage, pour rester lisible dans une salle sombre (texture donnée en jeu par ClassStream)
    static Material DisplayMaterial()
    {
        string path = MaterialsDir + "/Display.mat";
        var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (mat == null)
        {
            mat = new Material(Shader.Find("Unlit/Texture"));
            AssetDatabase.CreateAsset(mat, path);
        }
        return mat;
    }

    // Matériau de couleur unie (Standard), éventuellement lumineux
    static Material MapMaterial(string name, Color color, Color emission, float smoothness)
    {
        Material mat = MaterialAsset(name, "Standard");
        mat.enableInstancing = true;
        mat.color = color;
        mat.SetFloat("_Glossiness", smoothness);
        if (emission.maxColorComponent > 0f) mat.EnableKeyword("_EMISSION");
        else mat.DisableKeyword("_EMISSION");
        mat.SetColor("_EmissionColor", emission);
        return mat;
    }
}
