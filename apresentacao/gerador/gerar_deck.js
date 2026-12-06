// Deck da apresentação final — identidade visual do app (escuro, azul e laranja da corrosão)
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
const { applyTheme } = require("./apply_theme.js");

const IMG = path.join(__dirname, "img");
const LOGO = "C:/Users/gabri/OneDrive/Documents/IA APLICADA A IMG/Projeto-final/assets/logo_ufla_branco.png";
const SAIDA = process.argv[2] || path.join(__dirname, "Deteccao_Corrosao_Apresentacao.pptx");
const treino = JSON.parse(fs.readFileSync(path.join(IMG, "treino.json"), "utf8"));

// ---------- design system ----------
const THEME = {
  name: "Deteccao de Corrosao",
  headFontFace: "Segoe UI Semibold",
  bodyFontFace: "Segoe UI",
  colors: {
    dk1: "141414", lt1: "F2F2F2", dk2: "1F1F1F", lt2: "A6A6A6",
    accent1: "3D50C3", accent2: "E5533D", accent3: "4B5FD6", accent4: "2A2A2A",
    accent5: "3A3A3A", accent6: "7A7A7A", hlink: "6B7CFF", folHlink: "A6A6A6",
  },
};
const HEX = THEME.colors; // só para opções que aceitam apenas hexadecimal

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 pol
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Detecção de corrosão em vídeo";
pres.author = "Gabriel Asarias de Oliveira, Kauã Victor, Lara Florisbela";
pres.subject = "Projeto Final — IA Aplicada à Análise de Imagens e Reconhecimento de Padrões (UFLA)";
const C = pres.SchemeColor;
const FUNDO = C.text1, TEXTO = C.background1, CARTAO = C.text2, APOIO = C.background2;
const AZUL = C.accent1, LARANJA = C.accent2, CAMPO = C.accent4;

const M = 0.7;               // margem
const W = 13.333;
const CW = W - 2 * M;        // largura útil = 11.933
const GAP = 0.3;             // espaço entre blocos
const TOPO = 2.35;           // início do conteúdo
const RAIO = 0.14;           // raio dos cartões (igual ao das imagens)

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "CAPA",
  background: { color: HEX.dk1 },
  objects: [],
});
pres.defineSlideMaster({
  title: "CONTEUDO",
  background: { color: HEX.dk1 },
  margin: [0.5, M, 0.6, M],
  objects: [
    { placeholder: { options: { name: "kicker", type: "body", x: M, y: 0.55, w: CW, h: 0.3, fontSize: 12, bold: true,
        color: LARANJA, charSpacing: 2, margin: 0, valign: "middle", align: "left" }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.85, w: CW, h: 0.78, fontSize: 34,
        color: TEXTO, margin: 0, valign: "middle", align: "left" }, text: "" } },
    { placeholder: { options: { name: "lead", type: "body", x: M, y: 1.63, w: CW, h: 0.45, fontSize: 16,
        color: APOIO, margin: 0, valign: "top", align: "left" }, text: "" } },
    { text: { text: "Detecção de corrosão em vídeo  ·  UFLA", options: { x: M, y: 7.02, w: 6, h: 0.3, fontSize: 10,
        color: APOIO, margin: 0, valign: "top" } } },
  ],
  slideNumber: { x: W - M - 0.6, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: HEX.lt2, align: "right", margin: 0 },
});

// ---------- ajudantes ----------
function cartao(slide, x, y, w, h, nome, cor = CARTAO) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: RAIO, fill: { color: cor },
    line: { color: cor, width: 0 }, objectName: nome });
}
function texto(slide, t, o) {
  slide.addText(t, Object.assign({ isTextBox: true, margin: 0, color: TEXTO, fontSize: 14, valign: "top" }, o));
}
function numero(slide, n, x, y, nome) { // motivo do deck: número laranja
  texto(slide, n, { x, y, w: 0.8, h: 0.3, fontSize: 14, bold: true, color: LARANJA, objectName: nome });
}
function imagem(slide, arquivo, x, y, w, h, alt) {
  slide.addImage({ path: path.join(IMG, arquivo), x, y, w, h, altText: alt, objectName: alt });
}
function conteudo(secao, kicker, titulo, lead) {
  const s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: secao });
  s.addText(kicker, { placeholder: "kicker" });
  s.addText(titulo, { placeholder: "title" });
  s.addText(lead, { placeholder: "lead" });
  return s;
}

