"""
Projeto Final — Etapa 3: Aplicativo de detecção de corrosão em vídeo e imagem

O usuário escolhe um VÍDEO ou uma IMAGEM, clica em "Analisar" e vê:
- o resultado marcado (vídeo tocando dentro do app, ou a imagem);
- os 3 destaques com maior confiança, em um carrossel;
- a lista de trechos com corrosão (vídeo) ou das detecções (imagem);
- um botão para exportar os resultados (CSV + imagens).

As funções de detecção são as MESMAS das Etapas 1 e 2.

Como rodar (com o ambiente ambientevisao ativado):
    python app_corrosao.py
"""
import csv
import time
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk # janelas com visual moderno (versão do Tkinter)
import cv2
import numpy as np
from PIL import Image        # o customtkinter mostra imagens no formato do PIL
from ultralytics import YOLO


# =========================================================
# 1. Caminhos
# Relativos à pasta deste arquivo: o app funciona em qualquer
# computador, desde que a pasta Projeto-final venha inteira.
# =========================================================
PASTA_APP = Path(__file__).parent
CAMINHO_MODELO = PASTA_APP / "modelos" / "best.pt"
CAMINHO_LOGO = PASTA_APP / "assets" / "logo_ufla_branco.png"
PASTA_SAIDA = PASTA_APP / "resultado" / "app" # onde o vídeo marcado é gravado
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

EXTENSOES_VIDEO = [".mp4", ".avi", ".mov", ".mkv"]
EXTENSOES_IMAGEM = [".jpg", ".jpeg", ".png", ".bmp", ".webp"]


# =========================================================
# 2. Tema ("design system"): cores, fonte e medidas
# =========================================================
COR_FUNDO = "#141414"
COR_PAINEL = "#1F1F1F"
COR_CAMPO = "#2A2A2A"
COR_BOTAO_2 = "#3A3A3A"      # botões secundários
COR_BOTAO_2_HOVER = "#474747"
COR_TEXTO = "#F2F2F2"
COR_TEXTO_2 = "#A6A6A6"      # textos de apoio
COR_PRIMARIA = "#3D50C3"     # botão principal (Analisar)
COR_PRIMARIA_HOVER = "#4B5FD6"
COR_CORROSAO = "#E5533D"     # destaque para corrosão

FONTE = "Segoe UI"           # fonte do próprio Windows
RAIO_PAINEL = 14
RAIO_BOTAO = 10
ESPACO = 16

LARGURA_PLAYER, ALTURA_PLAYER = 624, 351     # 16:9
LARGURA_DESTAQUE, ALTURA_DESTAQUE = 240, 135 # 16:9
QTD_DESTAQUES = 3


# =========================================================
# 3. Funções de detecção (as mesmas das Etapas 1 e 2)
# =========================================================
def abrir(caminho):
    # np.fromfile + cv2.imdecode: funciona com acentos no caminho (Aula 03)
    stream = np.fromfile(str(caminho), dtype=np.uint8)
    return cv2.imdecode(stream, cv2.IMREAD_COLOR)


def carregar_modelo(caminho_modelo):
    caminho_modelo = Path(caminho_modelo)

    if not caminho_modelo.is_file():
        print(f"Erro: o modelo não foi encontrado em: {caminho_modelo}")
        return None

    return YOLO(str(caminho_modelo))


