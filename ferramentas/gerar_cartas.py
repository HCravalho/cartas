"""Gera um baralho de teste em estilo clássico (desenho original) + 4 cartas temáticas aleatórias.
Escreve as imagens em fotos/ e um manifesto (ordem dos alvos) em scratchpad/manifesto.json."""
import json, math, random, zlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJ = Path(r"C:\Feerica\claude\ScapeRoom")
FOTOS = PROJ / "fotos"
SCRATCH = Path(__file__).parent
SS = 2                      # super-amostragem para contornos suaves
W, H = 630 * SS, 880 * SS
PAPEL = "#fbf7ee"
VERM, AZUL, AMAR, PRETO, PELE = "#c8102e", "#1f4e9c", "#f2c230", "#141414", "#f6d7b0"

def fnt(size, bold=True):
    for f in (("georgiab.ttf", "arialbd.ttf") if bold else ("georgia.ttf", "arial.ttf")):
        try:
            return ImageFont.truetype(f, int(size))
        except OSError:
            pass
    return ImageFont.load_default()

def fsim(size):
    try:
        return ImageFont.truetype("seguisym.ttf", int(size))
    except OSError:
        return fnt(size)

# ---------------- Naipes ----------------
NAIPES = {
    "copas":   {"nome": "Copas",   "cor": VERM},
    "ouros":   {"nome": "Ouros",   "cor": VERM},
    "paus":    {"nome": "Paus",    "cor": PRETO},
    "espadas": {"nome": "Espadas", "cor": PRETO},
}

def naipe(d, tipo, cx, cy, s, cor):
    """Desenha o símbolo do naipe centrado em (cx, cy) com altura ~s."""
    if tipo == "copas":
        r = s * 0.28
        d.ellipse([cx - s*0.25 - r, cy - s*0.18 - r, cx - s*0.25 + r, cy - s*0.18 + r], fill=cor)
        d.ellipse([cx + s*0.25 - r, cy - s*0.18 - r, cx + s*0.25 + r, cy - s*0.18 + r], fill=cor)
        d.polygon([(cx - s*0.52, cy - s*0.08), (cx + s*0.52, cy - s*0.08), (cx, cy + s*0.5)], fill=cor)
    elif tipo == "espadas":
        r = s * 0.27
        d.polygon([(cx, cy - s*0.5), (cx + s*0.52, cy + s*0.05), (cx - s*0.52, cy + s*0.05)], fill=cor)
        d.ellipse([cx - s*0.25 - r, cy + s*0.1 - r, cx - s*0.25 + r, cy + s*0.1 + r], fill=cor)
        d.ellipse([cx + s*0.25 - r, cy + s*0.1 - r, cx + s*0.25 + r, cy + s*0.1 + r], fill=cor)
        d.polygon([(cx, cy + s*0.12), (cx - s*0.2, cy + s*0.5), (cx + s*0.2, cy + s*0.5)], fill=cor)
    elif tipo == "ouros":
        d.polygon([(cx, cy - s*0.5), (cx + s*0.37, cy), (cx, cy + s*0.5), (cx - s*0.37, cy)], fill=cor)
    else:  # paus
        r = s * 0.22
        for ox, oy in ((0, -0.24), (-0.25, 0.06), (0.25, 0.06)):
            d.ellipse([cx + ox*s - r, cy + oy*s - r, cx + ox*s + r, cy + oy*s + r], fill=cor)
        d.polygon([(cx, cy), (cx - s*0.2, cy + s*0.5), (cx + s*0.2, cy + s*0.5)], fill=cor)

def indice(d, rank, tipo, x, y, cor):
    d.text((x, y), rank, font=fnt(68 * SS), fill=cor, anchor="mt")
    naipe(d, tipo, x, y + 115 * SS, 52 * SS, cor)

def moldura(d):
    d.rounded_rectangle([6*SS, 6*SS, W - 6*SS, H - 6*SS], radius=34*SS, outline="#999", width=3*SS)

