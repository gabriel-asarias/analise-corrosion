"""Prepara as imagens do deck: recorta no formato de cada espaço, arredonda os cantos e salva em PNG.
Também extrai os dados do treino (mAP50 por época) para o gráfico nativo."""
import csv
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from ultralytics import YOLO

PROJ = Path(r"C:\Users\gabri\OneDrive\Documents\IA APLICADA A IMG\Projeto-final")
OUT = Path(__file__).parent / "img"
OUT.mkdir(exist_ok=True)
DPI = 200          # pixels por polegada nas imagens do deck
RAIO_POL = 0.14    # raio dos cantos (igual ao dos cartões)
FUNDO = (14, 14, 14)


def bgr_para_pil(img):
    return Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))


def cobrir(pil, w_pol, h_pol, foco_x=0.5, foco_y=0.5):
    # recorta para preencher o espaço inteiro (como "object-fit: cover")
    W, H = int(w_pol * DPI), int(h_pol * DPI)
    escala = max(W / pil.width, H / pil.height)
    pil = pil.resize((max(W, round(pil.width * escala)), max(H, round(pil.height * escala))), Image.LANCZOS)
    x0 = int((pil.width - W) * foco_x)
    y0 = int((pil.height - H) * foco_y)
    return pil.crop((x0, y0, x0 + W, y0 + H))


def conter(pil, w_pol, h_pol, fundo=FUNDO):
    # cabe inteira no espaço, com fundo escuro em volta (como "object-fit: contain")
    W, H = int(w_pol * DPI), int(h_pol * DPI)
    escala = min(W / pil.width, H / pil.height)
    pil = pil.resize((round(pil.width * escala), round(pil.height * escala)), Image.LANCZOS)
    tela = Image.new("RGB", (W, H), fundo)
    tela.paste(pil, ((W - pil.width) // 2, (H - pil.height) // 2))
    return tela


def arredondar(pil, nome):
    pil = pil.convert("RGBA")
    raio = int(RAIO_POL * DPI)
    mascara = Image.new("L", pil.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0, 0, pil.width - 1, pil.height - 1), raio, fill=255)
    pil.putalpha(mascara)
    pil.save(OUT / nome)
    print("ok:", nome, pil.size)


def quadro(video, numero):
    v = cv2.VideoCapture(str(video))
    v.set(cv2.CAP_PROP_POS_FRAMES, numero)
    ok, q = v.read()
    v.release()
    return q


def abrir(caminho):
    return cv2.imdecode(np.fromfile(str(caminho), np.uint8), cv2.IMREAD_COLOR)


def desenhar(img, modelo, conf=0.25, fonte=0.8, linha=3, espessura_texto=2):
    # mesmo desenho das Etapas 1 e 2 (vermelho, linha 3)
    r = modelo.predict(img, conf=conf, verbose=False)[0]
    img = img.copy()
    for c in r.boxes:
        x1, y1, x2, y2 = [int(v) for v in c.xyxy[0].tolist()]
        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 0, 255), linha)
        texto = f"corrosao {float(c.conf[0]):.2f}"
        (tw, th), _ = cv2.getTextSize(texto, cv2.FONT_HERSHEY_SIMPLEX, fonte, espessura_texto)
        xt = min(x1, img.shape[1] - tw - 4)  # o rótulo não sai da imagem
        cv2.putText(img, texto, (xt, max(y1 - 10, th + 4)), cv2.FONT_HERSHEY_SIMPLEX, fonte, (0, 0, 255), espessura_texto)
    return img


modelo = YOLO(str(PROJ / "modelos" / "best.pt"))
TESTE = PROJ / "dataset_corrosao" / "test" / "images"

# capa: quadro do vídeo marcado (parafuso detectado) -> retrato 5.23 x 6.3
capa = quadro(PROJ / "resultado" / "etapa2" / "viga_marcado.mp4", 10)[95:, 300:960]
arredondar(cobrir(bgr_para_pil(capa), 5.23, 6.3, foco_x=0.5), "capa.png")

