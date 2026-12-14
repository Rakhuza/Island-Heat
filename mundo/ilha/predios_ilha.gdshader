// Caixas das construções da ilha (PrediosIlha), por MultiMesh: a cor de cada
// uma vem da instância (COLOR) e o tipo, de INSTANCE_CUSTOM.r (0 prédio,
// 1 galpão, 2 casa, 3 sítio). Nas paredes dos prédios e das casas, uma grade
// de janelas em coordenadas do mundo (o tamanho não depende da escala da
// caixa); à noite, parte delas acende (noite, de 0 a 1, vem do PrediosIlha).
shader_type spatial;
render_mode cull_back;

uniform float noite : hint_range(0.0, 1.0) = 0.0;
uniform vec3 cor_janela : source_color = vec3(1.0, 0.8, 0.5);
uniform vec3 cor_vidro : source_color = vec3(0.16, 0.19, 0.24);

varying vec3 mundo;
varying vec3 normal_mundo;
varying vec3 base_mundo;
varying flat float tipo;
varying flat float semente;

float acaso(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	normal_mundo = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	base_mundo = (MODEL_MATRIX * vec4(0.0, -0.5, 0.0, 1.0)).xyz;
	tipo = INSTANCE_CUSTOM.r * 3.0;
	semente = INSTANCE_CUSTOM.g;
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.85;
	bool parede = abs(normal_mundo.y) < 0.5;
	bool com_janelas = tipo < 0.5 || (tipo > 1.5 && tipo < 2.5);
	if (parede && com_janelas) {
		vec3 ao_longo = normalize(cross(vec3(0.0, 1.0, 0.0), normal_mundo));
		float u = dot(mundo, ao_longo);
		float andar = tipo < 0.5 ? 3.2 : 3.0;
		float largura = tipo < 0.5 ? 2.8 : 4.0;
		float y = mundo.y - base_mundo.y - 0.8;
		vec2 celula = floor(vec2(u / largura, y / andar));
		vec2 f = fract(vec2(u / largura, y / andar));
		float janela = step(0.22, f.x) * step(f.x, 0.78) * step(0.28, f.y) * step(f.y, 0.78) * step(0.0, y);
		float chance = tipo < 0.5 ? 0.33 : 0.25;
		float acesa = step(acaso(celula + semente * 97.0 + normal_mundo.xz * 13.0), chance);
		// De longe, cada janela fica menor que um pixel e cintila: a grade vira
		// a média dela (a fração de vidro e de janelas acesas).
		float nitidez = clamp(1.6 - 2.0 * max(fwidth(u / largura), fwidth(y / andar)), 0.0, 1.0);
		float vidro = mix(0.31, janela, nitidez);
		float luz = mix(0.31 * chance, janela * acesa, nitidez);
		ALBEDO = mix(ALBEDO, cor_vidro, vidro * 0.75);
		ROUGHNESS = mix(0.85, 0.2, vidro);
		EMISSION = cor_janela * luz * noite * 1.5;
	}
}