def espelhar(meia):
    """Carta de duas cabeças: metade de cima + a mesma metade rodada 180°."""
    carta = Image.new("RGB", (W, H), PAPEL)
    carta.paste(meia, (0, 0))
    carta.paste(meia.rotate(180), (0, H // 2))
    return carta

# ---------------- Figuras (Rei, Dama, Valete) ----------------
def figura(rank, tipo):
    rnd = random.Random(zlib.crc32(f"{rank}{tipo}".encode()))
    cor_naipe = NAIPES[tipo]["cor"]
    pal = [VERM, AZUL, AMAR, PRETO]
    rnd.shuffle(pal)
    c1, c2, c3 = pal[0], pal[1], pal[2]

    meia = Image.new("RGB", (W, H // 2), PAPEL)
    d = ImageDraw.Draw(meia)
    fx0, fy0, fx1 = 100*SS, 70*SS, W - 100*SS
    fy1 = H // 2
    cx = W // 2 + rnd.randint(-20, 20) * SS
    # moldura interior
    d.rectangle([fx0, fy0, fx1, fy1 + 10], outline=PRETO, width=4*SS)

    # corpo / manto com padrão
    ombro_y = 250 * SS
    d.polygon([(fx0 + 10*SS, fy1), (cx - 150*SS, ombro_y), (cx + 150*SS, ombro_y), (fx1 - 10*SS, fy1)], fill=c1, outline=PRETO)
    d.polygon([(cx - 70*SS, ombro_y), (cx + 70*SS, ombro_y), (cx + 40*SS, fy1), (cx - 40*SS, fy1)], fill=c2, outline=PRETO)
    # padrão geométrico único por carta
    for _ in range(26):
        px = rnd.randint(fx0 + 20*SS, fx1 - 20*SS)
        py = rnd.randint(ombro_y + 10*SS, fy1 - 10*SS)
        s = rnd.randint(8, 22) * SS
        forma = rnd.choice(["los", "circ", "chev", "naipe"])
        cor = rnd.choice([c3, PRETO, PAPEL, c2])
        if forma == "los":
            d.polygon([(px, py - s), (px + s, py), (px, py + s), (px - s, py)], fill=cor, outline=PRETO)
        elif forma == "circ":
            d.ellipse([px - s, py - s, px + s, py + s], outline=cor, width=3*SS)
        elif forma == "chev":
            d.line([(px - s, py - s//2), (px, py + s//2), (px + s, py - s//2)], fill=cor, width=4*SS)
        else:
            naipe(d, tipo, px, py, s * 1.6, cor_naipe)
    # gola
    d.polygon([(cx - 95*SS, ombro_y - 15*SS), (cx + 95*SS, ombro_y - 15*SS), (cx + 70*SS, ombro_y + 35*SS), (cx - 70*SS, ombro_y + 35*SS)], fill=PAPEL, outline=PRETO, width=2*SS)
    for i in range(-4, 5):
        d.line([(cx + i*20*SS, ombro_y - 15*SS), (cx + i*15*SS, ombro_y + 35*SS)], fill=PRETO, width=2*SS)

    # cabeça
    hy = 180 * SS
    cabelo = rnd.choice([AMAR, "#6b3e1f", PRETO])
    d.ellipse([cx - 62*SS, hy - 70*SS, cx + 62*SS, hy + 75*SS], fill=cabelo)
    d.ellipse([cx - 48*SS, hy - 55*SS, cx + 48*SS, hy + 60*SS], fill=PELE, outline=PRETO, width=2*SS)
    olho_dx = rnd.choice([-6, 0, 6]) * SS   # olhar para o lado (assimetria)
    for ex in (-18, 18):
        d.ellipse([cx + ex*SS - 7*SS + olho_dx, hy - 8*SS, cx + ex*SS + 7*SS + olho_dx, hy + 4*SS], fill="white", outline=PRETO)
        d.ellipse([cx + ex*SS - 3*SS + olho_dx, hy - 5*SS, cx + ex*SS + 3*SS + olho_dx, hy + 1*SS], fill=PRETO)
    d.line([(cx, hy), (cx - 6*SS, hy + 22*SS), (cx + 2*SS, hy + 24*SS)], fill=PRETO, width=2*SS)
    d.arc([cx - 18*SS, hy + 22*SS, cx + 18*SS, hy + 42*SS], 20, 160, fill=VERM, width=3*SS)
    if rank == "K":  # barba
        d.chord([cx - 50*SS, hy + 10*SS, cx + 50*SS, hy + 85*SS], 0, 180, fill=cabelo, outline=PRETO)

    # chapéu / coroa
    topo = hy - 60*SS
    if rank == "K":
        pts = [(cx - 60*SS, topo)]
        for i in range(5):
            x = cx - 60*SS + i * 30*SS
            pts += [(x + 15*SS, topo - 60*SS), (x + 30*SS, topo)]
        d.polygon(pts, fill=AMAR, outline=PRETO, width=2*SS)
        for i in range(5):
            x = cx - 45*SS + i * 30*SS
            d.ellipse([x - 6*SS, topo - 66*SS, x + 6*SS, topo - 54*SS], fill=c2, outline=PRETO)
    elif rank == "Q":
        d.chord([cx - 58*SS, topo - 50*SS, cx + 58*SS, topo + 30*SS], 180, 360, fill=AMAR, outline=PRETO, width=2*SS)
        for i in range(-2, 3):
            d.ellipse([cx + i*22*SS - 7*SS, topo - 30*SS, cx + i*22*SS + 7*SS, topo - 16*SS], fill=c1, outline=PRETO)
        d.polygon([(cx - 8*SS, topo - 48*SS), (cx, topo - 70*SS), (cx + 8*SS, topo - 48*SS)], fill=VERM)
    else:  # Valete: boné com pena
        d.pieslice([cx - 65*SS, topo - 40*SS, cx + 65*SS, topo + 30*SS], 180, 360, fill=c2, outline=PRETO, width=2*SS)
        d.rectangle([cx - 70*SS, topo - 6*SS, cx + 70*SS, topo + 6*SS], fill=c3, outline=PRETO)
        d.polygon([(cx + 40*SS, topo - 20*SS), (cx + 120*SS, topo - 95*SS), (cx + 60*SS, topo - 10*SS)], fill=VERM, outline=PRETO)

    # objeto na mão (lado aleatório)
    lado = rnd.choice([-1, 1])
    ox = cx + lado * 120*SS
    if rank == "K":    # espada
        d.rectangle([ox - 5*SS, 120*SS, ox + 5*SS, fy1 - 40*SS], fill="#bbb", outline=PRETO)
        d.rectangle([ox - 30*SS, fy1 - 70*SS, ox + 30*SS, fy1 - 58*SS], fill=AMAR, outline=PRETO)
        d.polygon([(ox - 5*SS, 120*SS), (ox, 95*SS), (ox + 5*SS, 120*SS)], fill="#bbb", outline=PRETO)
    elif rank == "Q":  # flor
        d.line([(ox, fy1 - 40*SS), (ox, 160*SS)], fill="#2e7d32", width=5*SS)
        for a in range(0, 360, 60):
            px, py = ox + 18*SS * math.cos(math.radians(a)), 150*SS + 18*SS * math.sin(math.radians(a))
            d.ellipse([px - 12*SS, py - 12*SS, px + 12*SS, py + 12*SS], fill=c1, outline=PRETO)
        d.ellipse([ox - 9*SS, 141*SS, ox + 9*SS, 159*SS], fill=AMAR)
    else:              # alabarda
        d.line([(ox, fy1 - 20*SS), (ox, 100*SS)], fill="#6b3e1f", width=7*SS)
        d.polygon([(ox, 80*SS), (ox + lado*40*SS, 115*SS), (ox, 135*SS)], fill="#bbb", outline=PRETO)

    # naipe pequeno no canto da moldura (lado oposto ao objeto)
    naipe(d, tipo, cx - lado * 150*SS, 115*SS, 46*SS, cor_naipe)
    indice(d, rank, tipo, 52*SS, 22*SS, cor_naipe)
    return espelhar(meia)

# ---------------- Ás ----------------
def as_(tipo):
    cor = NAIPES[tipo]["cor"]
    carta = Image.new("RGB", (W, H), PAPEL)
    d = ImageDraw.Draw(carta)
    if tipo == "espadas":  # ás de espadas ornamentado, como é tradição
        cx, cy = W // 2, H // 2
        for r, w in ((250, 3), (232, 2)):
            d.ellipse([cx - r*SS, cy - r*SS, cx + r*SS, cy + r*SS], outline=PRETO, width=w*SS)
        for a in range(0, 360, 15):
            x1, y1 = cx + 232*SS*math.cos(math.radians(a)), cy + 232*SS*math.sin(math.radians(a))
            x2, y2 = cx + 250*SS*math.cos(math.radians(a + 7)), cy + 250*SS*math.sin(math.radians(a + 7))
            d.line([(x1, y1), (x2, y2)], fill=PRETO, width=2*SS)
        naipe(d, tipo, cx, cy, 340*SS, PRETO)
        d.text((cx, cy + 40*SS), "✦", font=fsim(60*SS), fill=PAPEL, anchor="mm")
        d.text((cx, cy + 300*SS), "BARALHO DE TESTE", font=fnt(26*SS), fill=PRETO, anchor="mm")
    else:
        naipe(d, tipo, W // 2, H // 2, 220*SS, cor)
    indice(d, "A", tipo, 52*SS, 22*SS, cor)
    carta.paste(carta.crop((0, 0, 110*SS, 190*SS)).rotate(180), (W - 110*SS, H - 190*SS))
    return carta

# ---------------- Cartas numéricas ----------------
PIPS = {
    4:  [(0.28, 0.2), (0.72, 0.2), (0.28, 0.8), (0.72, 0.8)],
    6:  [(x, y) for y in (0.2, 0.5, 0.8) for x in (0.28, 0.72)],
    10: [(x, y) for y in (0.18, 0.39, 0.61, 0.82) for x in (0.28, 0.72)] + [(0.5, 0.285), (0.5, 0.715)],
}

def numerica(n, tipo):
    cor = NAIPES[tipo]["cor"]
    carta = Image.new("RGB", (W, H), PAPEL)
    d = ImageDraw.Draw(carta)
    s = 92 * SS
    x0, x1, y0, y1 = 110*SS, 520*SS, 110*SS, 770*SS
    for px, py in PIPS[n]:
        tile = Image.new("RGBA", (int(s * 1.3), int(s * 1.3)), (0, 0, 0, 0))
        naipe(ImageDraw.Draw(tile), tipo, tile.width / 2, tile.height / 2, s, cor)
        if py > 0.5:
            tile = tile.rotate(180)
        cx, cy = x0 + px * (x1 - x0), y0 + py * (y1 - y0)
        carta.paste(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2)), tile)
    indice(d, str(n), tipo, 52*SS, 22*SS, cor)
    carta.paste(carta.crop((0, 0, 110*SS, 190*SS)).rotate(180), (W - 110*SS, H - 190*SS))
    return carta

# ---------------- Joker ----------------
def joker(colorido):
    rnd = random.Random(7 if colorido else 8)
    carta = Image.new("RGB", (W, H), PAPEL)
    d = ImageDraw.Draw(carta)
    cores = [VERM, AZUL, AMAR, "#2e7d32"] if colorido else [PRETO, "#555", PRETO, "#888"]
    cx, cy = W // 2, 430*SS
    # chapéu de bobo com 3 pontas e guizos
    pontas = [(cx - 190*SS, 170*SS), (cx, 90*SS), (cx + 190*SS, 170*SS)]
    for i, (px, py) in enumerate(pontas):
        d.polygon([(cx - 80*SS + i*50*SS, cy - 90*SS), (px, py), (cx - 20*SS + i*50*SS, cy - 90*SS)], fill=cores[i], outline=PRETO, width=2*SS)
        d.ellipse([px - 18*SS, py - 18*SS, px + 18*SS, py + 18*SS], fill=AMAR if colorido else "#ccc", outline=PRETO, width=2*SS)
    # cara
    d.ellipse([cx - 85*SS, cy - 100*SS, cx + 85*SS, cy + 90*SS], fill=PELE if colorido else "#eee", outline=PRETO, width=3*SS)
    for ex in (-32, 32):
        d.polygon([(cx + ex*SS, cy - 40*SS), (cx + ex*SS + 14*SS, cy - 25*SS), (cx + ex*SS, cy - 10*SS), (cx + ex*SS - 14*SS, cy - 25*SS)], fill=cores[1], outline=PRETO)
    d.ellipse([cx - 14*SS, cy - 5*SS, cx + 14*SS, cy + 23*SS], fill=VERM if colorido else PRETO)
    d.arc([cx - 50*SS, cy + 10*SS, cx + 50*SS, cy + 65*SS], 10, 170, fill=PRETO, width=5*SS)
    # gola aos losangos
    for i in range(-5, 6):
        x = cx + i * 34*SS
        d.polygon([(x, cy + 85*SS), (x + 17*SS, cy + 135*SS), (x, cy + 185*SS), (x - 17*SS, cy + 135*SS)], fill=cores[i % 4], outline=PRETO)
    # corpo xadrez
    for r in range(5):
        for c in range(8):
            x0, y0 = 95*SS + c*55*SS, cy + 190*SS + r*42*SS
            d.rectangle([x0, y0, x0 + 55*SS, y0 + 42*SS], fill=cores[(r + c) % 2 * 2 + rnd.randint(0, 1)], outline=PRETO)
    # estrelas espalhadas
    for _ in range(10):
        sx, sy = rnd.randint(60, 570)*SS, rnd.randint(60, 300)*SS
        d.text((sx, sy), "★", font=fsim(rnd.randint(20, 40)*SS), fill=rnd.choice(cores), anchor="mm")
    # texto JOKER na vertical, nos dois cantos
    for i, ch in enumerate("JOKER"):
        d.text((45*SS, 40*SS + i*52*SS), ch, font=fnt(46*SS), fill=cores[0], anchor="mt")
    canto = carta.crop((10*SS, 30*SS, 85*SS, 310*SS)).rotate(180)
    carta.paste(canto, (W - 85*SS, H - 310*SS))
    return carta

# ---------------- Cartas temáticas aleatórias ----------------
def tematica(nome, seed):
    rnd = random.Random(seed)
    carta = Image.new("RGB", (W, H), "#efe6d2")
    d = ImageDraw.Draw(carta)
    pal = ["#1d3557", "#e63946", "#2a9d8f", "#f4a261", "#6a4c93", "#264653", "#e9c46a", "#8d5524"]
    for _ in range(150):
        c = rnd.choice(pal)
        x, y = rnd.randint(-40, 630)*SS, rnd.randint(-40, 880)*SS
        s = rnd.randint(10, 80)*SS
        t = rnd.random()
        if t < 0.35:
            d.polygon([(x + rnd.randint(-s, s), y + rnd.randint(-s, s)) for _ in range(rnd.randint(3, 6))], fill=c)
        elif t < 0.6:
            d.ellipse([x, y, x + s, y + s], outline=c, width=rnd.randint(2, 6)*SS)
        elif t < 0.85:
            d.line([x, y, x + rnd.randint(-150, 150)*SS, y + rnd.randint(-150, 150)*SS], fill=c, width=rnd.randint(2, 6)*SS)
        else:
            d.rectangle([x, y, x + s, y + s // 2], fill=c)
    cx, cy = W // 2 + rnd.randint(-30, 30)*SS, H // 2 - 30*SS
    d.ellipse([cx - 210*SS, cy - 210*SS, cx + 210*SS, cy + 210*SS], fill="#111")
    ouro = "#e9c46a"
    if nome == "Chave":
        d.ellipse([cx - 150*SS, cy - 80*SS, cx - 10*SS, cy + 60*SS], outline=ouro, width=26*SS)
        d.rectangle([cx - 20*SS, cy - 16*SS, cx + 160*SS, cy + 12*SS], fill=ouro)
        for i, h in enumerate((60, 40, 70)):
            d.rectangle([cx + 70*SS + i*30*SS, cy + 12*SS, cx + 88*SS + i*30*SS, cy + h*SS], fill=ouro)
    elif nome == "Lua":
        d.ellipse([cx - 140*SS, cy - 140*SS, cx + 140*SS, cy + 140*SS], fill=ouro)
        d.ellipse([cx - 70*SS, cy - 170*SS, cx + 180*SS, cy + 100*SS], fill="#111")
        for _ in range(7):
            d.text((cx + rnd.randint(0, 170)*SS, cy + rnd.randint(-160, 160)*SS), "★", font=fsim(rnd.randint(18, 34)*SS), fill="white", anchor="mm")
    elif nome == "Ampulheta":
        d.rectangle([cx - 120*SS, cy - 170*SS, cx + 120*SS, cy - 145*SS], fill=ouro)
        d.rectangle([cx - 120*SS, cy + 145*SS, cx + 120*SS, cy + 170*SS], fill=ouro)
        d.polygon([(cx - 95*SS, cy - 145*SS), (cx + 95*SS, cy - 145*SS), (cx + 12*SS, cy), (cx + 95*SS, cy + 145*SS), (cx - 95*SS, cy + 145*SS), (cx - 12*SS, cy)], outline=ouro, width=8*SS)
        d.polygon([(cx - 60*SS, cy - 100*SS), (cx + 60*SS, cy - 100*SS), (cx, cy - 10*SS)], fill="#f4a261")
        d.polygon([(cx - 85*SS, cy + 140*SS), (cx + 85*SS, cy + 140*SS), (cx, cy + 70*SS)], fill="#f4a261")
    else:  # Bússola
        d.ellipse([cx - 160*SS, cy - 160*SS, cx + 160*SS, cy + 160*SS], outline=ouro, width=10*SS)
        d.polygon([(cx, cy - 150*SS), (cx + 28*SS, cy), (cx, cy + 150*SS), (cx - 28*SS, cy)], fill="#e63946")
        d.polygon([(cx, cy + 150*SS), (cx + 28*SS, cy), (cx - 28*SS, cy)], fill="white")
        d.polygon([(cx - 120*SS, cy), (cx, cy + 20*SS), (cx + 90*SS, cy), (cx, cy - 20*SS)], fill=ouro)
        d.text((cx, cy - 185*SS), "N", font=fnt(40*SS), fill="white", anchor="mm")
    d.text((W // 2, H - 80*SS), nome.upper(), font=fnt(48*SS), fill="#111", anchor="mm")
    d.rectangle([5*SS, 5*SS, W - 5*SS, H - 5*SS], outline="#111", width=10*SS)
    return carta

# ---------------- Gerar tudo ----------------
def guardar(img, ficheiro):
    img = img.resize((W // SS, H // SS), Image.LANCZOS)
    img.save(FOTOS / ficheiro)

manifesto = [{"ficheiro": "carta-teste.png", "nome": "Carta de Teste", "cor": "#e63946"}]
RANKS = [("A", "Ás"), ("K", "Rei"), ("Q", "Dama"), ("J", "Valete"), ("10", "10"), ("6", "6"), ("4", "4")]
for tipo, info in NAIPES.items():
    for rank, nome_rank in RANKS:
        img = as_(tipo) if rank == "A" else numerica(int(rank), tipo) if rank.isdigit() else figura(rank, tipo)
        ficheiro = f"{rank}-{tipo}.png"
        for _ in (0,):
            moldura(ImageDraw.Draw(img))
        guardar(img, ficheiro)
        manifesto.append({"ficheiro": ficheiro, "nome": f"{nome_rank} de {info['nome']}", "cor": "#c8102e" if info["cor"] == VERM else "#457b9d"})
for colorido, ficheiro, nome in ((True, "joker-cor.png", "Joker a cores"), (False, "joker-preto.png", "Joker preto")):
    img = joker(colorido); moldura(ImageDraw.Draw(img)); guardar(img, ficheiro)
    manifesto.append({"ficheiro": ficheiro, "nome": nome, "cor": "#6a4c93"})
for i, nome in enumerate(("Chave", "Lua", "Ampulheta", "Bússola")):
    ficheiro = f"tema-{nome.lower().replace('ú', 'u')}.png"
    guardar(tematica(nome, 100 + i), ficheiro)
    manifesto.append({"ficheiro": ficheiro, "nome": nome, "cor": "#2a9d8f"})

(SCRATCH / "manifesto.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=1), encoding="utf-8")

# Folha de contacto para revisão
cols = 6
thumb = (158, 221)
rows = math.ceil(len(manifesto) / cols)
folha = Image.new("RGB", (cols * (thumb[0] + 10) + 10, rows * (thumb[1] + 10) + 10), "#444")
for i, m in enumerate(manifesto):
    im = Image.open(FOTOS / m["ficheiro"]).resize(thumb)
    folha.paste(im, (10 + (i % cols) * (thumb[0] + 10), 10 + (i // cols) * (thumb[1] + 10)))
folha.save(SCRATCH / "folha.png")
print(len(manifesto), "cartas")
