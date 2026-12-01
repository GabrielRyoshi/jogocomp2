import random
import pygame

# ---------- Configuração ----------
LARGURA, ALTURA = 800, 450
FPS = 60

BRANCO = (240, 240, 240)
PRETO = (20, 20, 25)
VERDE = (70, 200, 90)
VERMELHO = (210, 70, 70)
AZUL = (70, 120, 220)
CINZA = (60, 60, 70)

# Estados do jogo (a "máquina de estados" do turno)
TURNO_JOGADOR = "turno_jogador"
TURNO_INIMIGO = "turno_inimigo"
FIM_DE_JOGO = "fim_de_jogo"


class Lutador:
    def __init__(self, nome, vida, ataque, cor, x, y):
        self.nome = nome
        self.vida_max = vida
        self.vida = vida
        self.ataque = ataque
        self.cor = cor
        self.defendendo = False
        self.rect = pygame.Rect(x, y, 100, 140)

    def esta_vivo(self):
        return self.vida > 0

    def receber_dano(self, dano):
        if self.defendendo:
            dano //= 2  # defender reduz o dano pela metade
            self.defendendo = False  # a defesa dura só 1 ataque
        self.vida = max(0, self.vida - dano)
        return dano

    def calcular_dano(self):
        return self.ataque + random.randint(-2, 3)

    def desenhar(self, tela, fonte):
        pygame.draw.rect(tela, self.cor, self.rect)
        if self.defendendo:
            pygame.draw.rect(tela, AZUL, self.rect.inflate(12, 12), 4)
        # barra de vida
        barra = pygame.Rect(self.rect.x, self.rect.y - 20, self.rect.width, 12)
        pygame.draw.rect(tela, CINZA, barra)
        preenchida = barra.copy()
        preenchida.width = int(barra.width * self.vida / self.vida_max)
        pygame.draw.rect(tela, VERDE, preenchida)
        nome = fonte.render(f"{self.nome}  {self.vida}/{self.vida_max}", True, BRANCO)
        tela.blit(nome, (self.rect.x, self.rect.y - 44))


class Botao:
    def __init__(self, texto, x, y, w=140, h=44):
        self.texto = texto
        self.rect = pygame.Rect(x, y, w, h)

    def desenhar(self, tela, fonte, ativo):
        cor = AZUL if ativo else CINZA
        pygame.draw.rect(tela, cor, self.rect, border_radius=6)
        img = fonte.render(self.texto, True, BRANCO)
        tela.blit(img, img.get_rect(center=self.rect.center))

    def clicado(self, evento):
        return (
            evento.type == pygame.MOUSEBUTTONDOWN
            and evento.button == 1
            and self.rect.collidepoint(evento.pos)
        )


def novo_inimigo(numero):
    # Cada inimigo é um pouco mais forte que o anterior
    nomes = ["Slime", "Goblin", "Orc", "Esqueleto", "Dragão"]
    nome = nomes[min(numero, len(nomes) - 1)]
    return Lutador(nome, 30 + numero * 10, 6 + numero * 2, VERMELHO, 560, 170)


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Jogo de Turnos")
    relogio = pygame.time.Clock()
    fonte = pygame.font.SysFont(None, 28)
    fonte_grande = pygame.font.SysFont(None, 56)

    jogador = Lutador("Herói", 60, 10, VERDE, 140, 170)
    inimigos_derrotados = 0
    inimigo = novo_inimigo(inimigos_derrotados)

    btn_atacar = Botao("Atacar (A)", 150, 360)
    btn_defender = Botao("Defender (D)", 310, 360)

    estado = TURNO_JOGADOR
    mensagem = f"Um {inimigo.nome} apareceu!"
    timer_inimigo = 0  # ms de espera antes do inimigo agir

    rodando = True
    while rodando:
        dt = relogio.tick(FPS)  # milissegundos desde o último frame

        # ---------- 1. Eventos (entrada) ----------
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

            if estado == TURNO_JOGADOR:
                atacar = btn_atacar.clicado(evento) or (
                    evento.type == pygame.KEYDOWN and evento.key == pygame.K_a
                )
                defender = btn_defender.clicado(evento) or (
                    evento.type == pygame.KEYDOWN and evento.key == pygame.K_d
                )

                if atacar:
                    dano = inimigo.receber_dano(jogador.calcular_dano())
                    mensagem = f"Você causou {dano} de dano no {inimigo.nome}."
                    if inimigo.esta_vivo():
                        estado = TURNO_INIMIGO
                        timer_inimigo = 800
                    else:
                        inimigos_derrotados += 1
                        jogador.vida = min(jogador.vida_max, jogador.vida + 15)
                        inimigo = novo_inimigo(inimigos_derrotados)
                        mensagem = f"Inimigo derrotado! (+15 vida) Um {inimigo.nome} apareceu!"
                elif defender:
                    jogador.defendendo = True
                    mensagem = "Você se prepara para defender."
                    estado = TURNO_INIMIGO
                    timer_inimigo = 800

            elif estado == FIM_DE_JOGO:
                if evento.type == pygame.KEYDOWN and evento.key == pygame.K_r:
                    # reinicia
                    jogador = Lutador("Herói", 60, 10, VERDE, 140, 170)
                    inimigos_derrotados = 0
                    inimigo = novo_inimigo(0)
                    mensagem = f"Um {inimigo.nome} apareceu!"
                    estado = TURNO_JOGADOR

        # ---------- 2. Atualização (lógica) ----------
        if estado == TURNO_INIMIGO:
            timer_inimigo -= dt
            if timer_inimigo <= 0:
                dano = jogador.receber_dano(inimigo.calcular_dano())
                mensagem = f"{inimigo.nome} causou {dano} de dano em você."
                estado = TURNO_JOGADOR if jogador.esta_vivo() else FIM_DE_JOGO

        # ---------- 3. Desenho ----------
        tela.fill(PRETO)
        jogador.desenhar(tela, fonte)
        inimigo.desenhar(tela, fonte)

        tela.blit(fonte.render(mensagem, True, BRANCO), (40, 20))
        tela.blit(
            fonte.render(f"Derrotados: {inimigos_derrotados}", True, BRANCO),
            (620, 400),
        )

        btn_atacar.desenhar(tela, fonte, estado == TURNO_JOGADOR)
        btn_defender.desenhar(tela, fonte, estado == TURNO_JOGADOR)

        if estado == FIM_DE_JOGO:
            texto = fonte_grande.render("Você perdeu", True, VERMELHO)
            tela.blit(texto, texto.get_rect(center=(LARGURA // 2, 100)))
            dica = fonte.render("Pressione R para recomeçar", True, BRANCO)
            tela.blit(dica, dica.get_rect(center=(LARGURA // 2, 140)))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()