// =====================================================================
// 1. CAPA
// =====================================================================
pres.addSection({ title: "Abertura" });
let s = pres.addSlide({ masterName: "CAPA", sectionTitle: "Abertura" });
s.addImage({ path: LOGO, x: M, y: 0.6, w: 0.5 * 1920 / 780, h: 0.5, altText: "Logo da UFLA" });
texto(s, "PROJETO FINAL  ·  IA APLICADA À ANÁLISE DE IMAGENS", { x: M, y: 2.0, w: 6.3, h: 0.3, fontSize: 12, bold: true,
  color: LARANJA, charSpacing: 2, objectName: "Disciplina" });
texto(s, [{ text: "Detecção de corrosão", options: { breakLine: true } }, { text: "em vídeo" }],
  { x: M, y: 2.4, w: 6.5, h: 1.6, fontSize: 44, bold: true, fontFace: THEME.headFontFace, lineSpacingMultiple: 0.95,
    objectName: "Título" });
texto(s, "Aplicativo para detecção de defeitos superficiais em peças mecânicas por análise de vídeo",
  { x: M, y: 4.15, w: 6.0, h: 0.8, fontSize: 16, color: APOIO, objectName: "Subtítulo" });
texto(s, "Gabriel Asarias de Oliveira  ·  Kauã Victor  ·  Lara Florisbela",
  { x: M, y: 5.35, w: 6.4, h: 0.35, fontSize: 14, objectName: "Integrantes" });
texto(s, "Prof. Leomar Santos Marques  ·  UFLA  ·  Dezembro de 2026",
  { x: M, y: 5.78, w: 6.4, h: 0.3, fontSize: 12, color: APOIO, objectName: "Professor" });
imagem(s, "capa.png", 7.4, 0.6, 5.23, 6.3, "Quadro do vídeo com a corrosão marcada pelo modelo");
s.addNotes("Apresentar o grupo e o título. Uma frase: fizemos um aplicativo que encontra corrosão em vídeos de peças metálicas usando o YOLO, que vimos em aula.");

// =====================================================================
// 2. SUMÁRIO
// =====================================================================
s = conteudo("Abertura", "SUMÁRIO", "O que vamos apresentar", "Seis partes, do problema ao aplicativo funcionando");
const itensSumario = [
  ["01", "Contexto", "O problema e o objetivo"],
  ["02", "Dados e treino", "Fotos do Roboflow e o YOLOv8"],
  ["03", "Resultados", "Otimização e desempenho no teste"],
  ["04", "Etapa 1", "Detecção em imagem"],
  ["05", "Etapa 2", "Detecção em vídeo"],
  ["06", "Etapa 3", "O aplicativo"],
];
const wSum = (CW - 2 * GAP) / 3, hSum = 1.95;
itensSumario.forEach(([n, t, d], i) => {
  const x = M + (i % 3) * (wSum + GAP), y = TOPO + Math.floor(i / 3) * (hSum + GAP);
  cartao(s, x, y, wSum, hSum, `Cartão ${n}`);
  numero(s, n, x + 0.35, y + 0.32, `Número ${n}`);
  texto(s, t, { x: x + 0.35, y: y + 0.72, w: wSum - 0.7, h: 0.45, fontSize: 20, bold: true, objectName: `Tópico ${n}` });
  texto(s, d, { x: x + 0.35, y: y + 1.22, w: wSum - 0.7, h: 0.5, fontSize: 14, color: APOIO, objectName: `Descrição ${n}` });
});
s.addNotes("Mostrar rapidamente a ordem: contexto, dados e treino, resultados e as três etapas do projeto.");

// =====================================================================
// 3. CONTEXTO
// =====================================================================
pres.addSection({ title: "Contexto" });
s = conteudo("Contexto", "01  ·  CONTEXTO", "Por que detectar corrosão automaticamente",
  "A corrosão enfraquece peças e estruturas metálicas e precisa ser encontrada cedo");
texto(s, "O PROBLEMA", { x: M, y: TOPO, w: 6.2, h: 0.3, fontSize: 12, bold: true, color: APOIO, charSpacing: 2 });
texto(s, "A inspeção visual é feita a olho: é demorada, cansativa e depende da experiência de quem inspeciona.",
  { x: M, y: TOPO + 0.38, w: 6.2, h: 0.95, fontSize: 18, objectName: "Problema" });
texto(s, "O OBJETIVO", { x: M, y: TOPO + 1.6, w: 6.2, h: 0.3, fontSize: 12, bold: true, color: APOIO, charSpacing: 2 });
texto(s, "Um aplicativo que analisa o vídeo de uma peça e mostra onde e quando aparece corrosão.",
  { x: M, y: TOPO + 1.98, w: 6.2, h: 0.95, fontSize: 18, objectName: "Objetivo" });
