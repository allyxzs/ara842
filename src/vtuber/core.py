"""Núcleo do ARA 842 VTuber Studio.

Avatar SVG gerado por parâmetros, cenários desenhados em SVG, overlays de
chat/alerta e roteiro de live com horários — tudo determinístico, offline e
só com a biblioteca padrão. Nenhum dado sai da máquina: o avatar é um desenho
vetorial montado aqui, sem câmera, sem captura de rosto e sem nuvem.
"""
import hashlib
import re
from xml.sax.saxutils import escape

DATA_REFERENCIA = "2026-12-15"

ESTILOS_CABELO = ("longo", "curto", "maria_chiquinha", "moicano")
EXPRESSOES = ("neutra", "feliz", "piscando", "surpresa", "triste")
ACESSORIOS = ("nenhum", "orelhas_gato", "fones", "laco", "oculos")
TONS_PELE = {
    "claro": "#ffe3c9", "medio": "#f2c49b", "moreno": "#c98a5e",
    "escuro": "#8a5a3b", "fantasia": "#d9e8ff",
}
TIPOS_ALERTA = {
    "seguidor": "Novo seguidor!",
    "inscricao": "Nova inscrição!",
    "doacao": "Doação recebida!",
    "raid": "Raid chegando!",
}

CENARIOS = {
    "quarto_neon": {
        "nome": "Quarto neon", "fundo": "#241b3a", "parede": "#322552",
        "detalhe": "#ff5da2", "detalhe2": "#39d0d8", "texto": "#ffffff",
        "descricao": "Parede roxa, pôsteres, prateleira e fita LED.",
    },
    "biblioteca": {
        "nome": "Biblioteca", "fundo": "#3a2a1c", "parede": "#543d28",
        "detalhe": "#c9a227", "detalhe2": "#7a4a2b", "texto": "#fff6e0",
        "descricao": "Estantes de madeira cheias de livros coloridos.",
    },
    "praia": {
        "nome": "Praia", "fundo": "#bfe8f5", "parede": "#8fd4ec",
        "detalhe": "#ffb703", "detalhe2": "#2a9d8f", "texto": "#12303a",
        "descricao": "Céu claro, sol, mar e areia.",
    },
    "espaco": {
        "nome": "Espaço", "fundo": "#0b1026", "parede": "#141b3d",
        "detalhe": "#ffd166", "detalhe2": "#8ecae6", "texto": "#ffffff",
        "descricao": "Fundo estrelado com um planeta ao fundo.",
    },
    "cafe": {
        "nome": "Café", "fundo": "#f3e2c7", "parede": "#e8cf9f",
        "detalhe": "#9c6644", "detalhe2": "#606c38", "texto": "#3a2a1c",
        "descricao": "Quadro de cardápio, luminárias e balcão.",
    },
}

_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
_HORA = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")


class ErroVTuber(ValueError):
    """Entrada inválida para o estúdio."""


def _cor(valor, campo):
    if not isinstance(valor, str) or not _HEX.match(valor):
        raise ErroVTuber(f"{campo} deve ser cor hex #rrggbb (recebi {valor!r})")
    return valor.lower()


def _escolha(valor, opcoes, campo):
    if valor not in opcoes:
        raise ErroVTuber(
            f"{campo} deve ser um de {', '.join(opcoes)} (recebi {valor!r})")
    return valor


def validar_avatar(bruto=None):
    """Normaliza e valida os parâmetros do avatar."""
    b = dict(bruto or {})
    nome = str(b.get("nome") or "Luna Pixel").strip()[:40]
    if not nome:
        raise ErroVTuber("nome do avatar não pode ser vazio")
    pele = b.get("pele", "claro")
    if pele not in TONS_PELE:
        raise ErroVTuber(
            f"pele deve ser um de {', '.join(TONS_PELE)} (recebi {pele!r})")
    boca = float(b.get("boca_abertura", 0.35))
    if not 0.0 <= boca <= 1.0:
        raise ErroVTuber("boca_abertura deve ficar entre 0 e 1")
    inclinacao = float(b.get("inclinacao", 0))
    if not -15 <= inclinacao <= 15:
        raise ErroVTuber("inclinacao deve ficar entre -15 e 15 graus")
    return {
        "nome": nome,
        "cabelo": _escolha(b.get("cabelo", "longo"), ESTILOS_CABELO, "cabelo"),
        "cor_cabelo": _cor(b.get("cor_cabelo", "#7b4bb7"), "cor_cabelo"),
        "cor_olhos": _cor(b.get("cor_olhos", "#2a9d8f"), "cor_olhos"),
        "pele": pele,
        "cor_roupa": _cor(b.get("cor_roupa", "#ff5da2"), "cor_roupa"),
        "acessorio": _escolha(b.get("acessorio", "orelhas_gato"),
                              ACESSORIOS, "acessorio"),
        "expressao": _escolha(b.get("expressao", "feliz"),
                              EXPRESSOES, "expressao"),
        "boca_abertura": round(boca, 3),
        "inclinacao": round(inclinacao, 2),
    }


