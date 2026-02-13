import random
import os

def limpar_terminal():
    os.system('cls' if os.name == 'nt' else 'clear')

class Card:
    NOMES = ("", "", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A", "Coringa")

    def __init__(self, naipe, valor):
        self.naipe = naipe 
        self.valor = valor
        self.nome = self.NOMES[valor]
        self.historico_monstro = 15 

    def __repr__(self):
        icones = {"Espadas": "♠", "Paus": "♣", "Copas": "♥", "Ouros": "♦", "Especial": "★"}
        return f"[{self.nome}{icones.get(self.naipe, '')}]"

class Player:
    def __init__(self):
        self.hp = 20
        self.arma = None
        self.mochila = None
        self.tomou_pocao_no_turno = False

    def status(self):
        arma_desc = f"{self.arma} (Limite: {self.arma.historico_monstro})" if self.arma else "Punhos (Dano Total)"
        
        # Exibe o limite se o item na mochila for uma arma
        if self.mochila and self.mochila.naipe == "Ouros":
            mochila_desc = f"{self.mochila} (Limite: {self.mochila.historico_monstro})"
        else:
            mochila_desc = self.mochila if self.mochila else "Vazia"
        
        print("\n" + "═"*50)
        print(f" ❤️  VIDA: {self.hp}/20 | ⚔️  ARMA: {arma_desc}")
        print(f" 🎒 MOCHILA: {mochila_desc}")
        print("═"*50)

class Game:
    def __init__(self):
        self.player = Player()
        self.dungeon = self._setup_deck()
        self.sala = []
        self.fugiu_na_ultima = False
        self.cartas_enfrentadas_na_sala = 0

    def _setup_deck(self):
        deck = []
        naipes = ["Espadas", "Paus", "Copas", "Ouros"]
        for n in naipes:
            for v in range(2, 15):
                # Regra oficial: remove figuras e ases vermelhos [cite: 5, 6]
                if n in ["Copas", "Ouros"] and (v >= 11 or v == 14): continue 
                deck.append(Card(n, v))
        deck.extend([Card("Especial", 15), Card("Especial", 15)])
        random.shuffle(deck)
        return deck

    def nova_sala(self, fugindo=False):
        if fugindo:
            self.dungeon.extend(self.sala)
            self.sala = []
            self.fugiu_na_ultima = True
        else:
            self.fugiu_na_ultima = False
            
        self.player.tomou_pocao_no_turno = False
        self.cartas_enfrentadas_na_sala = 0
        while len(self.sala) < 4 and self.dungeon:
            self.sala.append(self.dungeon.pop(0))

    def gerenciar_substituicao(self, nova_carta):
        """Lógica unificada para troca de slots quando a mochila está cheia"""
        limpar_terminal()
        print(f"\n⚠️  MOCHILA CHEIA!")
        print(f"Você está tentando guardar: {nova_carta}")
        print(f"Sua Mochila contém: {self.player.mochila}")
        if self.player.arma:
            print(f"Sua Arma equipada: {self.player.arma} (Limite: {self.player.arma.historico_monstro})")
        
        print("\nO que deseja fazer?")
        print(f"1 - Descartar a nova carta {nova_carta}")
        print(f"2 - Substituir o item da MOCHILA ({self.player.mochila})")
        if nova_carta.naipe == "Ouros" and self.player.arma:
            print(f"3 - Equipar e mover arma atual ({self.player.arma}) para a MOCHILA (descarta o que estava nela)")
        
        escolha = input(">> ")
        if escolha == '2':
            self.player.mochila = nova_carta
            print(f"✅ {nova_carta} guardada na mochila.")
        elif escolha == '3' and nova_carta.naipe == "Ouros":
            self.player.mochila = self.player.arma
            self.player.arma = nova_carta
            print(f"✅ Arma equipada e antiga movida para a mochila.")
        else:
            print(f"🗑️  {nova_carta} foi descartada.")

    def aplicar_efeito_arma(self, nova_arma):
        if not self.player.arma:
            self.player.arma = nova_arma
            print(f"⚔️  Você equipou: {nova_arma}!")
        elif not self.player.mochila:
            self.player.mochila = self.player.arma
            self.player.arma = nova_arma
            print(f"🔄 Arma antiga {self.player.mochila} movida para a mochila. {nova_arma} equipada.")
        else:
            self.gerenciar_substituicao(nova_arma)

    def aplicar_efeito_pocao(self, pocao):
        # Regra: Apenas uma poção por turno [cite: 15, 16]
        if not self.player.tomou_pocao_no_turno:
            self.player.hp = min(20, self.player.hp + pocao.valor)
            self.player.tomou_pocao_no_turno = True
            print(f"✨ Curou {pocao.valor} HP!")
        else:
            print("🤢 Overdose! Você já usou uma poção nesta sala. Efeito nulo.")

    def combate(self, monstro):
        # Regra de restrição da arma 
        usa_arma = self.player.arma and monstro.valor <= self.player.arma.historico_monstro
        
        if usa_arma:
            dano = max(0, monstro.valor - self.player.arma.valor)
            self.player.arma.historico_monstro = monstro.valor
            print(f"🛡️  Com {self.player.arma}, você recebeu {dano} de dano.")
        else:
            dano = monstro.valor
            print(f"👊 Luta desarmada! Dano total de {dano}.")
        
        self.player.hp -= dano

    def processar_escolha(self, idx):
        carta = self.sala.pop(idx)
        self.cartas_enfrentadas_na_sala += 1
        
        if carta.naipe == "Especial":
            meio = len(self.dungeon) // 2
            self.dungeon = self.dungeon[meio:] + self.dungeon[:meio]
            print("🌀 PASSAGEM SECRETA! Deck cortado.")
        elif carta.naipe in ["Espadas", "Paus"]:
            self.combate(carta)
        elif carta.naipe in ["Copas", "Ouros"]:
            while True: # Loop para repetir a escolha e não descartar sem querer
                limpar_terminal()
                self.player.status()
                print(f"Você encontrou: {carta}")
                msg = "(u) Usar agora" if carta.naipe == "Copas" else "(e) Equipar agora"
                escolha = input(f"{msg}, (g) Guardar na mochila ou (d) Descartar? ").lower()
                
                if escolha == 'u' and carta.naipe == "Copas":
                    self.aplicar_efeito_pocao(carta)
                    break
                elif escolha == 'e' and carta.naipe == "Ouros":
                    self.aplicar_efeito_arma(carta)
                    break
                elif escolha == 'g':
                    if not self.player.mochila:
                        self.player.mochila = carta
                        print(f"🎒 {carta} guardada.")
                    else:
                        self.gerenciar_substituicao(carta)
                    break
                elif escolha == 'd':
                    print(f"🗑️  {carta} descartada.")
                    break
        
        input("\nPressione Enter para continuar...")

    def exibir_intro(self):
        limpar_terminal()
        print("""
        ╔═══════════════════════════════════════════╗
        ║          BEM-VINDO AO SCOUNDREL           ║
        ╚═══════════════════════════════════════════╝
        
        REGRAS ESSENCIAIS:
        - ♠/♣ (Monstros): Causam dano. Use armas para reduzir!
        - ♦ (Armas): Equipar uma arma move a antiga para a mochila.
        - ♥ (Poções): Curam até 20 de vida.
        
        ⚠️ ATENÇÃO: Você só pode usar UMA poção por sala!
        
        Sorte na masmorra, querido Gabriel Lemos!
        """)
        input("Pressione ENTER para entrar...")

    def rodar(self):
        self.exibir_intro()
        while self.player.hp > 0 and (self.dungeon or self.sala):
            if self.cartas_enfrentadas_na_sala >= 3 or not self.sala:
                self.nova_sala()
            
            limpar_terminal()
            self.player.status()
            print(f" SALA ATUAL: {self.sala}")
            print(f" [ Baralho: {len(self.dungeon)} cartas ]")
            
            fuga_txt = "(f) Fugir" if not self.fugiu_na_ultima else "[Fuga Bloqueada]"
            print(f"\n AÇÕES: (1-{len(self.sala)}) Carta | (i) Mochila | {fuga_txt}")
            
            cmd = input("\n>> ").lower()
            if cmd == 'i' and self.player.mochila:
                item = self.player.mochila
                if input(f"Deseja usar {item}? (s/n): ").lower() == 's':
                    self.player.mochila = None
                    if item.naipe == "Copas": self.aplicar_efeito_pocao(item)
                    else: self.aplicar_efeito_arma(item)
            elif cmd == 'f' and not self.fugiu_na_ultima:
                self.nova_sala(fugindo=True)
            elif cmd.isdigit() and 0 < int(cmd) <= len(self.sala):
                self.processar_escolha(int(cmd)-1)
        self.final_game()

    def final_game(self):
        limpar_terminal()
        if self.player.hp <= 0:
            monstros_vivos = [c.valor for c in self.dungeon if c.naipe in ["Espadas", "Paus"]]
            score = -sum(monstros_vivos)
            print(" 💀" + "═"*39 + "💀")
            print(" ║              VOCÊ SUCUMBIU               ║")
            print(f"   PONTUAÇÃO FINAL: {score}")
        else:
            score = self.player.hp
            print(" ✨" + "═"*39 + "✨")
            print(" ║           VITÓRIA NA MASMORRA!           ║")
            print(f"   PONTUAÇÃO FINAL: {score}")
        input("\n Pressione ENTER para sair...")

if __name__ == "__main__":
    Game().rodar()