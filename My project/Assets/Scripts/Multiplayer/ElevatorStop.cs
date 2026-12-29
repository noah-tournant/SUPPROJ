using System.Collections.Generic;
using UnityEngine;

// Porte d'ascenseur d'un étage (placée par CampusMapBuilder, sur la face du mur, tournée vers le couloir).
// Les portes s'ouvrent quand le joueur local approche (effet local, pas synchronisé). En entrant dans la cabine, le choix de
// l'étage s'affiche (GameHud) : un clic ou un chiffre (number de chaque étage) emmène dans la cabine de cet étage (NetworkPlayer).
public class ElevatorStop : MonoBehaviour
{
    [Tooltip("Étage dans la scène (FloorLevel.level)")]
    public int level;
    [Tooltip("Chiffre à taper pour venir à cet étage")]
    public int number;
    [Tooltip("Nom affiché (RDC, Étage 1…)")]
    public string label;
    [Tooltip("Ce qu'on trouve à cet étage, affiché sous son nom")]
    public string description;
    [Tooltip("Les deux battants (gauche puis droite), qui coulissent sur le côté")]
    public Transform[] leaves;
    public float leafWidth = 0.8f;

    // Distance (horizontale) depuis la porte à laquelle elle s'ouvre (couvre aussi la cabine)
    public const float Reach = 2.4f;
    const float OpenSpeed = 1.6f;

    static readonly List<ElevatorStop> all = new List<ElevatorStop>();
    public static IReadOnlyList<ElevatorStop> All => all;

    Vector3[] closedPositions;
    float open;

    // Point d'arrivée, au milieu de la cabine, et orientation (face à la porte)
    public Vector3 ArrivalPoint => transform.position - transform.forward * 1.1f;
    public Quaternion ArrivalRotation => Quaternion.LookRotation(transform.forward);

    void Awake()
    {
        closedPositions = new Vector3[leaves != null ? leaves.Length : 0];
        for (int i = 0; i < closedPositions.Length; i++)
            if (leaves[i] != null) closedPositions[i] = leaves[i].localPosition;
    }

    void OnEnable()
    {
        all.Add(this);
        all.Sort((a, b) => a.level.CompareTo(b.level));
    }

    void OnDisable() => all.Remove(this);

    public bool InReach(Vector3 position)
    {
        Vector3 d = position - transform.position;
        return Mathf.Abs(d.y) < 1.2f && new Vector2(d.x, d.z).magnitude < Reach;
    }

    // Dans la cabine : derrière la porte (le mur fait 0,2 m), entre les parois
    public bool Contains(Vector3 position)
    {
        Vector3 p = transform.InverseTransformPoint(position);
        return Mathf.Abs(p.y) < 1.2f && Mathf.Abs(p.x) < 1f && p.z < -0.4f && p.z > -2.1f;
    }

    public static ElevatorStop Inside(Vector3 position)
    {
        foreach (ElevatorStop s in all)
            if (s.Contains(position)) return s;
        return null;
    }

    public static ElevatorStop Nearest(Vector3 position)
    {
        foreach (ElevatorStop s in all)
            if (s.InReach(position)) return s;
        return null;
    }

    void Update()
    {
        Transform local = CameraFollow.Instance != null ? CameraFollow.Instance.target : null;
        float target = local != null && InReach(local.position) ? 1f : 0f;
        if (Mathf.Approximately(open, target)) return;
        open = Mathf.MoveTowards(open, target, OpenSpeed * Time.deltaTime);
        for (int i = 0; i < closedPositions.Length; i++)
            if (leaves[i] != null)
                leaves[i].localPosition = closedPositions[i] + Vector3.right * ((i == 0 ? -1f : 1f) * open * leafWidth * 0.95f);
    }
}
