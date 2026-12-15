"""UI-objeto do ARA 539: mesa de comentarista com súmula de papel.

Estúdio escuro, monitor “AO VIVO” (só enfeite — nada é ao vivo),
microfone desenhado em CSS e a súmula pautada onde a tabela é anotada.
HTML/CSS/JS inline, sem CDN nem fonte externa.
"""

HTML = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 539 — Analista Esportivo · mesa de comentarista</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Verdana,Geneva,sans-serif;
background:radial-gradient(900px 500px at 50% -80px,#24344d,#0b1119 70%);color:#eef3f8}
.estudio{max-width:1080px;margin:0 auto;padding:22px 16px 60px}
.monitor{border:6px solid #1c2735;border-radius:14px;background:#101820;
box-shadow:0 18px 50px #000a,inset 0 0 0 2px #33475f;padding:18px 22px;position:relative}
.selo{position:absolute;top:14px;right:16px;background:#c0392b;color:#fff;font-weight:bold;
font-size:12px;letter-spacing:2px;padding:4px 10px;border-radius:3px}
.selo small{display:block;letter-spacing:0;font-weight:normal;font-size:10px}
h1{margin:0;font-size:30px;letter-spacing:1px;color:#f4d35e}
.sub{color:#9fb3c8;margin:6px 0 0;font-size:14px;max-width:640px}
.mesa{display:grid;grid-template-columns:1.55fr 1fr;gap:20px;margin-top:22px}
@media(max-width:820px){.mesa{grid-template-columns:1fr}}
.sumula{background:repeating-linear-gradient(#fdf6e3,#fdf6e3 31px,#e7dcc0 32px);
color:#26303c;border-radius:4px;padding:18px 20px 22px;transform:rotate(-.4deg);
box-shadow:0 14px 34px #0009;font-family:"Courier New",monospace}
.sumula h2{margin:0 0 4px;font-size:19px;letter-spacing:2px;border-bottom:3px double #26303c;padding-bottom:6px}
.carimbo{display:inline-block;border:2px solid #b03a2e;color:#b03a2e;border-radius:4px;
padding:1px 8px;transform:rotate(-3deg);font-weight:bold;font-size:12px;margin:8px 0}
table{width:100%;border-collapse:collapse;font-size:14px}
th{text-align:left;border-bottom:2px solid #26303c;padding:4px 3px;font-size:12px}
td{padding:5px 3px;border-bottom:1px dotted #b9ab8a}
tr.lider td{font-weight:bold;background:#f4d35e55}
.forma span{display:inline-block;width:17px;height:17px;line-height:17px;text-align:center;
border-radius:50%;color:#fff;font-size:11px;margin-right:2px;font-family:Verdana,sans-serif}
.V{background:#2e8b57}.E{background:#8a8d93}.D{background:#c0392b}
.painel{background:#16202e;border:1px solid #33475f;border-radius:12px;padding:18px}
.painel h2{margin:0 0 8px;font-size:16px;color:#7fd1ae;letter-spacing:1px}
.painel p{font-size:13px;color:#c6d4e4;line-height:1.5}
textarea{width:100%;min-height:170px;background:#0b1119;color:#d8f3dc;border:1px solid #33475f;
border-radius:8px;padding:10px;font-family:"Courier New",monospace;font-size:12.5px}
button{background:#f4d35e;border:0;border-radius:8px;padding:11px 18px;font-weight:bold;
cursor:pointer;font-size:14px;margin-top:10px}button:hover{background:#ffd95e}
.mic{text-align:center;font-size:13px;color:#9fb3c8;margin-top:16px}
.mic .capsula{width:44px;height:74px;margin:0 auto;background:repeating-linear-gradient(#3a4a5f,#3a4a5f 4px,#24344d 5px);
border-radius:22px;border:3px solid #101820}
.mic .haste{width:8px;height:52px;background:#3a4a5f;margin:0 auto}
.mic .base{width:90px;height:12px;background:#24344d;border-radius:6px;margin:0 auto}
.resumo{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
.resumo div{background:#0b111955;border:1px solid #33475f;border-radius:8px;padding:8px 12px;font-size:13px}
.resumo b{color:#f4d35e}
#erro{color:#ff9c8a;font-size:13px;min-height:18px}
.rodape{margin-top:20px;font-size:12.5px;color:#8fa5ba;text-align:center}
</style></head><body><div class="estudio">
<section class="monitor">
<div class="selo">ESTÚDIO<small>nada aqui é ao vivo</small></div>
<h1>🎙️ ARA 539 · Analista Esportivo</h1>
<p class="sub">A mesa do comentarista com a súmula na mão: cole os resultados
do <b>seu</b> campeonato e a tabela, a forma e o Elo são calculados aqui,
nesta máquina. Sem placar ao vivo, sem integração externa — quem traz os
resultados é você.</p>
<div class="resumo" id="resumo"></div>
</section>
<div class="mesa">
<section class="sumula" aria-label="Súmula com a tabela">
<h2>SÚMULA OFICIAL — CLASSIFICAÇÃO</h2>
<span class="carimbo">conferido na mesa</span>
<table><thead><tr><th>#</th><th>Time</th><th>P</th><th>J</th><th>V</th><th>E</th><th>D</th>
<th>GP</th><th>GC</th><th>SG</th><th>%</th><th>Forma</th><th>Elo</th></tr></thead>
<tbody id="corpo"></tbody></table>
<p style="font-size:12px">Desempate: pontos → vitórias → saldo → gols pró → nome.
Elo: K=20, vantagem de mando +60, margem de gols pesa um pouco.</p>
</section>
<aside class="painel">
<h2>📋 PAUTA DO PROGRAMA</h2>
<p>Resultados em CSV (<code>mandante,visitante,gols_mandante,gols_visitante</code>,
rodada opcional). Edite e recalcule — a súmula se reescreve.</p>
<textarea id="csv" aria-label="Resultados em CSV"></textarea>
<div id="erro"></div>
<button id="calcular">Recalcular a súmula</button>
<button id="restaurar" style="background:#33475f;color:#eef3f8">Voltar à liga demo</button>
<div class="mic"><div class="capsula"></div><div class="haste"></div><div class="base"></div>
<p>microfone da mesa — decorativo, como o selo do estúdio</p></div>
</aside></div>
<p class="rodape">ARA 539 roda só em 127.0.0.1:5390 · dados fictícios na demo ·
nenhum resultado sai desta máquina.</p>
</div>
<script>
const $=id=>document.getElementById(id);
function forma(s){return [...s].map(c=>`<span class="${c}">${c}</span>`).join("")}
function desenhar(r){
 $("corpo").innerHTML=r.tabela.map(t=>`<tr class="${t.posicao===1?"lider":""}">
 <td>${t.posicao}º</td><td>${t.time}</td><td><b>${t.pontos}</b></td><td>${t.jogos}</td>
 <td>${t.vitorias}</td><td>${t.empates}</td><td>${t.derrotas}</td><td>${t.gols_pro}</td>
 <td>${t.gols_contra}</td><td>${t.saldo>0?"+":""}${t.saldo}</td><td>${t.aproveitamento}</td>
 <td class="forma">${forma(t.forma_recente)}</td><td>${Math.round(t.elo)}</td></tr>`).join("");
 const s=r.resumo;
 $("resumo").innerHTML=`<div>líder <b>${s.lider}</b></div><div><b>${s.jogos}</b> jogos</div>
 <div><b>${s.gols}</b> gols (${s.media_gols_jogo}/jogo)</div>
 <div>mandante <b>${s.vitorias_mandante}V</b> · empates <b>${s.empates}</b> · visitante <b>${s.vitorias_visitante}V</b></div>
 <div>melhor ataque <b>${s.melhor_ataque}</b></div><div>melhor defesa <b>${s.melhor_defesa}</b></div>`;
}
async function carregarDemo(){
 const r=await (await fetch("/api/demo")).json();
 $("csv").value=r.csv; desenhar(r.analise); $("erro").textContent="";
}
$("calcular").onclick=async()=>{
 const resp=await fetch("/api/analisar",{method:"POST",headers:{"Content-Type":"application/json"},
  body:JSON.stringify({csv:$("csv").value})});
 const r=await resp.json();
 if(!resp.ok){$("erro").textContent="⚠ "+(r.erro||"CSV inválido");return}
 $("erro").textContent=""; desenhar(r);
};
$("restaurar").onclick=carregarDemo;
carregarDemo();
</script></body></html>
"""