[["1 classe: corrosão", 2.05], ["YOLOv8 + OpenCV", 2.05], ["Roda sem GPU", 1.7]].reduce((x, [t, w]) => {
  cartao(s, x, 5.75, w, 0.5, `Etiqueta ${t}`);
  texto(s, t, { x, y: 5.75, w, h: 0.5, fontSize: 14, align: "center", valign: "middle", objectName: t });
  return x + w + 0.2;
}, M);
imagem(s, "contexto.png", 7.4, 2.3, 5.23, 4.4, "Viga metálica com corrosão, foto do grupo");
s.addNotes("Problema: inspeção a olho é lenta e subjetiva. Objetivo: dado um vídeo, o app marca a corrosão e diz em que instantes ela aparece. Escopo: uma classe só, corrosão.");

// =====================================================================
// 4. COMO FUNCIONA
// =====================================================================
s = conteudo("Contexto", "VISÃO GERAL", "Como o projeto funciona", "O modelo aprende com fotos; os vídeos são usados só para testar");
const passos = [
  ["01", "Fotos", "8 conjuntos de fotos de corrosão do Roboflow"],
  ["02", "Treino", "YOLOv8n treinado no Google Colab, com GPU"],
  ["03", "Imagem", "Etapa 1: caixas nas regiões com corrosão"],
  ["04", "Vídeo", "Etapa 2: quadro a quadro, com os instantes"],
  ["05", "Aplicativo", "Etapa 3: tudo em uma janela"],
];
const wP = (CW - 4 * GAP) / 5, hP = 2.95, yP = TOPO + 0.45;
passos.forEach(([n, t, d], i) => {
  const x = M + i * (wP + GAP);
  cartao(s, x, yP, wP, hP, `Passo ${n}`, i >= 2 ? CARTAO : CAMPO);
  numero(s, n, x + 0.3, yP + 0.35, `Número do passo ${n}`);
  texto(s, t, { x: x + 0.3, y: yP + 0.75, w: wP - 0.6, h: 0.45, fontSize: 20, bold: true, objectName: `Passo ${t}` });
  texto(s, d, { x: x + 0.3, y: yP + 1.3, w: wP - 0.6, h: 1.2, fontSize: 14, color: APOIO, objectName: `Descrição ${t}` });
  if (i < passos.length - 1)
    texto(s, "→", { x: x + wP, y: yP + hP / 2 - 0.2, w: GAP, h: 0.4, fontSize: 16, color: APOIO, align: "center", valign: "middle" });
});
texto(s, [{ text: "PREPARAÇÃO", options: { color: APOIO } }], { x: M, y: TOPO, w: 2 * wP + GAP, h: 0.3, fontSize: 12, bold: true, charSpacing: 2 });
texto(s, [{ text: "AS TRÊS ETAPAS DO TRABALHO", options: { color: APOIO } }], { x: M + 2 * (wP + GAP), y: TOPO, w: 3 * wP + 2 * GAP, h: 0.3, fontSize: 12, bold: true, charSpacing: 2 });
s.addNotes("Explicar o fluxo: primeiro preparamos as fotos e treinamos o YOLO; depois aplicamos o modelo em imagem, em vídeo e no aplicativo. Importante: o modelo nunca viu os vídeos de teste.");

// =====================================================================
// 5. DADOS
// =====================================================================
pres.addSection({ title: "Dados e modelo" });
s = conteudo("Dados e modelo", "02  ·  DADOS", "De 67 mil arquivos a 6 mil fotos únicas",
  "Oito conjuntos públicos de fotos de corrosão do Roboflow, juntados em um só");
[["8", "conjuntos de fotos do Roboflow"], ["67.731", "arquivos baixados, com muitas cópias da mesma foto"],
 ["6.220", "fotos únicas usadas no treino e no teste"]].forEach(([n, t], i) => {
  const y = TOPO + i * 0.85;
  texto(s, n, { x: M, y, w: 2.1, h: 0.75, fontSize: 36, bold: true, valign: "middle", objectName: `Número ${n}` });
  texto(s, t, { x: M + 2.2, y, w: 3.4, h: 0.75, fontSize: 15, color: APOIO, valign: "middle", objectName: `Rótulo ${n}` });
});
cartao(s, M, 5.0, 5.6, 1.7, "Cartão divisão");
texto(s, "Divisão sem vazamento", { x: M + 0.3, y: 5.22, w: 5.0, h: 0.4, fontSize: 16, bold: true });
texto(s, "80% treino · 10% validação · 10% teste, separados por foto de origem: as cópias de uma foto ficam todas no mesmo conjunto.",
  { x: M + 0.3, y: 5.64, w: 5.0, h: 0.9, fontSize: 14, color: APOIO, objectName: "Texto divisão" });