def _olhos(p):
    cor, exp = p["cor_olhos"], p["expressao"]
    if exp == "feliz":  # arcos ^ ^
        return ('<path d="M138 196 Q156 178 174 196" fill="none" '
                'stroke="#26202b" stroke-width="6" stroke-linecap="round"/>'
                '<path d="M226 196 Q244 178 262 196" fill="none" '
                'stroke="#26202b" stroke-width="6" stroke-linecap="round"/>')
    if exp == "piscando":
        return ('<path d="M140 194 Q156 202 172 194" fill="none" '
                'stroke="#26202b" stroke-width="6" stroke-linecap="round"/>'
                '<path d="M228 194 Q244 202 260 194" fill="none" '
                'stroke="#26202b" stroke-width="6" stroke-linecap="round"/>')
    r = 15 if exp == "surpresa" else 12
    sobrancelha = ""
    if exp == "triste":
        sobrancelha = ('<path d="M138 168 L174 178" stroke="#26202b" '
                       'stroke-width="5" stroke-linecap="round"/>'
                       '<path d="M262 168 L226 178" stroke="#26202b" '
                       'stroke-width="5" stroke-linecap="round"/>')
    elif exp == "surpresa":
        sobrancelha = ('<path d="M140 164 Q156 156 172 164" fill="none" '
                       'stroke="#26202b" stroke-width="5" stroke-linecap="round"/>'
                       '<path d="M228 164 Q244 156 260 164" fill="none" '
                       'stroke="#26202b" stroke-width="5" stroke-linecap="round"/>')
    olhos = ""
    for cx in (156, 244):
        olhos += (f'<ellipse cx="{cx}" cy="194" rx="14" ry="{r + 4}" fill="#ffffff"/>'
                  f'<circle cx="{cx}" cy="196" r="{r - 3}" fill="{cor}"/>'
                  f'<circle cx="{cx}" cy="196" r="4" fill="#26202b"/>'
                  f'<circle cx="{cx - 4}" cy="190" r="3" fill="#ffffff"/>')
    return sobrancelha + olhos


def _cabelo(p, camada):
    cor, estilo = p["cor_cabelo"], p["cabelo"]
    if camada == "tras":
        if estilo == "longo":
            return (f'<rect x="104" y="66" width="192" height="252" rx="92" '
                    f'fill="{cor}"/>')
        if estilo == "maria_chiquinha":
            return (f'<ellipse cx="96" cy="216" rx="40" ry="96" fill="{cor}"/>'
                    f'<ellipse cx="304" cy="216" rx="40" ry="96" fill="{cor}"/>')
        return ""
    if estilo == "moicano":
        return (f'<path d="M168 118 L182 40 L198 96 L214 30 L228 96 L244 46 '
                f'L240 122 Q200 96 168 118 Z" fill="{cor}"/>')
    franja = (f'<path d="M122 188 Q116 84 200 78 Q284 84 278 188 '
              f'Q252 128 224 150 Q204 118 178 148 Q146 124 122 188 Z" '
              f'fill="{cor}"/>')
    if estilo == "maria_chiquinha":
        franja += ('<circle cx="118" cy="128" r="13" fill="#ffd166"/>'
                   '<circle cx="282" cy="128" r="13" fill="#ffd166"/>')
    return franja