def plotar_deteccoes(imagem, deteccoes, cor=(0, 0, 255), largura_linha=3):
    imagem_box = imagem.copy() # copia para não riscar a imagem original

    for deteccao in deteccoes:
        x1, y1, x2, y2 = deteccao["caixa"]
        texto = f'{deteccao["classe"]} {deteccao["confianca"]:.2f}'

        cv2.rectangle(imagem_box, (x1, y1), (x2, y2), cor, largura_linha)
        cv2.putText(imagem_box, texto, (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, cor, 2)

    return imagem_box


def detectar_na_imagem(imagem, modelo, confianca=0.25):
    resultado = modelo.predict(source=imagem, conf=confianca, verbose=False)[0]

    deteccoes = []
    for caixa in resultado.boxes:
        x1, y1, x2, y2 = caixa.xyxy[0].tolist()
        classe_id = int(caixa.cls[0])

        deteccoes.append({
            "classe": modelo.names[classe_id],
            "confianca": round(float(caixa.conf[0]), 2),
            "caixa": (int(x1), int(y1), int(x2), int(y2)),
        })

    imagem_marcada = plotar_deteccoes(imagem, deteccoes)

    return imagem_marcada, deteccoes


def informacoes_video(caminho_video):
    video = cv2.VideoCapture(str(caminho_video))
    if not video.isOpened():
        return None

    fps = video.get(cv2.CAP_PROP_FPS)
    total_quadros = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
    info = {
        "nome": Path(caminho_video).stem,
        "fps": fps,
        "total_quadros": total_quadros,
        "duracao_s": round(total_quadros / fps, 2),
        "largura": int(video.get(cv2.CAP_PROP_FRAME_WIDTH)),
        "altura": int(video.get(cv2.CAP_PROP_FRAME_HEIGHT)),
    }
    video.release()
    return info


def escrever_legenda(quadro, instante, tem_corrosao):
    cv2.rectangle(quadro, (0, 0), (620, 50), (0, 0, 0), -1)
    cv2.putText(quadro, f"t = {instante:6.2f} s", (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)

    if tem_corrosao:
        cv2.putText(quadro, "CORROSAO DETECTADA", (250, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)
    return quadro


CONFIANCA_MINIMA = 0.10


def analisar_video(caminho_video, modelo, pasta_saida, confianca=0.25, ao_progredir=None):
    # igual à Etapa 2; a única novidade é o "ao_progredir":
    # uma função chamada a cada 5 quadros para atualizar a barra de progresso do app
    info = informacoes_video(caminho_video)
    if info is None:
        return None

    caminho_saida = Path(pasta_saida) / f'{info["nome"]}_marcado.mp4'
    codec = cv2.VideoWriter_fourcc(*"mp4v")
    gravador = cv2.VideoWriter(str(caminho_saida), codec, info["fps"], (info["largura"], info["altura"]))

    video = cv2.VideoCapture(str(caminho_video))
    registros = []
    numero_quadro = 0

    while True:
        ok, quadro = video.read()
        if not ok:
            break

        instante = numero_quadro / info["fps"]

        _, todas = detectar_na_imagem(quadro, modelo, confianca=CONFIANCA_MINIMA)

        deteccoes = []
        maior_confianca = 0.0
        for deteccao in todas:
            if deteccao["confianca"] >= confianca:
                deteccoes.append(deteccao)
            if deteccao["confianca"] > maior_confianca:
                maior_confianca = deteccao["confianca"]

        quadro_marcado = plotar_deteccoes(quadro, deteccoes)
        escrever_legenda(quadro_marcado, instante, len(deteccoes) > 0)
        gravador.write(quadro_marcado)

        registros.append({
            "quadro": numero_quadro,
            "instante_s": round(instante, 2),
            "qtd_deteccoes": len(deteccoes),
            "maior_confianca": maior_confianca,
        })
        numero_quadro += 1

        if ao_progredir is not None and numero_quadro % 5 == 0:
            ao_progredir(numero_quadro, info["total_quadros"])

    video.release()
    gravador.release()
    return registros


def agrupar_intervalos(registros, tolerancia_s=0.5):
    intervalos = []
    for registro in registros:
        if registro["qtd_deteccoes"] == 0:
            continue
        instante = registro["instante_s"]

        if len(intervalos) > 0 and instante - intervalos[-1]["fim_s"] <= tolerancia_s:
            intervalos[-1]["fim_s"] = instante
            if registro["maior_confianca"] > intervalos[-1]["maior_confianca"]:
                intervalos[-1]["maior_confianca"] = registro["maior_confianca"]
        else:
            intervalos.append({"inicio_s": instante, "fim_s": instante, "maior_confianca": registro["maior_confianca"]})
    return intervalos


def formatar_tempo(segundos):
    minutos = int(segundos // 60)
    return f"{minutos:02d}:{segundos - minutos * 60:05.2f}"


def salvar_csv(linhas, caminho_csv, colunas):
    with open(caminho_csv, "w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas, delimiter=";")
        escritor.writeheader()
        escritor.writerows(linhas)


# =========================================================
# 4. Destaques (as 3 imagens do carrossel)
# =========================================================
def maior_confianca(registro):
    return registro["maior_confianca"] # usada para ordenar os quadros (sorted)


def confianca_da_deteccao(deteccao):
    return deteccao["confianca"] # usada para ordenar as detecções (sorted)


def destaques_do_video(caminho_video_marcado, registros, quantidade=QTD_DESTAQUES, distancia_minima_s=1.0):
    # os quadros com MAIOR confiança, com pelo menos 1 s entre eles
    # (sem essa distância, os 3 melhores seriam quadros vizinhos, quase iguais)
    com_corrosao = []
    for registro in registros:
        if registro["qtd_deteccoes"] > 0:
            com_corrosao.append(registro)
    com_corrosao = sorted(com_corrosao, key=maior_confianca, reverse=True) # do maior para o menor

    escolhidos = []
    for registro in com_corrosao:
        longe_dos_outros = True
        for escolhido in escolhidos:
            if abs(registro["instante_s"] - escolhido["instante_s"]) < distancia_minima_s:
                longe_dos_outros = False
        if longe_dos_outros:
            escolhidos.append(registro)
        if len(escolhidos) == quantidade:
            break

    # lê cada quadro escolhido do vídeo marcado (já tem as caixas desenhadas)
    video = cv2.VideoCapture(str(caminho_video_marcado))
    destaques = []
    for registro in escolhidos:
        video.set(cv2.CAP_PROP_POS_FRAMES, registro["quadro"]) # pula direto para o quadro
        ok, quadro = video.read()
        if ok:
            destaques.append({"imagem": quadro, "quadro": registro["quadro"],
                              "titulo": formatar_tempo(registro["instante_s"]),
                              "confianca": registro["maior_confianca"],
                              "detalhe": f'{registro["qtd_deteccoes"]} caixa(s) no quadro'})
    video.release()
    return destaques


def destaques_da_imagem(imagem_marcada, deteccoes, quantidade=QTD_DESTAQUES):
    # recortes ampliados das caixas com MAIOR confiança
    altura, largura = imagem_marcada.shape[:2]
    ordenadas = sorted(deteccoes, key=confianca_da_deteccao, reverse=True) # da maior para a menor

    destaques = []
    for i, deteccao in enumerate(ordenadas[:quantidade], start=1):
        x1, y1, x2, y2 = deteccao["caixa"]
        margem_x = int((x2 - x1) * 0.25) # um pouco de margem em volta da caixa
        margem_y = int((y2 - y1) * 0.25)
        recorte = imagem_marcada[max(y1 - margem_y, 0):min(y2 + margem_y, altura),
                                 max(x1 - margem_x, 0):min(x2 + margem_x, largura)]
        destaques.append({"imagem": recorte, "quadro": None, "titulo": f"Caixa {i}",
                          "confianca": deteccao["confianca"],
                          "detalhe": f"{x2 - x1} x {y2 - y1} pixels"})
    return destaques


# =========================================================
# 5. Estado do aplicativo (o que está carregado no momento)
# =========================================================
estado = {
    "caminho": None,         # arquivo escolhido pelo usuário
    "tipo": None,            # "video" ou "imagem"
    "imagem": None,          # a imagem escolhida (quando for imagem)
    "imagem_marcada": None,  # a imagem com as caixas (depois da análise)
    "deteccoes": [],         # detecções da imagem
    "registros": [],         # um registro por quadro (vídeo)
    "intervalos": [],        # trechos com corrosão (vídeo)
    "destaques": [],         # as imagens do carrossel
    "destaque_atual": 0,     # posição do carrossel
    "player": None,          # cv2.VideoCapture do vídeo que está no player
    "fps": 24.0,
    "total_quadros": 0,
    "quadro_atual": 0,
    "tocando": False,
}

modelo = carregar_modelo(CAMINHO_MODELO)


# =========================================================
# 6. Montando a janela
# =========================================================
ctk.set_appearance_mode("dark")

janela = ctk.CTk(fg_color=COR_FUNDO)
janela.title("Detecção de Corrosão — UFLA")
janela.geometry("1200x740")
janela.minsize(1100, 720)

fonte_titulo = ctk.CTkFont(family=FONTE, size=30, weight="bold")
fonte_cabecalho = ctk.CTkFont(family=FONTE, size=18, weight="bold")
fonte_rotulo = ctk.CTkFont(family=FONTE, size=14, weight="bold")
fonte_texto = ctk.CTkFont(family=FONTE, size=14)
fonte_pequena = ctk.CTkFont(family=FONTE, size=12)
fonte_botao = ctk.CTkFont(family=FONTE, size=15, weight="bold")

# --- cabeçalho: logo + nome do app ---
cabecalho = ctk.CTkFrame(janela, fg_color=COR_FUNDO)
cabecalho.pack(fill="x", padx=ESPACO * 1.5, pady=(ESPACO, 0))

if CAMINHO_LOGO.is_file():
    logo_pil = Image.open(CAMINHO_LOGO)
    altura_logo = 40
    largura_logo = int(logo_pil.width * altura_logo / logo_pil.height) # mantém a proporção
    logo = ctk.CTkImage(light_image=logo_pil, dark_image=logo_pil, size=(largura_logo, altura_logo))
    ctk.CTkLabel(cabecalho, image=logo, text="").pack(side="left")

ctk.CTkLabel(cabecalho, text="Detecção de Corrosão", font=fonte_cabecalho,
             text_color=COR_TEXTO).pack(side="left", padx=ESPACO)
ctk.CTkLabel(cabecalho, text="Projeto Final · IA Aplicada à Análise de Imagens", font=fonte_pequena,
             text_color=COR_TEXTO_2).pack(side="right")

# --- corpo: coluna da esquerda (controles) e da direita (resultado) ---
corpo = ctk.CTkFrame(janela, fg_color=COR_FUNDO)
corpo.pack(fill="both", expand=True, padx=ESPACO * 1.5, pady=ESPACO)
corpo.grid_columnconfigure(1, weight=1) # a coluna da direita ocupa o espaço que sobrar
corpo.grid_rowconfigure(0, weight=1)

coluna_esq = ctk.CTkFrame(corpo, fg_color=COR_PAINEL, corner_radius=RAIO_PAINEL, width=380)
coluna_esq.grid(row=0, column=0, sticky="ns", padx=(0, ESPACO))
coluna_esq.pack_propagate(False) # mantém a largura fixa de 380

coluna_dir = ctk.CTkFrame(corpo, fg_color=COR_FUNDO)
coluna_dir.grid(row=0, column=1, sticky="nsew")

# ---------- coluna da esquerda ----------
ctk.CTkLabel(coluna_esq, text="Analisar", font=fonte_titulo,
             text_color=COR_TEXTO).pack(anchor="w", padx=24, pady=(24, 0))
ctk.CTkLabel(coluna_esq, text="Encontre corrosão em peças metálicas a partir de um vídeo ou de uma imagem.",
             font=fonte_texto, text_color=COR_TEXTO_2, wraplength=320, justify="left").pack(anchor="w", padx=24)

# escolha do arquivo
ctk.CTkLabel(coluna_esq, text="Arquivo", font=fonte_rotulo,
             text_color=COR_TEXTO).pack(anchor="w", padx=24, pady=(24, 6))
cartao_arquivo = ctk.CTkFrame(coluna_esq, fg_color=COR_CAMPO, corner_radius=RAIO_BOTAO)
cartao_arquivo.pack(fill="x", padx=24)
botao_escolher = ctk.CTkButton(cartao_arquivo, text="+  Escolher vídeo ou imagem", font=fonte_texto, height=36,
                               fg_color=COR_BOTAO_2, hover_color=COR_BOTAO_2_HOVER, corner_radius=RAIO_BOTAO)
botao_escolher.pack(anchor="w", padx=12, pady=(12, 6))
rotulo_nome_arquivo = ctk.CTkLabel(cartao_arquivo, text="Nenhum arquivo escolhido", font=fonte_rotulo,
                                   text_color=COR_TEXTO, anchor="w")
rotulo_nome_arquivo.pack(fill="x", padx=14)
rotulo_info_arquivo = ctk.CTkLabel(cartao_arquivo, text="Vídeo: .mp4 .avi .mov  ·  Imagem: .jpg .png",
                                   font=fonte_pequena, text_color=COR_TEXTO_2, anchor="w")
rotulo_info_arquivo.pack(fill="x", padx=14, pady=(0, 10))

# limiar de confiança
linha_limiar = ctk.CTkFrame(coluna_esq, fg_color=COR_PAINEL)
linha_limiar.pack(fill="x", padx=24, pady=(22, 0))
ctk.CTkLabel(linha_limiar, text="Limiar de confiança", font=fonte_rotulo, text_color=COR_TEXTO).pack(side="left")
rotulo_limiar = ctk.CTkLabel(linha_limiar, text="0.25", font=fonte_rotulo, text_color=COR_TEXTO)
rotulo_limiar.pack(side="right")

slider_limiar = ctk.CTkSlider(coluna_esq, from_=0.10, to=0.90, number_of_steps=16,
                              progress_color=COR_PRIMARIA, button_color=COR_TEXTO, button_hover_color=COR_TEXTO)
slider_limiar.set(0.25)
slider_limiar.pack(fill="x", padx=18, pady=(6, 4))
ctk.CTkLabel(coluna_esq, text="Menor: encontra mais corrosão, mas com mais alarmes falsos.\n"
                              "Maior: menos alarmes falsos, mas pode deixar passar.",
             font=fonte_pequena, text_color=COR_TEXTO_2, justify="left").pack(anchor="w", padx=24)

# botão principal + progresso
botao_analisar = ctk.CTkButton(coluna_esq, text="Analisar", font=fonte_botao, height=46,
                               fg_color=COR_PRIMARIA, hover_color=COR_PRIMARIA_HOVER, corner_radius=RAIO_BOTAO,
                               state="disabled")
botao_analisar.pack(fill="x", padx=24, pady=(26, 10))
barra_progresso = ctk.CTkProgressBar(coluna_esq, progress_color=COR_PRIMARIA, fg_color=COR_CAMPO, height=8)
barra_progresso.set(0)
barra_progresso.pack(fill="x", padx=24)
rotulo_status = ctk.CTkLabel(coluna_esq, text="Escolha um vídeo ou uma imagem para começar.", font=fonte_pequena,
                             text_color=COR_TEXTO_2, wraplength=330, justify="left", anchor="w")
rotulo_status.pack(fill="x", padx=24, pady=(6, 0))

# rodapé da coluna: exportar
botao_exportar = ctk.CTkButton(coluna_esq, text="Exportar resultados (CSV + imagens)", font=fonte_texto, height=38,
                               fg_color=COR_BOTAO_2, hover_color=COR_BOTAO_2_HOVER, corner_radius=RAIO_BOTAO,
                               state="disabled")
botao_exportar.pack(side="bottom", fill="x", padx=24, pady=24)

# ---------- coluna da direita: player (vídeo ou imagem) ----------
cartao_player = ctk.CTkFrame(coluna_dir, fg_color=COR_PAINEL, corner_radius=RAIO_PAINEL)
cartao_player.pack(fill="x")

# imagem preta usada quando ainda não há arquivo (o texto aparece por cima)
imagem_vazia_player = ctk.CTkImage(Image.new("RGB", (16, 9), "#000000"), size=(LARGURA_PLAYER, ALTURA_PLAYER))
tela = ctk.CTkLabel(cartao_player, image=imagem_vazia_player, text="Escolha um vídeo ou uma imagem para começar",
                    compound="center", font=fonte_texto, text_color=COR_TEXTO_2,
                    width=LARGURA_PLAYER, height=ALTURA_PLAYER) # tamanho fixo
tela.pack(padx=ESPACO, pady=(ESPACO, 8))

controles = ctk.CTkFrame(cartao_player, fg_color=COR_PAINEL)
controles.pack(fill="x", padx=ESPACO, pady=(0, 12))
botao_play = ctk.CTkButton(controles, text="▶", width=44, height=34, font=fonte_botao,
                           fg_color=COR_BOTAO_2, hover_color=COR_BOTAO_2_HOVER, corner_radius=RAIO_BOTAO)
botao_play.pack(side="left")
rotulo_tempo = ctk.CTkLabel(controles, text="00:00.00 / 00:00.00", font=fonte_pequena, text_color=COR_TEXTO_2)
rotulo_tempo.pack(side="right")
slider_tempo = ctk.CTkSlider(controles, from_=0, to=1, progress_color=COR_PRIMARIA,
                             button_color=COR_TEXTO, button_hover_color=COR_TEXTO)
slider_tempo.set(0)
slider_tempo.pack(side="left", fill="x", expand=True, padx=12)

# ---------- coluna da direita: destaques (carrossel) + lista ----------
cartao_resultado = ctk.CTkFrame(coluna_dir, fg_color=COR_PAINEL, corner_radius=RAIO_PAINEL)
cartao_resultado.pack(fill="both", expand=True, pady=(ESPACO, 0))
cartao_resultado.grid_columnconfigure(1, weight=1)

# títulos das duas partes
ctk.CTkLabel(cartao_resultado, text="Destaques: maior confiança", font=fonte_rotulo,
             text_color=COR_TEXTO).grid(row=0, column=0, sticky="w", padx=ESPACO, pady=(12, 6))
rotulo_titulo_lista = ctk.CTkLabel(cartao_resultado, text="Trechos com corrosão", font=fonte_rotulo,
                                   text_color=COR_TEXTO)
rotulo_titulo_lista.grid(row=0, column=1, sticky="w", padx=ESPACO, pady=(12, 6))

# carrossel: seta | imagem | seta | legenda
carrossel = ctk.CTkFrame(cartao_resultado, fg_color=COR_PAINEL)
carrossel.grid(row=1, column=0, sticky="nw", padx=(ESPACO, 0), pady=(0, 12))

botao_anterior = ctk.CTkButton(carrossel, text="‹", width=30, height=ALTURA_DESTAQUE, font=fonte_titulo,
                               fg_color=COR_CAMPO, hover_color=COR_BOTAO_2_HOVER, corner_radius=RAIO_BOTAO,
                               state="disabled")
botao_anterior.pack(side="left")
imagem_vazia_destaque = ctk.CTkImage(Image.new("RGB", (16, 9), COR_CAMPO), size=(LARGURA_DESTAQUE, ALTURA_DESTAQUE))
imagem_destaque = ctk.CTkLabel(carrossel, image=imagem_vazia_destaque, text="Os destaques aparecem\naqui após a análise",
                               compound="center", font=fonte_pequena, text_color=COR_TEXTO_2,
                               width=LARGURA_DESTAQUE, height=ALTURA_DESTAQUE) # tamanho fixo
imagem_destaque.pack(side="left", padx=6)
botao_proximo = ctk.CTkButton(carrossel, text="›", width=30, height=ALTURA_DESTAQUE, font=fonte_titulo,
                              fg_color=COR_CAMPO, hover_color=COR_BOTAO_2_HOVER, corner_radius=RAIO_BOTAO,
                              state="disabled")
botao_proximo.pack(side="left")

legenda = ctk.CTkFrame(carrossel, fg_color=COR_PAINEL, width=150)
legenda.pack(side="left", fill="y", padx=(12, 0))
rotulo_destaque_numero = ctk.CTkLabel(legenda, text="", font=fonte_pequena, text_color=COR_TEXTO_2, anchor="w")
rotulo_destaque_numero.pack(fill="x")
rotulo_destaque_titulo = ctk.CTkLabel(legenda, text="", font=fonte_cabecalho, text_color=COR_TEXTO, anchor="w")
rotulo_destaque_titulo.pack(fill="x")
rotulo_destaque_confianca = ctk.CTkLabel(legenda, text="", font=fonte_texto, text_color=COR_CORROSAO, anchor="w")
rotulo_destaque_confianca.pack(fill="x")
rotulo_destaque_detalhe = ctk.CTkLabel(legenda, text="", font=fonte_pequena, text_color=COR_TEXTO_2, anchor="w")
rotulo_destaque_detalhe.pack(fill="x", pady=(0, 8))
botao_ver_no_video = ctk.CTkButton(legenda, text="▶  Ver no vídeo", font=fonte_pequena, height=30, width=130,
                                   fg_color=COR_BOTAO_2, hover_color=COR_BOTAO_2_HOVER, corner_radius=RAIO_BOTAO,
                                   state="disabled")
botao_ver_no_video.pack(anchor="w")

# lista (trechos do vídeo ou detecções da imagem): mostra até 4 itens; o CSV exportado tem todos
QTD_ITENS_LISTA = 4
lista = ctk.CTkFrame(cartao_resultado, fg_color=COR_CAMPO, corner_radius=RAIO_BOTAO, height=ALTURA_DESTAQUE)
lista.grid(row=1, column=1, sticky="new", padx=ESPACO, pady=(0, 12))
lista.pack_propagate(False) # mantém a altura fixa
rotulo_lista_vazia = ctk.CTkLabel(lista, text="A lista aparece aqui após a análise", font=fonte_pequena,
                                  text_color=COR_TEXTO_2)
rotulo_lista_vazia.pack(pady=40)


# =========================================================
# 7. Funções da interface
# =========================================================
def mostrar_imagem(rotulo, imagem_bgr, largura_max, altura_max):
    # OpenCV (BGR) -> PIL (RGB) -> CTkImage, ajustando o tamanho sem distorcer
    altura, largura = imagem_bgr.shape[:2]
    escala = min(largura_max / largura, altura_max / altura)
    tamanho = (max(int(largura * escala), 1), max(int(altura * escala), 1))

    imagem_rgb = cv2.cvtColor(cv2.resize(imagem_bgr, tamanho), cv2.COLOR_BGR2RGB)
    imagem_pil = Image.fromarray(imagem_rgb)
    imagem_ctk = ctk.CTkImage(light_image=imagem_pil, dark_image=imagem_pil, size=tamanho)
    rotulo.configure(image=imagem_ctk, text="")


def mudar_status(texto, cor=COR_TEXTO_2):
    rotulo_status.configure(text=texto, text_color=cor)


# ---------- player ----------
def abrir_no_player(caminho_video):
    parar()
    fechar_player()

    video = cv2.VideoCapture(str(caminho_video))
    estado["player"] = video
    estado["fps"] = video.get(cv2.CAP_PROP_FPS)
    estado["total_quadros"] = int(video.get(cv2.CAP_PROP_FRAME_COUNT))

    ultimo = max(estado["total_quadros"] - 1, 1)
    slider_tempo.configure(from_=0, to=ultimo, number_of_steps=ultimo)
    ir_para_quadro(0)


def fechar_player():
    if estado["player"] is not None:
        estado["player"].release() # libera o arquivo de vídeo
        estado["player"] = None


def mostrar_proximo_quadro():
    ok, quadro = estado["player"].read()
    if not ok:
        return False # o vídeo acabou

    numero = int(estado["player"].get(cv2.CAP_PROP_POS_FRAMES)) - 1
    estado["quadro_atual"] = numero
    mostrar_imagem(tela, quadro, LARGURA_PLAYER, ALTURA_PLAYER)

    slider_tempo.set(numero)
    duracao = estado["total_quadros"] / estado["fps"]
    rotulo_tempo.configure(text=f'{formatar_tempo(numero / estado["fps"])} / {formatar_tempo(duracao)}')
    return True


def ir_para_quadro(numero):
    estado["player"].set(cv2.CAP_PROP_POS_FRAMES, numero) # pula para o quadro
    mostrar_proximo_quadro()


def tocar_quadros():
    # mostra um quadro e "agenda" o próximo com janela.after (como uma animação)
    if not estado["tocando"]:
        return
    inicio = time.time()
    if mostrar_proximo_quadro():
        gasto_ms = (time.time() - inicio) * 1000
        espera_ms = max(1, int(1000 / estado["fps"] - gasto_ms)) # desconta o tempo gasto para desenhar
        janela.after(espera_ms, tocar_quadros)
    else:
        parar()


def tocar_ou_pausar():
    if estado["player"] is None:
        return
    if estado["tocando"]:
        parar()
        return

    if estado["quadro_atual"] >= estado["total_quadros"] - 1: # estava no fim: volta ao começo
        ir_para_quadro(0)
    estado["tocando"] = True
    botao_play.configure(text="❚❚")
    tocar_quadros()


def parar():
    estado["tocando"] = False
    botao_play.configure(text="▶")


def ao_mover_tempo(valor):
    if estado["player"] is None:
        return
    parar()
    ir_para_quadro(int(valor))


def tocar_a_partir_de(segundos):
    parar()
    ir_para_quadro(int(segundos * estado["fps"]))
    tocar_ou_pausar()


def controles_do_player(ativos):
    estado_widget = "normal" if ativos else "disabled"
    botao_play.configure(state=estado_widget)
    slider_tempo.configure(state=estado_widget)


def mostrar_controles_de_video(mostrar):
    # na imagem não existe play nem "ver no vídeo": escondemos esses botões
    if mostrar:
        controles.pack(fill="x", padx=ESPACO, pady=(0, 12))
        botao_ver_no_video.pack(anchor="w")
    else:
        controles.pack_forget()
        botao_ver_no_video.pack_forget()


# ---------- carrossel de destaques ----------
def mostrar_destaque(indice):
    destaques = estado["destaques"]
    if len(destaques) == 0:
        imagem_destaque.configure(image=imagem_vazia_destaque, text="Nenhuma corrosão\ndetectada")
        for rotulo in (rotulo_destaque_numero, rotulo_destaque_titulo, rotulo_destaque_confianca, rotulo_destaque_detalhe):
            rotulo.configure(text="")
        for botao in (botao_anterior, botao_proximo, botao_ver_no_video):
            botao.configure(state="disabled")
        return

    estado["destaque_atual"] = indice
    destaque = destaques[indice]
    mostrar_imagem(imagem_destaque, destaque["imagem"], LARGURA_DESTAQUE, ALTURA_DESTAQUE)

    rotulo_destaque_numero.configure(text=f"Destaque {indice + 1} de {len(destaques)}")
    rotulo_destaque_titulo.configure(text=destaque["titulo"])
    rotulo_destaque_confianca.configure(text=f'Confiança: {destaque["confianca"]:.2f}')
    rotulo_destaque_detalhe.configure(text=destaque["detalhe"])

    botao_anterior.configure(state="normal" if indice > 0 else "disabled")
    botao_proximo.configure(state="normal" if indice < len(destaques) - 1 else "disabled")
    botao_ver_no_video.configure(state="normal" if estado["tipo"] == "video" else "disabled")


def destaque_anterior():
    mostrar_destaque(estado["destaque_atual"] - 1)


def proximo_destaque():
    mostrar_destaque(estado["destaque_atual"] + 1)


def ver_destaque_no_video():
    destaque = estado["destaques"][estado["destaque_atual"]]
    parar()
    ir_para_quadro(destaque["quadro"]) # para no quadro do destaque (o usuário dá o play)


# ---------- lista (trechos ou detecções) ----------
def limpar_lista(texto):
    for item in lista.winfo_children():
        item.destroy()
    ctk.CTkLabel(lista, text=texto, font=fonte_pequena, text_color=COR_TEXTO_2).pack(pady=40)


def avisar_itens_restantes(quantidade_total):
    restantes = quantidade_total - QTD_ITENS_LISTA
    if restantes > 0:
        ctk.CTkLabel(lista, text=f"+ {restantes} (exporte o CSV para ver todos)", font=fonte_pequena,
                     text_color=COR_TEXTO_2, anchor="w").pack(fill="x", padx=8)


def preencher_lista_trechos(intervalos):
    for item in lista.winfo_children():
        item.destroy()
    for i, intervalo in enumerate(intervalos[:QTD_ITENS_LISTA], start=1):
        texto = (f'{i}   {formatar_tempo(intervalo["inicio_s"])} → {formatar_tempo(intervalo["fim_s"])}'
                 f'   ·   {intervalo["maior_confianca"]:.2f}')
        # cada trecho é um botão: clicar pula o vídeo para o início do trecho
        # (o "lambda inicio=..." guarda o início DESTE trecho para quando o botão for clicado)
        ctk.CTkButton(lista, text=texto, font=fonte_pequena, anchor="w", height=28,
                      fg_color="transparent", hover_color=COR_BOTAO_2_HOVER, text_color=COR_TEXTO,
                      command=lambda inicio=intervalo["inicio_s"]: tocar_a_partir_de(inicio)).pack(fill="x", padx=4, pady=(4, 0))
    avisar_itens_restantes(len(intervalos))


def preencher_lista_deteccoes(deteccoes):
    for item in lista.winfo_children():
        item.destroy()
    ordenadas = sorted(deteccoes, key=confianca_da_deteccao, reverse=True)
    for i, deteccao in enumerate(ordenadas[:QTD_ITENS_LISTA], start=1):
        x1, y1, x2, y2 = deteccao["caixa"]
        ctk.CTkLabel(lista, text=f'{i}   {deteccao["classe"]}   ·   {deteccao["confianca"]:.2f}   ·   ({x1}, {y1}) a ({x2}, {y2})',
                     font=fonte_pequena, text_color=COR_TEXTO, anchor="w").pack(fill="x", padx=8, pady=(4, 0))
    avisar_itens_restantes(len(deteccoes))


# ---------- escolher arquivo ----------
def limpar_resultados():
    estado["registros"], estado["intervalos"], estado["deteccoes"], estado["destaques"] = [], [], [], []
    estado["imagem_marcada"] = None
    imagem_destaque.configure(image=imagem_vazia_destaque, text="Os destaques aparecem\naqui após a análise")
    for rotulo in (rotulo_destaque_numero, rotulo_destaque_titulo, rotulo_destaque_confianca, rotulo_destaque_detalhe):
        rotulo.configure(text="")
    for botao in (botao_anterior, botao_proximo, botao_ver_no_video, botao_exportar):
        botao.configure(state="disabled")
    limpar_lista("A lista aparece aqui após a análise")
    barra_progresso.set(0)


def carregar_video(caminho):
    info = informacoes_video(caminho)
    if info is None:
        mudar_status("Não foi possível abrir este vídeo.", COR_CORROSAO)
        return False

    estado["tipo"] = "video"
    rotulo_info_arquivo.configure(text=f'Vídeo · {info["duracao_s"]:.1f} s · {info["fps"]:.0f} FPS · {info["largura"]}x{info["altura"]}')
    rotulo_titulo_lista.configure(text="Trechos com corrosão")
    mostrar_controles_de_video(True)
    controles_do_player(True)
    abrir_no_player(caminho) # mostra o vídeo original até a análise
    return True


def carregar_imagem(caminho):
    imagem = abrir(caminho)
    if imagem is None:
        mudar_status("Não foi possível abrir esta imagem.", COR_CORROSAO)
        return False

    # foto de celular é muito grande: reduzimos para no máximo 1280 pixels no lado maior
    # (as caixas e o texto ficam visíveis; o YOLO já reduz para 640 por dentro)
    altura, largura = imagem.shape[:2]
    if max(altura, largura) > 1280:
        escala = 1280 / max(altura, largura)
        imagem = cv2.resize(imagem, None, fx=escala, fy=escala)

    estado["tipo"] = "imagem"
    estado["imagem"] = imagem
    rotulo_info_arquivo.configure(text=f"Imagem · {largura}x{altura}")
    rotulo_titulo_lista.configure(text="Detecções na imagem")
    parar()
    fechar_player()
    mostrar_controles_de_video(False)
    mostrar_imagem(tela, imagem, LARGURA_PLAYER, ALTURA_PLAYER)
    return True


def carregar_arquivo_escolhido(caminho):
    caminho = Path(caminho)
    extensao = caminho.suffix.lower()

    limpar_resultados()
    if extensao in EXTENSOES_VIDEO:
        carregou = carregar_video(caminho)
    elif extensao in EXTENSOES_IMAGEM:
        carregou = carregar_imagem(caminho)
    else:
        mudar_status("Formato não suportado. Escolha um vídeo ou uma imagem.", COR_CORROSAO)
        carregou = False

    if carregou:
        estado["caminho"] = caminho
        rotulo_nome_arquivo.configure(text=caminho.name)
        botao_analisar.configure(state="normal" if modelo is not None else "disabled")
        mudar_status("Arquivo carregado. Clique em Analisar.")


def escolher_arquivo():
    tipos = [("Vídeos e imagens", "*.mp4 *.avi *.mov *.mkv *.jpg *.jpeg *.png *.bmp *.webp"),
             ("Todos os arquivos", "*.*")]
    caminho = filedialog.askopenfilename(title="Escolha um vídeo ou uma imagem", filetypes=tipos)
    if caminho: # vazio quando o usuário cancela
        carregar_arquivo_escolhido(caminho)


def ao_mudar_limiar(valor):
    rotulo_limiar.configure(text=f"{valor:.2f}")


# ---------- analisar ----------
def atualizar_progresso(numero_quadro, total_quadros):
    barra_progresso.set(numero_quadro / total_quadros)
    mudar_status(f"Analisando quadro {numero_quadro} de {total_quadros}...")
    janela.update() # redesenha a janela durante a análise (senão ela "congela")


def travar_controles(travar):
    estado_widget = "disabled" if travar else "normal"
    for widget in (botao_escolher, botao_analisar, slider_limiar):
        widget.configure(state=estado_widget)
    controles_do_player(not travar and estado["tipo"] == "video")


def analisar_video_escolhido(confianca):
    parar()
    fechar_player() # libera o arquivo (o vídeo marcado pode ser regravado)

    caminho_video = estado["caminho"]
    registros = analisar_video(caminho_video, modelo, PASTA_SAIDA, confianca=confianca,
                               ao_progredir=atualizar_progresso)
    caminho_marcado = PASTA_SAIDA / f"{caminho_video.stem}_marcado.mp4"

    estado["registros"] = registros
    estado["intervalos"] = agrupar_intervalos(registros)
    estado["destaques"] = destaques_do_video(caminho_marcado, registros)

    abrir_no_player(caminho_marcado)
    if len(estado["intervalos"]) == 0:
        limpar_lista("Nenhum trecho com corrosão")
    else:
        preencher_lista_trechos(estado["intervalos"])

    quadros_com_corrosao = 0
    for registro in registros:
        if registro["qtd_deteccoes"] > 0:
            quadros_com_corrosao += 1
    return (f"corrosão em {quadros_com_corrosao} de {len(registros)} quadros, "
            f"em {len(estado['intervalos'])} trecho(s).")


def analisar_imagem_escolhida(confianca):
    imagem_marcada, deteccoes = detectar_na_imagem(estado["imagem"], modelo, confianca=confianca)

    estado["imagem_marcada"] = imagem_marcada
    estado["deteccoes"] = deteccoes
    estado["destaques"] = destaques_da_imagem(imagem_marcada, deteccoes)

    mostrar_imagem(tela, imagem_marcada, LARGURA_PLAYER, ALTURA_PLAYER)
    if len(deteccoes) == 0:
        limpar_lista("Nenhuma detecção")
    else:
        preencher_lista_deteccoes(deteccoes)
    return f"{len(deteccoes)} região(ões) com corrosão."


def analisar():
    limpar_resultados()
    travar_controles(True)
    mudar_status("Analisando (a primeira análise demora alguns segundos)...")
    janela.update()

    confianca = round(slider_limiar.get(), 2)
    if estado["tipo"] == "video":
        resumo = analisar_video_escolhido(confianca)
    else:
        resumo = analisar_imagem_escolhida(confianca)

    travar_controles(False)
    barra_progresso.set(1)
    mostrar_destaque(0)

    if len(estado["destaques"]) == 0:
        mudar_status(f"Análise concluída (limiar {confianca:.2f}): nenhuma corrosão detectada.")
    else:
        mudar_status(f"Análise concluída (limiar {confianca:.2f}): {resumo}", COR_CORROSAO)
    botao_exportar.configure(state="normal")


# ---------- exportar ----------
def salvar_imagem(imagem, caminho):
    # imencode + tofile funciona com acentos no caminho
    sucesso, buffer = cv2.imencode(".jpg", imagem)
    if sucesso:
        buffer.tofile(str(caminho))


def salvar_resultados(caminho_csv):
    caminho_csv = Path(caminho_csv)

    if estado["tipo"] == "video":
        linhas = []
        for i, intervalo in enumerate(estado["intervalos"], start=1):
            linhas.append({"trecho": i, "inicio": formatar_tempo(intervalo["inicio_s"]),
                           "fim": formatar_tempo(intervalo["fim_s"]), "maior_confianca": intervalo["maior_confianca"]})
        salvar_csv(linhas, caminho_csv, ["trecho", "inicio", "fim", "maior_confianca"])
    else:
        linhas = []
        for i, deteccao in enumerate(estado["deteccoes"], start=1):
            x1, y1, x2, y2 = deteccao["caixa"]
            linhas.append({"deteccao": i, "classe": deteccao["classe"], "confianca": deteccao["confianca"],
                           "x1": x1, "y1": y1, "x2": x2, "y2": y2})
        salvar_csv(linhas, caminho_csv, ["deteccao", "classe", "confianca", "x1", "y1", "x2", "y2"])
        salvar_imagem(estado["imagem_marcada"], caminho_csv.with_name(f"{caminho_csv.stem}_marcada.jpg"))

    # as imagens do carrossel ficam ao lado do CSV
    for i, destaque in enumerate(estado["destaques"], start=1):
        salvar_imagem(destaque["imagem"], caminho_csv.with_name(f"{caminho_csv.stem}_destaque_{i}.jpg"))

    texto = f"Resultados salvos em: {caminho_csv.parent}"
    if estado["tipo"] == "video":
        texto += "\n(o vídeo marcado fica em: resultado/app)"
    mudar_status(texto)


def exportar():
    sufixo = "trechos" if estado["tipo"] == "video" else "deteccoes"
    caminho_csv = filedialog.asksaveasfilename(title="Salvar resultados", defaultextension=".csv",
                                               initialfile=f'{estado["caminho"].stem}_{sufixo}.csv',
                                               filetypes=[("Planilha CSV", "*.csv")])
    if caminho_csv:
        salvar_resultados(caminho_csv)


def fechar():
    parar()
    fechar_player()
    janela.destroy()


# liga cada botão à sua função
botao_escolher.configure(command=escolher_arquivo)
botao_analisar.configure(command=analisar)
botao_exportar.configure(command=exportar)
botao_play.configure(command=tocar_ou_pausar)
slider_tempo.configure(command=ao_mover_tempo)
slider_limiar.configure(command=ao_mudar_limiar)
botao_anterior.configure(command=destaque_anterior)
botao_proximo.configure(command=proximo_destaque)
botao_ver_no_video.configure(command=ver_destaque_no_video)
janela.protocol("WM_DELETE_WINDOW", fechar) # ao clicar no X da janela

controles_do_player(False) # sem vídeo, o player começa desligado
if modelo is None:
    mudar_status(f"Modelo não encontrado em: {CAMINHO_MODELO}", COR_CORROSAO)


# =========================================================
# 8. Abre a janela e fica esperando os cliques do usuário
# =========================================================
if __name__ == "__main__":
    janela.mainloop()