const wI = (12.633 - 6.9 - GAP) / 2;
["dados_1.png", "dados_2.png", "dados_3.png", "dados_4.png"].forEach((arq, i) => {
  imagem(s, arq, 6.9 + (i % 2) * (wI + GAP), TOPO + Math.floor(i / 2) * (2.0 + GAP), wI, 2.0, `Foto de exemplo ${i + 1} do conjunto de teste`);
});
s.addNotes("Juntamos 8 conjuntos do Roboflow. Muitos arquivos eram cópias da mesma foto (aumentos do Roboflow e projetos copiados): sobraram 6.220 fotos únicas. Dividimos por foto de origem para nenhuma foto do teste aparecer no treino — mesma ideia de separar por vídeo de origem.");

// =====================================================================
// 6. TREINO
// =====================================================================
s = conteudo("Dados e modelo", "02  ·  TREINO", "Treino do YOLOv8n no Google Colab",
  "Primeiro treinamos 30 épocas; como a nota ainda subia, treinamos 60 com a mesma semente");
cartao(s, M, TOPO, 4.3, 4.35, "Cartão parâmetros");
[["MODELO", "YOLOv8n (o menor da família)"], ["ÉPOCAS", "60  (antes: 30)"], ["FOTOS DE TREINO", "4.976  ·  640 px"],
 ["GPU", "Tesla T4 (Colab gratuito)"], ["TEMPO DE TREINO", "72 min  (antes: 37 min)"]].forEach(([r, v], i) => {
  const y = TOPO + 0.32 + i * 0.8;
  texto(s, r, { x: M + 0.35, y, w: 3.6, h: 0.28, fontSize: 11, bold: true, color: APOIO, charSpacing: 2 });
  texto(s, v, { x: M + 0.35, y: y + 0.28, w: 3.6, h: 0.4, fontSize: 18, bold: true, objectName: `Valor ${r}` });
});
cartao(s, 5.3, TOPO, 12.633 - 5.3, 4.35, "Cartão gráfico");
const epocas60 = treino.map50_60.map((_, i) => String(i + 1));
const curva30 = epocas60.map((_, i) => (i < treino.map50_30.length ? treino.map50_30[i] : null)); // vazio depois da época 30
s.addChart(pres.charts.LINE, [
  { name: "Treino de 30 épocas", labels: epocas60, values: curva30 },
  { name: "Treino de 60 épocas", labels: epocas60, values: treino.map50_60 },
], {
  x: 5.45, y: TOPO + 0.1, w: 12.633 - 5.3 - 0.3, h: 4.15, objectName: "Gráfico mAP50 por época",
  chartColors: [HEX.accent6, HEX.accent3], lineSize: 2.5, lineDataSymbol: "none",
  showTitle: true, title: "mAP50 na validação a cada época", titleColor: HEX.lt1, titleFontSize: 14, titleFontFace: "+mn-lt",
  showLegend: true, legendPos: "b", legendColor: HEX.lt2, legendFontSize: 11, legendFontFace: "+mn-lt",
  catAxisTitle: "época", showCatAxisTitle: true, catAxisTitleColor: HEX.lt2, catAxisTitleFontSize: 11, catAxisTitleFontFace: "+mn-lt",
  catAxisLabelColor: HEX.lt2, catAxisLabelFontSize: 11, catAxisLabelFontFace: "+mn-lt", catAxisLabelFrequency: 10,
  catAxisLineShow: false, catGridLine: { style: "none" },
  valAxisLabelColor: HEX.lt2, valAxisLabelFontSize: 11, valAxisLabelFontFace: "+mn-lt", valAxisLineShow: false,
  valAxisMinVal: 0, valAxisMaxVal: 0.5, valAxisMajorUnit: 0.1, valAxisLabelFormatCode: "0.0",
  valGridLine: { color: HEX.accent4, size: 0.75 },
});
s.addNotes("YOLOv8n é a mesma família do modelo da aula, na versão de detecção. O primeiro treino teve 30 épocas (37 min) e a curva cinza ainda subia no fim. Treinamos de novo com 60 épocas (72 min, curva azul), com a mesma semente e os mesmos dados: a nota continuou subindo devagar e achatou perto do fim.");

// =====================================================================
// 7. OTIMIZAÇÃO (sugestões do professor)
// =====================================================================
s = conteudo("Dados e modelo", "03  ·  OTIMIZAÇÃO", "Algoritmo evolucionário e mesma semente",
  "As duas sugestões do professor para tentar melhorar a precisão e o recall");
const wO = 5.0, hO1 = 2.3, hO2 = 4.35 - hO1 - GAP;
cartao(s, M, TOPO, wO, hO1, "Cartão evolução");
texto(s, "Algoritmo evolucionário", { x: M + 0.35, y: TOPO + 0.3, w: wO - 0.7, h: 0.4, fontSize: 18, bold: true });
texto(s, "Como na seleção natural: muda um pouco os hiperparâmetros (taxa de aprendizado, cor das fotos...), treina rápido, guarda o melhor e repete.",
  { x: M + 0.35, y: TOPO + 0.8, w: wO - 0.7, h: 1.0, fontSize: 14, color: APOIO, objectName: "Texto evolução" });