def _acessorio(p):
    tipo = p["acessorio"]
    if tipo == "orelhas_gato":
        cor = p["cor_cabelo"]
        return (f'<path d="M132 104 L118 44 L176 74 Z" fill="{cor}"/>'
                f'<path d="M136 92 L130 60 L162 76 Z" fill="#ffb3c9"/>'
                f'<path d="M268 104 L282 44 L224 74 Z" fill="{cor}"/>'
                f'<path d="M264 92 L270 60 L238 76 Z" fill="#ffb3c9"/>')
    if tipo == "fones":
        return ('<path d="M118 210 Q112 84 200 80 Q288 84 282 210" fill="none" '
                'stroke="#26202b" stroke-width="14"/>'
                '<rect x="98" y="196" width="34" height="58" rx="14" fill="#26202b"/>'
                '<rect x="268" y="196" width="34" height="58" rx="14" fill="#26202b"/>'
                '<rect x="106" y="210" width="18" height="30" rx="8" fill="#ff5da2"/>'
                '<rect x="276" y="210" width="18" height="30" rx="8" fill="#ff5da2"/>'
                '<path d="M282 254 Q262 292 224 292" fill="none" stroke="#26202b" '
                'stroke-width="7" stroke-linecap="round"/>'
                '<circle cx="220" cy="292" r="8" fill="#26202b"/>')
    if tipo == "laco":
        return ('<ellipse cx="246" cy="84" rx="30" ry="17" fill="#ff5da2" '
                'transform="rotate(-24 246 84)"/>'
                '<ellipse cx="292" cy="84" rx="30" ry="17" fill="#ff5da2" '
                'transform="rotate(24 292 84)"/>'
                '<circle cx="269" cy="86" r="11" fill="#d6336c"/>')
    if tipo == "oculos":
        return ('<circle cx="156" cy="194" r="30" fill="none" stroke="#26202b" '
                'stroke-width="6"/>'
                '<circle cx="244" cy="194" r="30" fill="none" stroke="#26202b" '
                'stroke-width="6"/>'
                '<path d="M186 190 Q200 182 214 190" fill="none" '
                'stroke="#26202b" stroke-width="6"/>')
    return ""


def _avatar_grupo(p):
    """Conteúdo do avatar numa caixa 400x400 (reutilizável na cena)."""
    pele = TONS_PELE[p["pele"]]
    boca_ry = 2 + p["boca_abertura"] * 15
    boca = (f'<ellipse cx="200" cy="246" rx="15" ry="{boca_ry:.1f}" '
            f'fill="#8c3b54"/>')
    if p["expressao"] == "feliz" and p["boca_abertura"] < 0.2:
        boca = ('<path d="M182 240 Q200 258 218 240" fill="none" '
                'stroke="#8c3b54" stroke-width="6" stroke-linecap="round"/>')
    if p["expressao"] == "triste":
        boca = ('<path d="M184 254 Q200 242 216 254" fill="none" '
                'stroke="#8c3b54" stroke-width="6" stroke-linecap="round"/>')
    return (
        f'<g transform="rotate({p["inclinacao"]} 200 220)">'
        + _cabelo(p, "tras")
        + f'<rect x="182" y="252" width="36" height="44" rx="12" fill="{pele}"/>'
        + f'<path d="M96 400 Q104 312 168 296 L200 330 L232 296 '
          f'Q296 312 304 400 Z" fill="{p["cor_roupa"]}"/>'
        + '<path d="M168 296 L200 330 L232 296 L218 288 L200 308 L182 288 Z" '
          'fill="#ffffff" opacity="0.85"/>'
        + f'<ellipse cx="200" cy="192" rx="74" ry="84" fill="{pele}"/>'
        + '<ellipse cx="140" cy="228" rx="15" ry="8" fill="#ffb3c9" opacity="0.8"/>'
        + '<ellipse cx="260" cy="228" rx="15" ry="8" fill="#ffb3c9" opacity="0.8"/>'
        + '<path d="M200 208 Q206 220 198 224" fill="none" stroke="#c98a5e" '
          'stroke-width="4" stroke-linecap="round"/>'
        + _olhos(p) + boca
        + _cabelo(p, "frente") + _acessorio(p)
        + '</g>'
        + f'<rect x="118" y="356" width="164" height="34" rx="17" '
          f'fill="#26202b" opacity="0.88"/>'
        + f'<text x="200" y="379" text-anchor="middle" font-family="sans-serif" '
          f'font-size="19" font-weight="bold" fill="#ffffff">'
          f'{escape(p["nome"])}</text>')


