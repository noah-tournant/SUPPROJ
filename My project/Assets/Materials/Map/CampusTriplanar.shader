// Matériau du campus (murs, sols, plafonds...) : textures plaquées en coordonnées monde, pour que le motif garde
// la même taille quelle que soit la taille du bloc (un sol de 50 m n'étire pas ses carreaux). Créé par CampusMapBuilder.
Shader "Campus/Triplanar"
{
    Properties
    {
        _Color ("Couleur", Color) = (1, 1, 1, 1)
        _MainTex ("Texture", 2D) = "white" {}
        [Normal] _BumpMap ("Relief", 2D) = "bump" {}
        _BumpScale ("Force du relief", Range(0, 2)) = 1
        _Tiling ("Taille du motif (m)", Float) = 1
        _Glossiness ("Brillance", Range(0, 1)) = 0.3
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 200

        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows
        #pragma target 3.0

        sampler2D _MainTex, _BumpMap;
        fixed4 _Color;
        float _Tiling;
        half _Glossiness, _BumpScale;

        struct Input
        {
            float3 worldPos;
            float3 worldNormal;
            INTERNAL_DATA
        };

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            // Repère de la surface en coordonnées monde
            float3 t = WorldNormalVector(IN, float3(1, 0, 0));
            float3 b = WorldNormalVector(IN, float3(0, 1, 0));
            float3 n = WorldNormalVector(IN, float3(0, 0, 1));

            float3 w = pow(abs(n), 4);
            w /= (w.x + w.y + w.z);
            float3 p = IN.worldPos / max(_Tiling, 0.01);
            fixed4 c = tex2D(_MainTex, p.zy) * w.x + tex2D(_MainTex, p.xz) * w.y + tex2D(_MainTex, p.xy) * w.z;

            half2 bx = UnpackNormal(tex2D(_BumpMap, p.zy)).xy;
            half2 by = UnpackNormal(tex2D(_BumpMap, p.xz)).xy;
            half2 bz = UnpackNormal(tex2D(_BumpMap, p.xy)).xy;
            float3 bump = float3(0, bx.y, bx.x) * w.x + float3(by.x, 0, by.y) * w.y + float3(bz.x, bz.y, 0) * w.z;
            float3 world = normalize(n + bump * _BumpScale);

            o.Albedo = c.rgb * _Color.rgb;
            o.Smoothness = _Glossiness;
            o.Metallic = 0;
            o.Normal = normalize(float3(dot(t, world), dot(b, world), dot(n, world)));
            o.Alpha = 1;
        }
        ENDCG
    }
    FallBack "Diffuse"
}
