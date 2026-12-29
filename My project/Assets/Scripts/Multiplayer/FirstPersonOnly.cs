using UnityEngine;

// Objets visibles seulement en vue à la première personne (plafond et éclairage intérieur du campus) :
// en vue du dessus ils sont masqués pour voir l'intérieur du bâtiment. Placé par CampusMapBuilder.
public class FirstPersonOnly : MonoBehaviour
{
    [Tooltip("Avancement de la transition (CameraFollow.FirstPersonBlend) à partir duquel les objets s'affichent")]
    public float showAt = 0.8f;

    [Tooltip("Affiché seulement si le joueur local est à cet étage ou en dessous (FloorLevel)")]
    public int maxLevel = 99;

    [Tooltip("Affiché aussi en vue du dessus quand le joueur local est hors du bâtiment (façade)")]
    public bool showFromOutside;
    [Tooltip("Emprise du bâtiment au sol (x, z), pour showFromOutside")]
    public Vector2 buildingMin, buildingMax;

    Renderer[] renderers;
    Light[] lights;
    bool shown = true;

    void Awake()
    {
        renderers = GetComponentsInChildren<Renderer>(true);
        lights = GetComponentsInChildren<Light>(true);
        Show(false);
    }

    void LateUpdate()
    {
        CameraFollow cam = CameraFollow.Instance;
        Show(cam != null && FloorLevel.Current <= maxLevel && (cam.FirstPersonBlend >= showAt || showFromOutside && IsOutside(cam.target)));
    }

    bool IsOutside(Transform player)
    {
        if (player == null) return false;
        Vector3 p = player.position;
        return p.x < buildingMin.x || p.x > buildingMax.x || p.z < buildingMin.y || p.z > buildingMax.y;
    }

    void Show(bool on)
    {
        if (on == shown) return;
        shown = on;
        foreach (Renderer r in renderers) r.enabled = on;
        foreach (Light l in lights) l.enabled = on;
    }
}