def avatar_svg(bruto=None):
    """SVG 400x400 do avatar a partir dos parâmetros."""
    p = validar_avatar(bruto)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" '
            f'role="img" aria-label="Avatar de {escape(p["nome"])}">'
            + _avatar_grupo(p) + '</svg>')


def _cenario_fundo(cenario_id):
    c = CENARIOS[cenario_id]
    partes = [f'<rect width="800" height="450" fill="{c["fundo"]}"/>',
              f'<rect width="800" height="330" fill="{c["parede"]}"/>']
    if cenario_id == "quarto_neon":
        partes += [
            '<rect x="52" y="52" width="128" height="164" rx="6" fill="#1b1430"/>',
            f'<rect x="64" y="64" width="104" height="140" fill="{c["detalhe2"]}" opacity="0.55"/>',
            f'<circle cx="116" cy="112" r="26" fill="{c["detalhe"]}"/>',
            f'<rect x="596" y="60" width="140" height="96" rx="6" fill="{c["detalhe"]}" opacity="0.8"/>',
            '<rect x="580" y="196" width="180" height="10" fill="#1b1430"/>',
            '<rect x="596" y="160" width="22" height="36" fill="#ffd166"/>',
            '<rect x="624" y="152" width="22" height="44" fill="#39d0d8"/>',
            '<rect x="652" y="166" width="22" height="30" fill="#ff5da2"/>',
            f'<rect x="0" y="322" width="800" height="8" fill="{c["detalhe"]}"/>',
        ]
    elif cenario_id == "biblioteca":
        cores = ["#a44a3f", "#c9a227", "#4f772d", "#31572c", "#7a4a2b", "#5e548e"]
        for prateleira in range(3):
            y = 56 + prateleira * 96
            partes.append(f'<rect x="36" y="{y + 66}" width="728" height="10" fill="#2e2015"/>')
            for i in range(26):
                x = 48 + i * 28
                h = 48 + (i * 7 + prateleira * 13) % 18
                partes.append(
                    f'<rect x="{x}" y="{y + 66 - h}" width="20" height="{h}" '
                    f'fill="{cores[(i + prateleira) % len(cores)]}"/>')
    elif cenario_id == "praia":
        partes += [
            f'<circle cx="676" cy="86" r="44" fill="{c["detalhe"]}"/>',
            '<ellipse cx="150" cy="80" rx="76" ry="24" fill="#ffffff" opacity="0.9"/>',
            '<ellipse cx="420" cy="58" rx="60" ry="18" fill="#ffffff" opacity="0.8"/>',
            f'<rect y="252" width="800" height="86" fill="{c["detalhe2"]}"/>',
            '<path d="M0 252 Q100 236 200 252 T400 252 T600 252 T800 252 '
            'V268 H0 Z" fill="#ffffff" opacity="0.7"/>',
            '<rect y="338" width="800" height="112" fill="#f4d58d"/>',
        ]
    elif cenario_id == "espaco":
        for i in range(70):
            x = (i * 137) % 800
            y = (i * 89) % 320
            r = 1.5 + (i % 3)
            partes.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" '
                          f'opacity="{0.45 + (i % 5) * 0.12:.2f}"/>')
        partes += [
            '<circle cx="664" cy="116" r="58" fill="#8ecae6"/>',
            '<ellipse cx="664" cy="116" rx="104" ry="22" fill="none" '
            'stroke="#ffd166" stroke-width="9" transform="rotate(-14 664 116)"/>',
            '<circle cx="104" cy="262" r="30" fill="#cdb4db"/>',
        ]
    elif cenario_id == "cafe":
        partes += [
            '<rect x="70" y="56" width="210" height="150" rx="8" fill="#2f3e2e"/>',
            '<text x="175" y="92" text-anchor="middle" font-family="sans-serif" '
            'font-size="24" fill="#f3e2c7">CARDÁPIO</text>',
        ]
        for i, item in enumerate(("café ..... 8", "bolo .... 12", "chá ...... 6")):
            partes.append(
                f'<text x="96" y="{128 + i * 30}" font-family="monospace" '
                f'font-size="19" fill="#f3e2c7">{item}</text>')
        for x in (470, 610, 720):
            partes += [f'<line x1="{x}" y1="0" x2="{x}" y2="64" stroke="#3a2a1c" stroke-width="4"/>',
                       f'<path d="M{x - 34} 96 L{x} 60 L{x + 34} 96 Z" fill="{c["detalhe"]}"/>',
                       f'<circle cx="{x}" cy="102" r="10" fill="#ffd166"/>']
        partes.append(f'<rect y="336" width="800" height="114" fill="{c["detalhe"]}"/>')
    return "".join(partes)


