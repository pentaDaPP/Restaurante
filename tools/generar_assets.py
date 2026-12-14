"""Genera las imagenes de marca (marcadores) de static/img.

Uso:  python tools/generar_assets.py      (requiere Pillow)

Sustituye a las fotos reales mientras no existan. Cuando subas las fotos de
verdad a Cloudinary, cambia el src en templates/index2.html y no vuelvas a
ejecutar esto.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "static" / "img"
DESTINO.mkdir(parents=True, exist_ok=True)

VERDE = (33, 79, 59)
CREMA = (248, 244, 236)
TEXTO_SUAVE = (138, 122, 96)

_FUENTES = Path("C:/Windows/Fonts")
SERIF = _FUENTES / "georgiab.ttf"
SANS = _FUENTES / "arial.ttf"

# En Linux/macOS se usan DejaVu si no estan las de Windows
if not SERIF.exists():
    SERIF = Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf")
if not SANS.exists():
    SANS = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")


def texto_espaciado(draw, centro_x, y, texto, fuente, relleno, extra):
    anchos = [draw.textlength(c, font=fuente) for c in texto]
    total = sum(anchos) + extra * (len(texto) - 1)
    x = centro_x - total / 2
    for caracter, ancho in zip(texto, anchos):
        draw.text((x, y), caracter, font=fuente, fill=relleno)
        x += ancho + extra


def fondo(ancho, alto):
    base = Image.new("RGB", (ancho, alto), CREMA)
    halo = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    d = ImageDraw.Draw(halo)
    d.ellipse([-ancho * 0.25, -alto * 0.55, ancho * 0.75, alto * 0.65], fill=VERDE + (26,))
    d.ellipse([ancho * 0.55, alto * 0.35, ancho * 1.25, alto * 1.35], fill=(210, 155, 50, 22))
    halo = halo.filter(ImageFilter.GaussianBlur(ancho * 0.06))
    return Image.alpha_composite(base.convert("RGBA"), halo)


def taza(draw, cx, cy, escala, grosor, color):
    w = 300 * escala
    h = 220 * escala

    draw.rounded_rectangle(
        [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
        radius=h * 0.34,
        fill=None,
        outline=color,
        width=grosor,
        corners=(False, False, True, True),
    )

    r = h * 0.32
    draw.arc(
        [cx + w / 2 - r * 0.6, cy - r, cx + w / 2 + r * 1.5, cy + r],
        start=-70,
        end=70,
        fill=color,
        width=grosor,
    )

    draw.line(
        [cx - w * 0.68, cy + h / 2 + h * 0.22, cx + w * 0.68, cy + h / 2 + h * 0.22],
        fill=color,
        width=grosor,
    )

    for i, dx in enumerate((-w * 0.22, 0, w * 0.22)):
        puntos = []
        for paso in range(26):
            t = paso / 25
            y = cy - h * 0.62 - t * h * 0.42
            x = cx + dx + math.sin(t * math.pi * 2 + i) * w * 0.035
            puntos.append((x, y))
        draw.line(puntos, fill=color, width=max(2, int(grosor * 0.8)), joint="curve")


def lamina(ancho, alto, ruta, y_titulo, escala_taza, titulo=None, subtitulo=None):
    img = fondo(ancho, alto)
    draw = ImageDraw.Draw(img)
    grosor = max(3, int(ancho * 0.007))

    if titulo:
        taza(draw, ancho / 2, alto * 0.40, escala_taza, grosor, VERDE)
        f_titulo = ImageFont.truetype(str(SERIF), int(ancho * 0.052))
        f_sub = ImageFont.truetype(str(SANS), int(ancho * 0.017))
        texto_espaciado(draw, ancho / 2, y_titulo, titulo, f_titulo, VERDE, ancho * 0.006)
        texto_espaciado(
            draw,
            ancho / 2,
            y_titulo + ancho * 0.062,
            subtitulo,
            f_sub,
            TEXTO_SUAVE,
            ancho * 0.007,
        )
    else:
        taza(draw, ancho / 2, alto * 0.50, escala_taza, grosor, VERDE)

    img.convert("RGB").save(ruta, "JPEG", quality=86, optimize=True, progressive=True)
    print(f"{ruta.name:24} {ancho}x{alto}  {ruta.stat().st_size / 1024:.1f} KB")


def main():
    # Portada: con el nombre del local
    lamina(1200, 900, DESTINO / "placeholder.jpg", 720, 1.15, "EL ENCUENTRO", "BAR · CAFETERÍA")

    # Tarjetas y fotos de seccion: sin texto, porque se recortan
    lamina(1200, 900, DESTINO / "placeholder-foto.jpg", 0, 1.15)

    # Vista previa al compartir el enlace
    lamina(1200, 630, DESTINO / "og-image.jpg", 470, 0.72, "EL ENCUENTRO", "BAR · CAFETERÍA EN MÉRIDA")

    # Favicon
    icono = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(icono)
    d.rounded_rectangle([0, 0, 511, 511], radius=110, fill=VERDE)
    taza(d, 256, 250, 1.05, 22, CREMA)

    icono.resize((180, 180), Image.LANCZOS).save(DESTINO / "favicon-180.png", optimize=True)
    icono.resize((32, 32), Image.LANCZOS).save(DESTINO / "favicon-32.png", optimize=True)
    icono.save(DESTINO / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])

    for nombre in ("favicon.ico", "favicon-32.png", "favicon-180.png"):
        ruta = DESTINO / nombre
        print(f"{ruta.name:24} {ruta.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