# contexto: foto do grupo (viga) -> 5.23 x 4.4
viga = abrir(PROJ / "imagens" / "viga-img.jpg")
arredondar(cobrir(bgr_para_pil(viga), 5.23, 4.4, foco_y=0.45), "contexto.png")

# dados: 4 fotos do conjunto de teste -> 2.715 x 2.0
for i, nome in enumerate(["corrosion-detection-v7i-yolov8__004838.jpg", "corrosion-detection-v7i-yolov8__004505.jpg",
                          "corrosion-detection-1-v7i-yolov8__003754.jpg", "corrosion-detection-v7i-yolov8__005859.jpg"], 1):
    arredondar(cobrir(bgr_para_pil(abrir(TESTE / nome)), 2.715, 2.0), f"dados_{i}.png")

# etapa 1: as duas fotos marcadas, no mesmo formato -> 5.515 x 3.0 (contain)
arredondar(conter(bgr_para_pil(abrir(PROJ / "resultado" / "etapa1_corrosao_mancha.jpg")), 5.515, 3.0), "etapa1_mancha.png")
viga_q = cv2.resize(abrir(PROJ / "imagens" / "viga-img.jpg"), None, fx=0.25, fy=0.25)
arredondar(conter(bgr_para_pil(desenhar(viga_q, modelo, fonte=2.4, linha=6, espessura_texto=5)), 5.515, 3.0), "etapa1_viga.png")

# etapa 2: quadros inteiros (16:9, com o instante e o aviso) -> 3.6 x 2.025
q_viga = quadro(PROJ / "resultado" / "etapa2" / "viga_marcado.mp4", 10)
q_limpo = quadro(PROJ / "resultado" / "etapa2" / "vigas2_marcado.mp4", 95)
arredondar(cobrir(bgr_para_pil(q_viga), 3.6, 2.025), "etapa2_viga.png")
arredondar(cobrir(bgr_para_pil(q_limpo), 3.6, 2.025), "etapa2_limpo.png")

# etapa 3: print do app -> 7.6 x 4.69
app = Image.open(Path(__file__).parent.parent / "teste_app" / "2_viga.png").convert("RGB")
arredondar(cobrir(app, 7.6, 7.6 * app.height / app.width), "app.png")

# limitações: galpão limpo, quadro 6 (0,25 s), um dos 9 quadros com a caixa fraca no quadro inteiro -> 3.533 x 1.987
q_alarme = quadro(PROJ / "resultado" / "etapa2" / "vigas2_marcado.mp4", 6)
arredondar(cobrir(bgr_para_pil(q_alarme), 3.533, 3.533 * 9 / 16), "limitacao_quadro_inteiro.png")

# dados dos gráficos: mAP50 na validação por época (treinos de 30 e de 60 épocas)
def map50_por_epoca(arquivo):
    valores = []
    with open(arquivo, encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            linha = {k.strip(): v for k, v in linha.items()}
            valores.append(round(float(linha["metrics/mAP50(B)"]), 3))
    return valores


map50_30 = map50_por_epoca(PROJ / "corrosao_yolov8n" / "results.csv")
map50_60 = map50_por_epoca(PROJ / "modelos" / "treino_60_epocas" / "results.csv")

# evolução: fitness (mAP50-95 na validação) de cada rodada
fitness = []
with open(PROJ / "modelos" / "evolucao" / "tune_results.ndjson", encoding="utf-8") as f:
    for linha in f:
        if linha.strip():
            fitness.append(round(json.loads(linha)["fitness"], 4))

(OUT / "treino.json").write_text(json.dumps({"map50_30": map50_30, "map50_60": map50_60, "fitness": fitness}))
print("gráfico: 30 ép. mAP50 final", map50_30[-1], "| 60 ép. mAP50 final", map50_60[-1])
print("evolução:", len(fitness), "rodadas | inicial", fitness[0], "| melhor das outras", max(fitness[1:]))