def _chat_svg(mensagens, x=566, y=236, largura=216):
    linhas = [f'<rect x="{x}" y="{y}" width="{largura}" height="196" rx="12" '
              'fill="#14101f" opacity="0.82"/>',
              f'<text x="{x + 14}" y="{y + 28}" font-family="sans-serif" '
              'font-size="16" font-weight="bold" fill="#ffd166">CHAT</text>']
    for i, m in enumerate(mensagens[-6:]):
        texto = f'{m["usuario"]}: {m["texto"]}'
        texto = texto[:29] + "…" if len(texto) > 30 else texto
        linhas.append(
            f'<text x="{x + 14}" y="{y + 58 + i * 24}" font-family="sans-serif" '
            f'font-size="14" fill="#f4f1ea">{escape(texto)}</text>')
    return "".join(linhas)


def _alerta_svg(alerta, x=190, y=18, largura=420):
    titulo = TIPOS_ALERTA[alerta["tipo"]]
    return (f'<rect x="{x}" y="{y}" width="{largura}" height="74" rx="16" '
            'fill="#26202b" opacity="0.92"/>'
            f'<rect x="{x}" y="{y}" width="10" height="74" rx="5" fill="#ff5da2"/>'
            f'<text x="{x + largura // 2}" y="{y + 32}" text-anchor="middle" '
            'font-family="sans-serif" font-size="22" font-weight="bold" '
            f'fill="#ffd166">{escape(titulo)}</text>'
            f'<text x="{x + largura // 2}" y="{y + 58}" text-anchor="middle" '
            'font-family="sans-serif" font-size="17" fill="#ffffff">'
            f'{escape(alerta["nome"])}'
            + (f' — {escape(alerta["mensagem"])}' if alerta.get("mensagem") else "")
            + '</text>')


def validar_chat(bruto):
    mensagens = []
    for m in bruto or []:
        if not isinstance(m, dict):
            raise ErroVTuber("cada mensagem do chat deve ser um objeto")
        usuario = str(m.get("usuario") or "").strip()[:24]
        texto = str(m.get("texto") or "").strip()[:120]
        if not usuario or not texto:
            raise ErroVTuber("mensagem do chat precisa de usuario e texto")
        mensagens.append({"usuario": usuario, "texto": texto})
    if len(mensagens) > 50:
        raise ErroVTuber("chat com no máximo 50 mensagens")
    return mensagens


def validar_alerta(bruto):
    if not bruto:
        return None
    if not isinstance(bruto, dict):
        raise ErroVTuber("alerta deve ser um objeto")
    tipo = _escolha(bruto.get("tipo", "seguidor"), tuple(TIPOS_ALERTA), "tipo do alerta")
    nome = str(bruto.get("nome") or "").strip()[:40]
    if not nome:
        raise ErroVTuber("alerta precisa do nome de quem chegou")
    return {"tipo": tipo, "nome": nome,
            "mensagem": str(bruto.get("mensagem") or "").strip()[:60]}


def overlay_svg(tipo, dados=None):
    """Overlay transparente 800x450: chat, alerta ou tela de espera."""
    dados = dados or {}
    if tipo == "chat":
        corpo = _chat_svg(validar_chat(dados.get("mensagens")))
    elif tipo == "alerta":
        alerta = validar_alerta(dados)
        if alerta is None:
            raise ErroVTuber("overlay de alerta precisa de tipo e nome")
        corpo = _alerta_svg(alerta)
    elif tipo in ("comecando", "ja_volto"):
        titulo = "A LIVE JÁ VAI COMEÇAR" if tipo == "comecando" else "JÁ VOLTO"
        sub = str(dados.get("subtitulo") or "pega a pipoca e fica aí")[:60]
        corpo = ('<rect width="800" height="450" fill="#241b3a"/>'
                 '<circle cx="400" cy="168" r="72" fill="none" stroke="#ff5da2" '
                 'stroke-width="10"/>'
                 '<circle cx="400" cy="168" r="46" fill="none" stroke="#39d0d8" '
                 'stroke-width="6"/>'
                 f'<text x="400" y="312" text-anchor="middle" '
                 'font-family="sans-serif" font-size="40" font-weight="bold" '
                 f'fill="#ffffff">{titulo}</text>'
                 f'<text x="400" y="352" text-anchor="middle" '
                 'font-family="sans-serif" font-size="20" fill="#ffd166">'
                 f'{escape(sub)}</text>')
    else:
        raise ErroVTuber("overlay deve ser chat, alerta, comecando ou ja_volto")
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 450">'
            + corpo + '</svg>')