texto(s, [{ text: "15 ", options: { color: LARANJA } }, { text: "rodadas  ·  " }, { text: "10 ", options: { color: LARANJA } },
          { text: "épocas cada  ·  " }, { text: "40% ", options: { color: LARANJA } }, { text: "das fotos" }],
  { x: M + 0.35, y: TOPO + 1.8, w: wO - 0.7, h: 0.3, fontSize: 14, bold: true, objectName: "Números evolução" });
cartao(s, M, TOPO + hO1 + GAP, wO, hO2, "Cartão semente");
texto(s, "Mesma semente (42)", { x: M + 0.35, y: TOPO + hO1 + GAP + 0.3, w: wO - 0.7, h: 0.4, fontSize: 18, bold: true });
texto(s, "O sorteio das fotos é igual em todos os treinos: a diferença vem só do que mudamos.",
  { x: M + 0.35, y: TOPO + hO1 + GAP + 0.8, w: wO - 0.7, h: 0.8, fontSize: 14, color: APOIO, objectName: "Texto semente" });
const xO = M + wO + GAP, wOG = 12.633 - xO;
cartao(s, xO, TOPO, wOG, 4.35, "Cartão gráfico evolução");
const rodadas = treino.fitness.map((_, i) => String(i + 1));
s.addChart(pres.charts.LINE, [
  { name: "Configuração inicial (padrão do YOLO)", labels: rodadas, values: treino.fitness.map((f, i) => (i === 0 ? f : null)) },
  { name: "Mutações", labels: rodadas, values: treino.fitness.map((f, i) => (i === 0 ? null : f)) },
], {
  x: xO + 0.15, y: TOPO + 0.1, w: wOG - 0.3, h: 3.35, objectName: "Gráfico da evolução",
  chartColors: [HEX.accent2, HEX.accent6], lineSize: 0, lineDataSymbol: "circle", lineDataSymbolSize: 10,
  showTitle: true, title: "Nota de cada rodada (mAP50-95 na validação)", titleColor: HEX.lt1, titleFontSize: 14, titleFontFace: "+mn-lt",
  showLegend: true, legendPos: "b", legendColor: HEX.lt2, legendFontSize: 11, legendFontFace: "+mn-lt",
  catAxisTitle: "rodada", showCatAxisTitle: true, catAxisTitleColor: HEX.lt2, catAxisTitleFontSize: 11, catAxisTitleFontFace: "+mn-lt",
  catAxisLabelColor: HEX.lt2, catAxisLabelFontSize: 11, catAxisLabelFontFace: "+mn-lt",
  catAxisLineShow: false, catGridLine: { style: "none" },
  valAxisLabelColor: HEX.lt2, valAxisLabelFontSize: 11, valAxisLabelFontFace: "+mn-lt", valAxisLineShow: false,
  valAxisMinVal: 0.12, valAxisMaxVal: 0.18, valAxisMajorUnit: 0.02, valAxisLabelFormatCode: "0.00",
  valGridLine: { color: HEX.accent4, size: 0.75 },
});
texto(s, [{ text: "Resultado: ", options: { bold: true, color: LARANJA } },
          { text: "nenhuma das 14 mutações superou a configuração inicial. Mantivemos os valores padrão e o ganho veio das 60 épocas." }],
  { x: xO + 0.35, y: TOPO + 3.5, w: wOG - 0.7, h: 0.7, fontSize: 14, objectName: "Conclusão evolução" });
s.addNotes("Algoritmo evolucionário: o model.tune() do YOLO muta os hiperparâmetros, treina um modelo curto (10 épocas, 40% das fotos) e guarda o melhor; repetimos 15 vezes. A primeira rodada usa os valores padrão. Nenhuma mutação ganhou dela: os valores padrão já servem bem para os nossos dados. Com mais tempo de GPU daria para testar centenas de rodadas. Semente fixa (42): a ordem das fotos e os aumentos sorteados são iguais em todos os treinos, então a comparação é justa.");

