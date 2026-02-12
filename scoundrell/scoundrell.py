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
        # Limpeza visual: remove o 'None' da exibição
        arma_desc = f"{self.arma} (Limite: {self.arma.historico_monstro})" if self.arma else "Punhos (Dano Total)"
        mochila_desc = self.mochila if self.mochila else "Vazia"
        
        print("\n" + "═"*45)
        print(f" ❤️  VIDA: {self.hp}/20 | ⚔️  ARMA: {arma_desc}")
        print(f" 🎒 MOCHILA: {mochila_desc}")
        print("═"*45)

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
                # [cite_start]Regra oficial: remove figuras e ases vermelhos [cite: 5, 6]
                if n in ["Copas", "Ouros"] and (v >= 11 or v == 14): continue 
                deck.append(Card(n, v))
        # Regra Caseira: Coringas como passagens secretas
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

    def aplicar_efeito_arma(self, nova_arma):
        if self.player.arma:
            if not self.player.mochila:
                self.player.mochila = self.player.arma
                print(f"🔄 Sua arma antiga {self.player.arma} foi movida para a mochila.")
            else:
                print(f"\n⚠️ MOCHILA CHEIA! Ela já contém: {self.player.mochila}")
                print(f"Você está equipando: {nova_arma}")
                print("O que deseja DESCARTAR?")
                print("1 - A arma que estava equipada agora")
                print("2 - O item que já estava na mochila")
                desc = input(">> ")
                if desc == '2':
                    self.player.mochila = self.player.arma
                    print("🗑️ Item da mochila descartado para guardar a arma anterior.")
                else:
                    print("🗑️ Arma antiga descartada.")
        
        self.player.arma = nova_arma
        print(f"⚔️  Você equipou: {nova_arma}!")

    def aplicar_efeito_pocao(self, pocao):
        # [cite_start]Regra: Apenas uma poção por turno [cite: 15, 16]
        if not self.player.tomou_pocao_no_turno:
            self.player.hp = min(20, self.player.hp + pocao.valor)
            self.player.tomou_pocao_no_turno = True
            print(f"✨ Curou {pocao.valor} HP!")
        else:
            print("🤢 Overdose! Você já usou uma poção nesta sala. Efeito nulo.")

    def combate(self, monstro):
        # [cite_start]Regra de restrição da arma [cite: 50]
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
            if carta.naipe == "Copas":
                escolha = input(f"Encontrou {carta}. (u) Beber agora ou (g) Guardar na mochila? ").lower()
                if escolha == 'g':
                    if self.player.mochila:
                        print(f"⚠️ Mochila ocupada por {self.player.mochila}. Descartar item da mochila para guardar a poção? (s/n)")
                        if input(">> ").lower() == 's':
                            self.player.mochila = carta
                            print("🎒 Poção guardada.")
                    else:
                        self.player.mochila = carta
                        print("🎒 Poção guardada.")
                else:
                    self.aplicar_efeito_pocao(carta)
            else:
                self.aplicar_efeito_arma(carta)
        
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
        Se usar duas, a segunda será descartada sem efeito.
        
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
                if input(f"Usar {item}? (s/n): ").lower() == 's':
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
            # Score: find remaining monsters and subtract values 
            monstros_vivos = [c.valor for c in self.dungeon if c.naipe in ["Espadas", "Paus"]]
            score = -sum(monstros_vivos)
            print(" 💀" + "═"*39 + "💀")
            print(" ║              VOCÊ SUCUMBIU               ║")
            print(f"   PONTUAÇÃO FINAL: {score}")
        else:
            # Score: positive life 
            score = self.player.hp
            print(" ✨" + "═"*39 + "✨")
            print(" ║           VITÓRIA NA MASMORRA!           ║")
            print(f"   PONTUAÇÃO FINAL: {score}")
        input("\n Pressione ENTER para sair...")

if __name__ == "__main__":
    Game().rodar()