def cena_svg(avatar=None, cenario="quarto_neon", chat=None, alerta=None,
             tema=""):
    """Cena completa 800x450: cenário + avatar + overlays."""
    _escolha(cenario, tuple(CENARIOS), "cenario")
    p = validar_avatar(avatar)
    mensagens = validar_chat(chat)
    alerta_ok = validar_alerta(alerta)
    partes = [_cenario_fundo(cenario),
              '<g transform="translate(216 8) scale(0.92)">'
              + _avatar_grupo(p) + '</g>']
    if tema:
        partes.append(
            '<rect x="24" y="384" width="430" height="48" rx="12" '
            'fill="#14101f" opacity="0.85"/>'
            f'<text x="44" y="415" font-family="sans-serif" font-size="20" '
            f'font-weight="bold" fill="#ffffff">{escape(str(tema)[:44])}</text>')
    if mensagens:
        partes.append(_chat_svg(mensagens))
    if alerta_ok:
        partes.append(_alerta_svg(alerta_ok))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 450" '
            f'role="img" aria-label="Cena de {escape(p["nome"])}">'
            + "".join(partes) + '</svg>')


def _minutos(hora):
    m = _HORA.match(str(hora or ""))
    if not m:
        raise ErroVTuber(f"hora deve ser HH:MM (recebi {hora!r})")
    return int(m.group(1)) * 60 + int(m.group(2))


def _hora(minutos):
    minutos %= 24 * 60
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


_BLOCOS_PADRAO = [
    ("Abertura", 0.10, "Tela de espera, boas-vindas e recados", "comecando", 55),
    ("Conversa com o chat", 0.20, "Ler mensagens e contar a semana", "chat", 80),
    ("Tema principal", 0.45, "O conteúdo prometido no título da live", "chat", 100),
    ("Interação e desafios", 0.15, "Enquete, desafios e leitura de alertas", "alerta", 90),
    ("Encerramento", 0.10, "Agradecer, raid para um colega e despedida", "alerta", 65),
]

CHECKLIST = [
    "Testar microfone e fones (ouvir a própria voz no retorno)",
    "Conferir avatar: boca acompanha a fala e olhos piscam",
    "Cenário e overlays carregados (chat, alerta, tela de espera)",
    "Título e categoria da live escritos",
    "Garrafa de água e pausa combinada a cada hora",
    "Moderação avisada e palavras bloqueadas revisadas",
    "Celular no silencioso e notificações desligadas",
    "Botão de gravar/encerrar localizado antes de começar",
]