// =====================================================================
// 8. RESULTADOS
// =====================================================================
s = conteudo("Dados e modelo", "03  ·  RESULTADOS", "Desempenho no conjunto de teste", "622 fotos que nenhum dos dois modelos viu no treino");
const wR = (CW - 2 * GAP) / 3, hR = 2.75;
[["0,60", "Precisão", "0,56", "De cada 100 caixas que o modelo marca, 60 estão certas"],
 ["0,41", "Recall", "0,41", "De cada 100 regiões com corrosão, o modelo encontra 41"],
 ["0,46", "mAP50", "0,44", "Nota geral da detecção, de 0 a 1, usada para comparar modelos"]].forEach(([v, r, antes, d], i) => {
  const x = M + i * (wR + GAP);
  cartao(s, x, TOPO, wR, hR, `Cartão ${r}`);
  texto(s, v, { x: x + 0.35, y: TOPO + 0.3, w: wR - 0.7, h: 0.95, fontSize: 54, bold: true, valign: "middle", objectName: `Valor ${r}` });
  texto(s, [{ text: r, options: { bold: true, color: LARANJA } }, { text: `     30 épocas: ${antes}`, options: { fontSize: 13, color: APOIO } }],
    { x: x + 0.35, y: TOPO + 1.3, w: wR - 0.7, h: 0.4, fontSize: 18, objectName: `Métrica ${r}` });
  texto(s, d, { x: x + 0.35, y: TOPO + 1.75, w: wR - 0.7, h: 0.8, fontSize: 14, color: APOIO, objectName: `Explicação ${r}` });
});
cartao(s, M, TOPO + hR + GAP, CW, 6.7 - (TOPO + hR + GAP), "Cartão por que", CAMPO);
texto(s, "Por que não é mais alto?", { x: M + 0.35, y: TOPO + hR + GAP + 0.22, w: CW - 0.7, h: 0.4, fontSize: 16, bold: true });
texto(s, "Corrosão não tem borda definida, e cada conjunto de fotos marcou de um jeito: às vezes a foto inteira, às vezes várias caixinhas. O modelo pode achar a ferrugem e ainda assim desenhar a caixa diferente da marcação.",
  { x: M + 0.35, y: TOPO + hR + GAP + 0.62, w: CW - 0.7, h: 0.7, fontSize: 14, color: APOIO, objectName: "Texto por que" });
s.addNotes("Explicar com as frases dos cartões. Precisão alta = poucos alarmes falsos; recall = quanto da corrosão ele encontra. Com 60 épocas a precisão subiu de 0,56 para 0,60 e o mAP50 de 0,44 para 0,46; o recall ficou igual (0,41) e continua sendo o ponto fraco. Mesmas 622 fotos de teste para os dois modelos.");

// =====================================================================
// 9. ETAPA 1
// =====================================================================
pres.addSection({ title: "Etapas" });
s = conteudo("Etapas", "04  ·  ETAPA 1", "Detecção em imagem",
  "A mesma função serve para qualquer modelo YOLO: testamos com o pré-treinado (COCO) e com o nosso");
const wE = (CW - GAP) / 2;
[["etapa1_mancha.png", "Acerto", "Mancha de ferrugem: a foto toda marcada com confiança 0,60, mais um ponto com 0,28"],
 ["etapa1_viga.png", "Limitação", "Viga sob madeira: uma caixa fraca (0,28) que mistura a madeira com a viga"]].forEach(([arq, t, d], i) => {
  const x = M + i * (wE + GAP);
  cartao(s, x, TOPO, wE, 4.35, `Cartão ${t}`);
  imagem(s, arq, x + 0.15, TOPO + 0.15, wE - 0.3, 3.0, `Foto do grupo analisada: ${t.toLowerCase()}`);
  texto(s, t, { x: x + 0.35, y: TOPO + 3.35, w: wE - 0.7, h: 0.38, fontSize: 16, bold: true, color: i === 0 ? TEXTO : LARANJA, objectName: `Legenda ${t}` });
  texto(s, d, { x: x + 0.35, y: TOPO + 3.75, w: wE - 0.7, h: 0.5, fontSize: 14, color: APOIO, objectName: `Descrição ${t}` });
});
s.addNotes("A função detectar_na_imagem recebe a imagem e o modelo; trocar o modelo não muda nenhuma linha. Mostrar um acerto e uma limitação nas fotos do grupo: a madeira, de cor parecida, confunde o modelo.");

// =====================================================================
// 10. ETAPA 2
// =====================================================================
s = conteudo("Etapas", "05  ·  ETAPA 2", "Detecção em vídeo",
  "Cada quadro do vídeo passa pelo mesmo detector; os quadros com corrosão viram trechos");
