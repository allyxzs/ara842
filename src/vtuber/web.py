"""Página do ARA 842: o quarto de streamer.

Monitor sobre a mesa mostrando a cena, ring light aceso ao lado, microfone
no braço articulado, teclado, caneca e prateleira — os controles ficam numa
prancheta de produção encostada na parede. Sem CDN, sem fonte externa.
"""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 842 · VTuber Studio — quarto de streamer</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: Georgia, 'Times New Roman', serif;
         background: #191233; color: #f4f1ea; }
  .quarto { max-width: 1180px; margin: 0 auto; padding: 18px 16px 30px;
    background:
      repeating-linear-gradient(90deg, rgba(255,255,255,.025) 0 46px, transparent 46px 92px),
      linear-gradient(#322552 0 68%, #241b3a 68% 100%);
    border-left: 6px solid #120c26; border-right: 6px solid #120c26;
    min-height: 100vh; position: relative; }
  .led { height: 6px; border-radius: 3px; margin-bottom: 14px;
         background: linear-gradient(90deg,#ff5da2,#ffd166,#39d0d8,#ff5da2);
         box-shadow: 0 0 18px #ff5da2; }
  header { display: flex; justify-content: space-between; align-items: baseline;
           flex-wrap: wrap; gap: 8px; }
  h1 { font-size: 26px; margin: 0; letter-spacing: .04em; }
  h1 .ao-vivo { background: #d6336c; color: #fff; font-size: 13px;
    padding: 3px 10px; border-radius: 4px; vertical-align: middle;
    font-family: Verdana, sans-serif; letter-spacing: .12em; }
  .endereco { font-family: Verdana, sans-serif; font-size: 13px; color: #bdb2dd; }
  .parede { display: flex; gap: 18px; margin: 14px 0 4px; align-items: flex-start; }
  .poster { background: #1b1430; border: 4px solid #120c26; padding: 10px 12px;
            transform: rotate(-2deg); font-family: Verdana, sans-serif;
            font-size: 12px; color: #ffd166; text-align: center; }
  .poster.b { transform: rotate(1.6deg); color: #39d0d8; }
  .prateleira { flex: 1; border-bottom: 8px solid #120c26; padding: 0 8px;
                display: flex; gap: 8px; align-items: flex-end; min-height: 58px; }
  .livro { width: 20px; border-radius: 2px 2px 0 0; }
  .planta { font-size: 34px; line-height: 1; }
  .palco { display: grid; grid-template-columns: minmax(0,1fr) 300px; gap: 22px;
           align-items: start; margin-top: 8px; }
  @media (max-width: 880px) { .palco { grid-template-columns: 1fr; } }
  .mesa-area { position: relative; padding: 26px 74px 0 10px; }
  .ringlight { position: absolute; right: 6px; top: 6px; width: 118px; height: 118px;
    border-radius: 50%; border: 13px solid #fff8e6;
    box-shadow: 0 0 42px 12px rgba(255,240,200,.55), inset 0 0 22px rgba(255,240,200,.8);
    z-index: 3; }
  .ringlight::after { content: ""; position: absolute; left: 50%; top: 100%;
    width: 6px; height: 190px; background: #120c26; transform: translateX(-50%); }
  .monitor { background: #0d0a1c; border-radius: 14px; padding: 14px 14px 30px;
             box-shadow: 0 18px 34px rgba(0,0,0,.5); position: relative; z-index: 2; }
  .tela { border-radius: 6px; overflow: hidden; background: #241b3a;
          aspect-ratio: 16 / 9; }
  .tela svg { width: 100%; height: 100%; display: block; }
  .monitor .marca { position: absolute; bottom: 6px; left: 0; right: 0;
    text-align: center; font-family: Verdana, sans-serif; font-size: 11px;
    letter-spacing: .3em; color: #8d7fb8; }
  .pe { width: 130px; height: 26px; margin: 0 auto; background: #0d0a1c;
        clip-path: polygon(38% 0, 62% 0, 100% 100%, 0 100%); }
  .mesa { background: linear-gradient(#6b4a2f, #54381f); border-top: 6px solid #7d5836;
          border-radius: 6px; padding: 16px 18px 14px; display: flex;
          align-items: center; gap: 18px; box-shadow: 0 14px 24px rgba(0,0,0,.45); }
  .teclado { flex: 1; background: #26202b; border-radius: 8px; padding: 8px;
             display: grid; grid-template-columns: repeat(12, 1fr); gap: 4px; }
  .tecla { height: 15px; border-radius: 3px; background: #3d3550; }
  .tecla.rosa { background: #ff5da2; } .tecla.ciano { background: #39d0d8; }
  .caneca { font-size: 40px; line-height: 1; }
  .microfone { position: relative; width: 74px; text-align: center; }
  .microfone .braco { position: absolute; left: 34px; bottom: 44px; width: 6px;
    height: 118px; background: #120c26; transform: rotate(24deg);
    transform-origin: bottom; border-radius: 3px; }
  .microfone .capsula { position: relative; z-index: 2; width: 44px; height: 74px;
    margin: 0 auto; border-radius: 22px; background:
      repeating-linear-gradient(0deg,#4a4266 0 4px,#26202b 4px 8px);
    border: 3px solid #120c26; }
  .microfone .luz { width: 10px; height: 10px; border-radius: 50%;
    background: #ff3355; margin: 8px auto 0; box-shadow: 0 0 10px #ff3355; }
  .microfone small { font-family: Verdana, sans-serif; font-size: 10px; color: #e8dcc0; }
  .prancheta { background: #f7ecd2; color: #33261a; border-radius: 8px;
    padding: 30px 18px 18px; position: relative; transform: rotate(.6deg);
    box-shadow: 0 16px 30px rgba(0,0,0,.45);
    background-image: repeating-linear-gradient(transparent 0 27px, rgba(120,90,40,.18) 27px 28px); }
  .prancheta::before { content: ""; position: absolute; top: -12px; left: 50%;
    transform: translateX(-50%); width: 92px; height: 26px; border-radius: 8px;
    background: linear-gradient(#c9c9c9,#8f8f8f); border: 2px solid #6f6f6f; }
  .prancheta h2 { margin: 0 0 10px; font-size: 19px; }
  .prancheta label { display: block; font-family: Verdana, sans-serif;
    font-size: 12px; font-weight: bold; margin: 12px 0 4px; }
  .prancheta select, .prancheta input[type=text] { width: 100%; padding: 7px;
    border: 2px solid #b39b6d; border-radius: 6px; background: #fffdf4;
    font-family: Verdana, sans-serif; font-size: 14px; }
  .cores { display: flex; gap: 12px; }
  .cores label { flex: 1; }
  input[type=color] { width: 100%; height: 36px; border: 2px solid #b39b6d;
    border-radius: 6px; background: #fffdf4; padding: 2px; }
  input[type=range] { width: 100%; accent-color: #d6336c; }
  .botoes { display: flex; gap: 8px; margin-top: 16px; flex-wrap: wrap; }
  button { font-family: Verdana, sans-serif; font-weight: bold; font-size: 13px;
    border: 0; border-radius: 20px; padding: 9px 14px; cursor: pointer;
    background: #d6336c; color: #fff; }
  button.secundario { background: #26202b; }
  button:hover { filter: brightness(1.12); }
  .roteiro { margin-top: 22px; background: rgba(18,12,38,.72);
             border: 2px solid #463a75; border-radius: 12px; padding: 16px 20px; }
  .roteiro h2 { margin: 0 0 10px; font-size: 20px; color: #ffd166; }
  .roteiro ol { margin: 0; padding-left: 22px; }
  .roteiro li { margin: 6px 0; }
  .roteiro .hora { font-family: Verdana, sans-serif; font-size: 13px;
                   color: #39d0d8; font-weight: bold; }
  #avisos { color: #ffd166; font-family: Verdana, sans-serif; font-size: 13px; }
  footer { margin-top: 18px; font-family: Verdana, sans-serif; font-size: 12px;
           color: #bdb2dd; }
</style>
</head>
<body>
<div class="quarto">
  <div class="led" aria-hidden="true"></div>
  <header>
    <h1>VTuber Studio <span class="ao-vivo">● AO VIVO</span></h1>
    <span class="endereco">ARA 842 · só nesta máquina · 127.0.0.1:8420</span>
  </header>

  <div class="parede" aria-hidden="true">
    <div class="poster">LIVE<br>SEXTA<br>20h</div>
    <div class="poster b">EMOTES<br>★ ★ ★</div>
    <div class="prateleira">
      <span class="livro" style="height:44px;background:#a44a3f"></span>
      <span class="livro" style="height:52px;background:#c9a227"></span>
      <span class="livro" style="height:40px;background:#4f772d"></span>
      <span class="livro" style="height:48px;background:#5e548e"></span>
      <span class="planta">🪴</span>
      <span class="livro" style="height:46px;background:#ff5da2"></span>
      <span class="livro" style="height:38px;background:#39d0d8"></span>
    </div>
  </div>

  <div class="palco">
    <section aria-label="Mesa de transmissão">
      <div class="mesa-area">
        <div class="ringlight" role="img" aria-label="Ring light aceso"></div>
        <div class="monitor">
          <div class="tela" id="tela">Carregando a cena…</div>
          <div class="marca">PIXELVIEW 27</div>
        </div>
        <div class="pe" aria-hidden="true"></div>
      </div>
      <div class="mesa">
        <div class="microfone" role="img" aria-label="Microfone no braço articulado">
          <div class="braco"></div><div class="capsula"></div>
          <div class="luz"></div><small>MIC ABERTO</small>
        </div>
        <div class="teclado" id="teclado" aria-hidden="true"></div>
        <div class="caneca" aria-hidden="true">☕</div>
      </div>
      <div class="roteiro">
        <h2>Roteiro da live</h2>
        <ol id="blocos"></ol>
        <p id="avisos"></p>
      </div>
    </section>

    <aside class="prancheta" aria-label="Prancheta de produção">
      <h2>Prancheta de produção</h2>
      <label for="nome">Nome do avatar</label>
      <input type="text" id="nome" value="Luna Pixel" maxlength="40">
      <label for="tema">Tema da live</label>
      <input type="text" id="tema" value="Desenhando emotes com o chat" maxlength="80">
      <label for="cenario">Cenário</label>
      <select id="cenario">
        <option value="quarto_neon">Quarto neon</option>
        <option value="biblioteca">Biblioteca</option>
        <option value="praia">Praia</option>
        <option value="espaco">Espaço</option>
        <option value="cafe">Café</option>
      </select>
      <label for="cabelo">Cabelo</label>
      <select id="cabelo">
        <option value="longo">Longo</option>
        <option value="curto">Curto</option>
        <option value="maria_chiquinha">Maria-chiquinha</option>
        <option value="moicano">Moicano</option>
      </select>
      <label for="expressao">Expressão</label>
      <select id="expressao">
        <option value="feliz">Feliz</option>
        <option value="neutra">Neutra</option>
        <option value="piscando">Piscando</option>
        <option value="surpresa">Surpresa</option>
        <option value="triste">Triste</option>
      </select>
      <label for="acessorio">Acessório</label>
      <select id="acessorio">
        <option value="orelhas_gato">Orelhas de gato</option>
        <option value="fones">Fones com microfone</option>
        <option value="laco">Laço</option>
        <option value="oculos">Óculos</option>
        <option value="nenhum">Nenhum</option>
      </select>
      <div class="cores">
        <label>Cabelo<input type="color" id="cor_cabelo" value="#7b4bb7"></label>
        <label>Olhos<input type="color" id="cor_olhos" value="#2a9d8f"></label>
        <label>Roupa<input type="color" id="cor_roupa" value="#ff5da2"></label>
      </div>
      <label for="boca">Abertura da boca (fala)</label>
      <input type="range" id="boca" min="0" max="100" value="45">
      <label for="duracao">Duração da live (min)</label>
      <input type="range" id="duracao" min="30" max="240" step="15" value="90">
      <div class="botoes">
        <button id="btn-alerta" type="button">Simular alerta</button>
        <button id="btn-baixar" type="button" class="secundario">Baixar cena SVG</button>
      </div>
    </aside>
  </div>

  <footer>Avatar desenhado por parâmetros, sem câmera e sem nuvem: a cena é
  gerada nesta máquina e nada é enviado para fora. Overlay de chat e alerta
  são exemplos fictícios para você montar a transmissão.</footer>
</div>

<script>
const $ = id => document.getElementById(id);
const teclado = $("teclado");
for (let i = 0; i < 36; i++) {
  const t = document.createElement("span");
  t.className = "tecla" + (i % 11 === 0 ? " rosa" : i % 7 === 0 ? " ciano" : "");
  teclado.appendChild(t);
}
let cenaAtual = "", comAlerta = true, temporizador = null;

function entrada() {
  return {
    avatar: {
      nome: $("nome").value, cabelo: $("cabelo").value,
      cor_cabelo: $("cor_cabelo").value, cor_olhos: $("cor_olhos").value,
      pele: "claro", cor_roupa: $("cor_roupa").value,
      acessorio: $("acessorio").value, expressao: $("expressao").value,
      boca_abertura: $("boca").value / 100, inclinacao: -4
    },
    cenario: $("cenario").value,
    tema: $("tema").value, inicio: "20:00",
    duracao_min: Number($("duracao").value),
    chat: [
      {usuario: "bia_dev", texto: "boa noite!"},
      {usuario: "rafa", texto: "o emote ficou fofo"},
      {usuario: "mod_maria", texto: "regras no painel, gente"},
      {usuario: "leo", texto: "cheguei!"}
    ],
    alerta: comAlerta ? {tipo: "seguidor", nome: "bia_dev",
                         mensagem: "bem-vinda!"} : null
  };
}

async function atualizar() {
  try {
    const r = await fetch("/api/planejar", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify(entrada())
    });
    const d = await r.json();
    if (!r.ok) { $("avisos").textContent = d.erro || "erro"; return; }
    cenaAtual = d.cena_svg;
    $("tela").innerHTML = cenaAtual;
    const esc = s => String(s).replace(/[&<>"']/g,
      c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
    $("blocos").innerHTML = d.roteiro.blocos.map(b =>
      `<li><span class="hora">${esc(b.inicio)}–${esc(b.fim)}</span> <strong>${esc(b.titulo)}</strong>` +
      ` (${b.duracao_min} min) — ${esc(b.objetivo)}</li>`).join("");
    $("avisos").textContent = d.avisos.join(" ");
  } catch (e) {
    $("avisos").textContent = "Servidor local não respondeu.";
  }
}
function agendar() { clearTimeout(temporizador);
                     temporizador = setTimeout(atualizar, 160); }
document.querySelectorAll("input, select").forEach(el =>
  el.addEventListener("input", agendar));
$("btn-alerta").addEventListener("click", () => {
  comAlerta = !comAlerta; atualizar();
});
$("btn-baixar").addEventListener("click", () => {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([cenaAtual], {type: "image/svg+xml"}));
  a.download = "cena-vtuber.svg"; a.click(); URL.revokeObjectURL(a.href);
});
atualizar();
</script>
</body>
</html>
"""