def roteiro_live(tema="Live de conversa", inicio="20:00", duracao_min=90,
                 segmentos=None, cenario="quarto_neon"):
    """Roteiro com blocos, horários de relógio e checklist pré-live."""
    _escolha(cenario, tuple(CENARIOS), "cenario")
    duracao = int(duracao_min)
    if not 15 <= duracao <= 480:
        raise ErroVTuber("duracao_min deve ficar entre 15 e 480")
    base = _minutos(inicio)
    if segmentos:
        brutos = []
        for s in segmentos:
            if not isinstance(s, dict):
                raise ErroVTuber("cada segmento deve ser um objeto")
            titulo = str(s.get("titulo") or "").strip()[:60]
            minutos = int(s.get("duracao_min") or 0)
            if not titulo or minutos <= 0:
                raise ErroVTuber("segmento precisa de titulo e duracao_min > 0")
            brutos.append((titulo, minutos,
                           str(s.get("objetivo") or "")[:120],
                           str(s.get("overlay") or "chat"), 75))
        if sum(b[1] for b in brutos) != duracao:
            raise ErroVTuber(
                f"segmentos somam {sum(b[1] for b in brutos)} min, "
                f"mas duracao_min é {duracao}")
    else:
        brutos, acumulado = [], 0
        for i, (titulo, fracao, objetivo, overlay, chat_pct) in enumerate(
                _BLOCOS_PADRAO):
            if i == len(_BLOCOS_PADRAO) - 1:
                minutos = duracao - acumulado
            else:
                minutos = max(1, round(duracao * fracao))
                acumulado += minutos
            brutos.append((titulo, minutos, objetivo, overlay, chat_pct))
    blocos, cursor = [], 0
    for titulo, minutos, objetivo, overlay, chat_pct in brutos:
        blocos.append({
            "titulo": titulo, "duracao_min": minutos,
            "inicio": _hora(base + cursor),
            "fim": _hora(base + cursor + minutos),
            "objetivo": objetivo, "overlay": overlay,
            "cenario": cenario, "chat_esperado_pct": chat_pct,
        })
        cursor += minutos
    return {
        "tema": str(tema)[:80], "inicio": _hora(base),
        "fim": _hora(base + duracao), "duracao_min": duracao,
        "blocos": blocos, "checklist": list(CHECKLIST),
    }


def _luminancia(cor):
    canais = [int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    canais = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
              for c in canais]
    return 0.2126 * canais[0] + 0.7152 * canais[1] + 0.0722 * canais[2]


def contraste(cor_a, cor_b):
    """Razão de contraste WCAG entre duas cores #rrggbb."""
    la, lb = _luminancia(_cor(cor_a, "cor_a")), _luminancia(_cor(cor_b, "cor_b"))
    maior, menor = max(la, lb), min(la, lb)
    return round((maior + 0.05) / (menor + 0.05), 2)


def planejar(entrada=None):
    """Plano completo da live: cena, overlays, roteiro e avisos."""
    e = dict(entrada or {})
    avatar = validar_avatar(e.get("avatar"))
    cenario = _escolha(e.get("cenario", "quarto_neon"),
                       tuple(CENARIOS), "cenario")
    tema = str(e.get("tema") or "Live de conversa").strip()[:80]
    chat = validar_chat(e.get("chat"))
    alerta = validar_alerta(e.get("alerta"))
    roteiro = roteiro_live(tema, e.get("inicio", "20:00"),
                           e.get("duracao_min", 90), e.get("segmentos"),
                           cenario)
    cena = cena_svg(avatar, cenario, chat, alerta, tema)
    avisos = []
    razao = contraste(CENARIOS[cenario]["texto"], CENARIOS[cenario]["parede"])
    if razao < 4.5:
        avisos.append(
            f"Contraste do texto sobre o cenário {cenario} é {razao}:1 "
            "(abaixo de 4,5:1) — overlays escuros ajudam a leitura.")
    if roteiro["duracao_min"] > 180:
        avisos.append("Live longa (>3h): programe pausas com a tela "
                      "“já volto” e hidratação.")
    if not chat:
        avisos.append("Sem mensagens de chat de exemplo: o overlay de chat "
                      "só aparece quando houver conversa.")
    if avatar["boca_abertura"] == 0:
        avisos.append("Boca fechada (abertura 0): confira o limiar do "
                      "microfone para o avatar acompanhar a fala.")
    return {
        "avatar": avatar,
        "cenario": {"id": cenario, **CENARIOS[cenario]},
        "tema": tema,
        "chat": chat,
        "alerta": alerta,
        "cena_svg": cena,
        "avatar_svg": avatar_svg(avatar),
        "overlays": {
            "chat": overlay_svg("chat", {"mensagens": chat}),
            "alerta": overlay_svg("alerta", alerta) if alerta else None,
            "comecando": overlay_svg("comecando", {"subtitulo": tema}),
            "ja_volto": overlay_svg("ja_volto"),
        },
        "roteiro": roteiro,
        "resumo": {
            "avatar": avatar["nome"], "cenario": CENARIOS[cenario]["nome"],
            "blocos": len(roteiro["blocos"]),
            "duracao_min": roteiro["duracao_min"],
            "inicio": roteiro["inicio"], "fim": roteiro["fim"],
            "mensagens_chat": len(chat),
            "alerta": alerta["tipo"] if alerta else None,
            "contraste_texto_cenario": razao,
            "cena_svg_bytes": len(cena.encode("utf-8")),
            "cena_svg_sha256": hashlib.sha256(
                cena.encode("utf-8")).hexdigest()[:16],
        },
        "avisos": avisos,
    }