const etapas2 = ["Ler o quadro", "Detectar", "Desenhar", "Juntar trechos", "Exportar CSV"];
const wS = (CW - 4 * GAP) / 5;
etapas2.forEach((t, i) => {
  const x = M + i * (wS + GAP);
  cartao(s, x, TOPO, wS, 0.52, `Passo ${i + 1}`);
  texto(s, [{ text: `${i + 1}   `, options: { color: LARANJA, bold: true } }, { text: t }],
    { x: x + 0.25, y: TOPO, w: wS - 0.35, h: 0.52, fontSize: 14, valign: "middle", objectName: `Passo ${t}` });
  if (i < etapas2.length - 1)
    texto(s, "→", { x: x + wS, y: TOPO + 0.06, w: GAP, h: 0.4, fontSize: 14, color: APOIO, align: "center", valign: "middle" });
});
const yQ = TOPO + 0.52 + GAP;
[["etapa2_viga.png", "Coluna enferrujada: corrosão em 184 de 190 quadros"], ["etapa2_limpo.png", "Galpão limpo: sem alarme em 181 de 190 quadros"]].forEach(([arq, d], i) => {
  const x = M + i * (3.6 + GAP);
  imagem(s, arq, x, yQ, 3.6, 2.025, d);
  texto(s, d, { x, y: yQ + 2.15, w: 3.6, h: 0.6, fontSize: 14, color: APOIO, objectName: `Legenda quadro ${i + 1}` });
});
texto(s, "Vídeos provisórios gerados por IA, que serão trocados pelos vídeos gravados pelo grupo.",
  { x: M, y: yQ + 2.95, w: 7.5, h: 0.3, fontSize: 12, color: C.accent6, italic: true, objectName: "Aviso vídeos" });
const xA = M + 2 * (3.6 + GAP), wA = 12.633 - xA;
cartao(s, xA, yQ, wA, 6.7 - yQ, "Cartão avaliação");
texto(s, "Avaliação por vídeo", { x: xA + 0.3, y: yQ + 0.25, w: wA - 0.6, h: 0.4, fontSize: 18, bold: true });
texto(s, "Para cada quadro: o modelo avisou corrosão? Comparamos com o que anotamos assistindo ao vídeo.",
  { x: xA + 0.3, y: yQ + 0.72, w: wA - 0.6, h: 0.95, fontSize: 14, color: APOIO, objectName: "Texto avaliação" });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: xA + 0.3, y: yQ + 1.8, w: wA - 0.6, h: 6.7 - yQ - 2.1, rectRadius: 0.1,
  fill: { color: CARTAO }, line: { color: LARANJA, width: 1, dashType: "dash" }, objectName: "Espaço resultados" });
texto(s, "A preencher: falsos positivos e falsos negativos dos vídeos gravados pelo grupo",
  { x: xA + 0.55, y: yQ + 1.8, w: wA - 1.1, h: 6.7 - yQ - 2.1, fontSize: 14, color: LARANJA, valign: "middle", objectName: "Texto a preencher" });
s.addNotes("O vídeo é lido quadro a quadro com cv2.VideoCapture; cada quadro passa pela mesma função da Etapa 1. Quadros seguidos com corrosão viram trechos (ex.: de 0:12 a 0:25), exportados em CSV. Avaliação: comparamos, quadro a quadro, o que o modelo disse com o que anotamos. Com limiar 0,25: a coluna teve corrosão encontrada em 184 de 190 quadros; no galpão limpo houve um alarme fraco em 9 quadros do primeiro segundo (ver Limitações).");

// =====================================================================
// 11. ETAPA 3 — APP
// =====================================================================
s = conteudo("Etapas", "06  ·  ETAPA 3", "O aplicativo",
  "Uma janela do Windows, feita em Python (customtkinter), que usa as funções das Etapas 1 e 2");
imagem(s, "app.png", M, TOPO - 0.05, 7.2, 7.2 * 937 / 1520, "Tela do aplicativo analisando um vídeo");
[["01", "Vídeo ou imagem", "Escolha o arquivo e o limiar de confiança"],
 ["02", "Player", "O vídeo marcado toca dentro do app"],
 ["03", "Destaques", "Os 3 quadros com maior confiança"],
 ["04", "Exportar", "Trechos em CSV e as imagens"]].forEach(([n, t, d], i) => {
  const y = TOPO + i * 1.1, x = 8.3;
  numero(s, n, x, y + 0.04, `Número recurso ${n}`);
  texto(s, t, { x: x + 0.6, y, w: 12.633 - x - 0.6, h: 0.4, fontSize: 18, bold: true, objectName: `Recurso ${t}` });
  texto(s, d, { x: x + 0.6, y: y + 0.42, w: 12.633 - x - 0.6, h: 0.5, fontSize: 14, color: APOIO, objectName: `Descrição ${t}` });
});
s.addNotes("Fazer a demonstração ao vivo: escolher o vídeo, analisar, mostrar o player, os destaques e exportar o CSV. Plano B: vídeo gravado da tela.");

