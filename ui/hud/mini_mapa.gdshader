// Mini mapa do GPS (MiniMapa): recorta um círculo do mapa da ilha em volta
// do carro, girado para a frente do carro ficar para cima.
shader_type canvas_item;

uniform sampler2D mapa : filter_linear_mipmap, repeat_disable;
// Posição do carro no mapa (UV) e meio diâmetro do círculo em UV (por eixo).
uniform vec2 centro = vec2(0.5);
uniform vec2 escala = vec2(0.05);
// Rumo do carro: 0 para o norte, PI/2 para o leste.
uniform float angulo = 0.0;
uniform vec4 cor_mar : source_color = vec4(0.086, 0.141, 0.204, 1.0);
uniform vec4 cor_borda : source_color = vec4(0.05, 0.06, 0.07, 0.95);
uniform float largura_borda = 0.05;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float aa = fwidth(r) * 1.5;
	vec2 mundo = vec2(p.x * cos(angulo) - p.y * sin(angulo), p.x * sin(angulo) + p.y * cos(angulo));
	vec2 uv = centro + mundo * escala;
	vec4 c = texture(mapa, uv);
	if (uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) {
		c = cor_mar;
	}
	c = mix(c, cor_borda, smoothstep(1.0 - largura_borda - aa, 1.0 - largura_borda, r));
	c.a *= 1.0 - smoothstep(1.0 - aa, 1.0, r);
	COLOR = c;
}
