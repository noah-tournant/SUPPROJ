// Ombre de contact dessinée au sol (sous les meubles, au pied des murs) : assombrit ce qu'il y a dessous.
// Le bâtiment n'a pas d'ombres temps réel, c'est elle qui "pose" les objets par terre.
Shader "Campus/Shadow"
{
    Properties
    {
        _MainTex ("Ombre (blanc : rien)", 2D) = "white" {}
    }
    SubShader
    {
        Tags { "Queue" = "Transparent-100" "IgnoreProjector" = "True" "RenderType" = "Transparent" }
        Cull Off
        ZWrite Off
        Offset -1, -1
        Blend DstColor Zero

        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            sampler2D _MainTex;

            struct v2f
            {
                float4 vertex : SV_POSITION;
                float2 uv : TEXCOORD0;
            };

            v2f vert(appdata_img v)
            {
                v2f o;
                o.vertex = UnityObjectToClipPos(v.vertex);
                o.uv = v.texcoord;
                return o;
            }

            fixed4 frag(v2f i) : SV_Target
            {
                return fixed4(tex2D(_MainTex, i.uv).rgb, 1);
            }
            ENDCG
        }
    }
}