def demo():
    """Demonstração determinística offline (dados fictícios, data fixa)."""
    plano = planejar({
        "avatar": {"nome": "Luna Pixel", "cabelo": "longo",
                   "cor_cabelo": "#7b4bb7", "cor_olhos": "#2a9d8f",
                   "pele": "claro", "cor_roupa": "#ff5da2",
                   "acessorio": "orelhas_gato", "expressao": "feliz",
                   "boca_abertura": 0.45, "inclinacao": -4},
        "cenario": "quarto_neon",
        "tema": "Desenhando emotes com o chat",
        "inicio": "20:00", "duracao_min": 90,
        "chat": [
            {"usuario": "bia_dev", "texto": "boa noite, Luna!"},
            {"usuario": "rafa", "texto": "o emote de gato ficou fofo"},
            {"usuario": "mod_maria", "texto": "regras no painel, gente"},
            {"usuario": "leo", "texto": "cheguei! perdi o começo?"},
        ],
        "alerta": {"tipo": "seguidor", "nome": "bia_dev",
                   "mensagem": "bem-vinda!"},
    })
    return {"data_referencia": DATA_REFERENCIA, **plano}


def grafico_svg():
    """Gráfico determinístico: minutos por bloco + chat esperado da demo."""
    d = demo()
    blocos = d["roteiro"]["blocos"]
    largura, altura = 880, 420
    x0, y0, largura_util, altura_util = 70, 60, 760, 250
    max_min = max(b["duracao_min"] for b in blocos)
    passo = largura_util / len(blocos)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" fill="#241b3a"/>',
        '<text x="40" y="38" font-family="sans-serif" font-size="22" '
        'font-weight="bold" fill="#ffffff">ARA 842 · Roteiro da live demo '
        '(90 min)</text>',
        f'<line x1="{x0}" y1="{y0 + altura_util}" x2="{x0 + largura_util}" '
        f'y2="{y0 + altura_util}" stroke="#8d7fb8" stroke-width="2"/>',
    ]
    pontos = []
    for i, b in enumerate(blocos):
        h = altura_util * b["duracao_min"] / max_min
        x = x0 + i * passo + 14
        w = passo - 28
        y = y0 + altura_util - h
        partes.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="6" fill="#ff5da2"/>')
        partes.append(
            f'<text x="{x + w / 2:.1f}" y="{y - 8:.1f}" text-anchor="middle" '
            f'font-family="sans-serif" font-size="16" font-weight="bold" '
            f'fill="#ffd166">{b["duracao_min"]} min</text>')
        partes.append(
            f'<text x="{x + w / 2:.1f}" y="{y0 + altura_util + 24}" '
            'text-anchor="middle" font-family="sans-serif" font-size="13" '
            f'fill="#f4f1ea">{escape(b["titulo"])}</text>')
        partes.append(
            f'<text x="{x + w / 2:.1f}" y="{y0 + altura_util + 44}" '
            'text-anchor="middle" font-family="sans-serif" font-size="12" '
            f'fill="#bdb2dd">{b["inicio"]}–{b["fim"]}</text>')
        px = x + w / 2
        py = y0 + altura_util - altura_util * b["chat_esperado_pct"] / 100
        pontos.append(f"{px:.1f},{py:.1f}")
    partes.append(
        f'<polyline points="{" ".join(pontos)}" fill="none" stroke="#39d0d8" '
        'stroke-width="3"/>')
    for ponto in pontos:
        px, py = ponto.split(",")
        partes.append(f'<circle cx="{px}" cy="{py}" r="5" fill="#39d0d8"/>')
    partes.append(
        f'<text x="40" y="{altura - 22}" font-family="sans-serif" '
        'font-size="14" fill="#bdb2dd">Barras: minutos por bloco · '
        'linha: movimento esperado do chat (%)</text>')
    partes.append('</svg>')
    return "\n".join(partes) + "\n"
