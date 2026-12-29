// Objets du campus modélisés dans Blender (dossier blender/) : un seul matériau pour tous, donc très peu d'appels de rendu.
// Palette : couleur + brillance (alpha) ; masque : rouge = métal, vert = émission ; couleur de sommet = occlusion ambiante.
Shader "Campus/Props"
{
    Properties
    {
        _MainTex ("Palette (alpha : brillance)", 2D) = "white" {}
        _MaskTex ("Masque (R métal, G émission)", 2D) = "black" {}
        _Emission ("Force de l'émission", Range(0, 3)) = 1
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 200

        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows
        #pragma target 3.0

        sampler2D _MainTex, _MaskTex;
        half _Emission;

        struct Input
        {
            float2 uv_MainTex;
            fixed4 color : COLOR;
        };

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            fixed4 c = tex2D(_MainTex, IN.uv_MainTex);
            fixed4 m = tex2D(_MaskTex, IN.uv_MainTex);
            o.Albedo = c.rgb * IN.color.r;
            o.Smoothness = c.a;
            o.Metallic = m.r;
            o.Emission = c.rgb * m.g * _Emission;
            o.Alpha = 1;
        }
        ENDCG
    }
    FallBack "Diffuse"
}