// =====================================================================
// 12. LIMITAÇÕES
// =====================================================================
pres.addSection({ title: "Encerramento" });
s = conteudo("Encerramento", "LIMITAÇÕES", "O que ainda pode melhorar", "Os erros mais comuns que vimos nos testes e o que faríamos a seguir");
const wL = 3.9;
[["Limitações", ["Cores parecidas confundem o modelo, como a madeira",
                 "Às vezes marca o quadro inteiro, com confiança baixa",
                 "Recall de 0,41: parte da corrosão passa despercebida"]],
 ["Próximos passos", ["Modelo maior (YOLOv8s) e evolução com mais rodadas",
                      "Mais fotos de perto, parecidas com as dos vídeos",
                      "Avaliar em mais vídeos reais de peças"]]].forEach(([t, itens], i) => {
  const x = M + i * (wL + GAP);
  cartao(s, x, TOPO, wL, 3.85, `Cartão ${t}`);
  texto(s, t, { x: x + 0.35, y: TOPO + 0.3, w: wL - 0.7, h: 0.4, fontSize: 18, bold: true, color: i === 0 ? LARANJA : TEXTO });
  texto(s, itens.map((it, k) => ({ text: it, options: { bullet: true, breakLine: k < itens.length - 1, paraSpaceAfter: 12 } })),
    { x: x + 0.35, y: TOPO + 0.9, w: wL - 0.7, h: 2.75, fontSize: 16, color: APOIO, objectName: `Lista ${t}` });
});
const xR = M + 2 * (wL + GAP), wR2 = 12.633 - xR;
imagem(s, "limitacao_quadro_inteiro.png", xR, TOPO, wR2, wR2 * 9 / 16, "Galpão limpo com uma caixa fraca no quadro inteiro");
texto(s, "Galpão limpo: caixa fraca (até 0,30) no quadro inteiro, em 9 de 190 quadros. Vem das fotos de treino marcadas por inteiro.",
  { x: xR, y: TOPO + wR2 * 9 / 16 + 0.2, w: wR2, h: 1.2, fontSize: 14, color: APOIO, objectName: "Legenda quadro inteiro" });
s.addNotes("Ser honesto sobre os erros: cor parecida (madeira), caixa no quadro inteiro e recall baixo. A caixa no quadro inteiro vem de conjuntos do Roboflow que marcaram a foto toda como corrosão; ela tem confiança baixa e some com limiar 0,40. Próximos passos: modelo maior e evolução com mais rodadas, fotos de perto e mais vídeos reais.");

// =====================================================================
// 13. FINAL
// =====================================================================
s = pres.addSlide({ masterName: "CAPA", sectionTitle: "Encerramento" });
s.addImage({ path: LOGO, x: M, y: 0.6, w: 0.5 * 1920 / 780, h: 0.5, altText: "Logo da UFLA" });
texto(s, "Obrigado!", { x: M, y: 2.35, w: 5.8, h: 1.2, fontSize: 54, bold: true, fontFace: THEME.headFontFace, valign: "middle", objectName: "Obrigado" });
texto(s, "Perguntas?", { x: M, y: 3.55, w: 5.8, h: 0.5, fontSize: 20, color: APOIO, objectName: "Perguntas" });
texto(s, "Gabriel Asarias de Oliveira  ·  Kauã Victor  ·  Lara Florisbela", { x: M, y: 5.35, w: 6.2, h: 0.35, fontSize: 14, objectName: "Integrantes" });
texto(s, "github.com/gabriel-asarias/analise-corrosion", { x: M, y: 5.78, w: 6.2, h: 0.3, fontSize: 12, color: APOIO, objectName: "Repositório" });
const conclusoes = [["01", "Modelo YOLOv8n treinado para corrosão: mAP50 de 0,46 no teste"],
                    ["02", "Detecção em imagem e em vídeo, com os instantes exportados em CSV"],
                    ["03", "Aplicativo que roda no notebook, sem GPU"]];
const hF = 1.25, yF = (7.5 - (3 * hF + 2 * GAP)) / 2, xF = 7.0, wF = 12.633 - 7.0;
conclusoes.forEach(([n, t], i) => {
  const y = yF + i * (hF + GAP);
  cartao(s, xF, y, wF, hF, `Conclusão ${n}`);
  numero(s, n, xF + 0.35, y + 0.25, `Número conclusão ${n}`);
  texto(s, t, { x: xF + 0.35, y: y + 0.55, w: wF - 0.7, h: 0.55, fontSize: 16, objectName: `Conclusão ${n} texto` });
});
s.addNotes("Fechar com as três entregas: o modelo treinado, a detecção em imagem e vídeo com os instantes e o aplicativo. Abrir para perguntas.");

// ---------- grava e aplica o tema ----------
(async () => {
  await pres.writeFile({ fileName: SAIDA });
  await applyTheme(SAIDA, THEME);
  console.log("ok:", SAIDA);
})();
