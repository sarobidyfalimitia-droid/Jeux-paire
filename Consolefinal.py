import random
import os
import time

class MemoryConsole:
    def __init__(self, lignes=5, colonnes=6):
        self.lignes = lignes
        self.colonnes = colonnes
        self.nb_cartes = lignes * colonnes
        self.reset_jeu()

    def reset_jeu(self):
        valeurs = list(range(self.nb_cartes // 2)) * 2
        random.shuffle(valeurs)
        self.plateau = [valeurs[i:i+self.colonnes] for i in range(0, self.nb_cartes, self.colonnes)]
        self.etat_cartes = [[False] * self.colonnes for _ in range(self.lignes)]
        self.scores = [0, 0]
        self.joueur_actuel = 0
        self.nb_trouvees = 0

    def afficher_plateau(self, montrer=None):
        """Affiche le plateau en console"""
        print("\n   " + " ".join([f"{c:2}" for c in range(self.colonnes)]))
        print("   " + "--" * self.colonnes)
        for l in range(self.lignes):
            ligne_aff = []
            for c in range(self.colonnes):
                if self.etat_cartes[l][c]:
                    ligne_aff.append(f"{self.plateau[l][c]:2}")
                elif montrer and (l, c) in montrer:
                    ligne_aff.append(f"{self.plateau[l][c]:2}")
                else:
                    ligne_aff.append("##")
            print(f"{l:2}| " + " ".join(ligne_aff))
        print()

    def demander_coup(self):
        """Demande à l’utilisateur de choisir une carte"""
        while True:
            try:
                choix = input("Choisissez ligne,colonne : ")
                l, c = map(int, choix.split(","))
                if 0 <= l < self.lignes and 0 <= c < self.colonnes and not self.etat_cartes[l][c]:
                    return l, c
                else:
                    print("❌ Choix invalide, recommencez.")
            except:
                print("❌ Format invalide. Utilisez ligne,colonne (ex: 2,3).")

    def tour(self):
        print(f"\n➡️  Tour du Joueur {self.joueur_actuel + 1}")
        self.afficher_plateau()

        # Premier choix
        l1, c1 = self.demander_coup()
        self.afficher_plateau(montrer=[(l1, c1)])

        # Deuxième choix
        l2, c2 = self.demander_coup()
        while (l2, c2) == (l1, c1):
            print("❌ Vous devez choisir une autre carte.")
            l2, c2 = self.demander_coup()

        self.afficher_plateau(montrer=[(l1, c1), (l2, c2)])
        time.sleep(1)

        # Vérification
        if self.plateau[l1][c1] == self.plateau[l2][c2]:
            print("🎉 Paire trouvée !")
            self.etat_cartes[l1][c1] = True
            self.etat_cartes[l2][c2] = True
            self.scores[self.joueur_actuel] += 1
            self.nb_trouvees += 2
        else:
            print("❌ Pas de paire.")
            self.joueur_actuel = (self.joueur_actuel + 1) % 2

        print(f"Scores: Joueur1={self.scores[0]} | Joueur2={self.scores[1]}")

    def partie(self):
        print("===== MEMORY GAME (console) =====")
        while self.nb_trouvees < self.nb_cartes:
            self.tour()

        print("\n🎮 Fin de la partie !")
        if self.scores[0] > self.scores[1]:
            print("🏆 Joueur 1 gagne !")
        elif self.scores[1] > self.scores[0]:
            print("🏆 Joueur 2 gagne !")
        else:
            print("🤝 Match nul !")
        print(f"Score final: {self.scores[0]} - {self.scores[1]}")

if __name__ == "__main__":
    jeu = MemoryConsole()
    jeu.partie()