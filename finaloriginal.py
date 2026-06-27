from tkinter import *
from PIL import Image, ImageOps, ImageTk
import random
import os

TAILLE_CARTE = (150, 200)  # largeur, hauteur des cartes

class MemoryGame:
    def __init__(self, fenetre):
        self.fenetre = fenetre
        self.NB_LIGNES = 5
        self.NB_COLONNES = 6
        self.TEMPS_RETOUR_MS = 300
        
        self.couleurs_joueurs = ["#FF6B6B", "#4ECDC4"]
        self.bgbleumarine = "#000000"
        self.accent_color = "#E94560"
        self.text_color = "#FFFFFF"
        
        self.fenetre.configure(bg=self.bgbleumarine)
        self.fenetre.title("Memory Game Mobile")
        
        self.reset_jeu()
        self.charger_images()
        self.ecran_accueil()
    
    def reset_jeu(self):
        self.carte_1 = None
        self.carte_2 = None
        self.en_pause = False
        self.nb_cartes_trouvees = 0
        self.valeurs_plateau = []
        self.etat_cartes = []
        self.boutons_cartes = []
        self.scores = [0, 0]
        self.joueur_actuel = 0
    
    def charger_images(self):
        try:
            self.images_cartes = []
            # D'abord charger toutes les images de cartes pour déterminer leur taille
            for i in range(15):
                img_path = f"card_{i + 1}.jpg"
                if not os.path.exists(img_path):
                    raise FileNotFoundError(f"Image manquante : {img_path}")
                img = Image.open(img_path)
                img = ImageOps.contain(img, TAILLE_CARTE, Image.Resampling.LANCZOS)
                self.images_cartes.append(ImageTk.PhotoImage(img))
            
            # Maintenant charger l'image dos en utilisant la même taille que les cartes
            back_path = "back.jpg"
            if not os.path.exists(back_path):
                raise FileNotFoundError(f"Image manquante : {back_path}")
            
            # Ouvrir l'image back.jpg et la redimensionner à la même taille que les cartes
            img_dos = Image.open(back_path)
            img_dos = ImageOps.contain(img_dos, TAILLE_CARTE, Image.Resampling.LANCZOS)
            self.image_dos = ImageTk.PhotoImage(img_dos)
            
        except Exception as e:
            print(f"Erreur chargement images: {e}")
            # En cas d'erreur, quitter le jeu car les images sont essentielles
            self.fenetre.destroy()
            raise e

    
    def creer_plateau(self):
        valeurs = list(range(15)) * 2
        random.shuffle(valeurs)
        self.valeurs_plateau = valeurs
        self.etat_cartes = [[False] * self.NB_COLONNES for _ in range(self.NB_LIGNES)]
    
    def clic_carte(self, ligne, colonne):
        if self.en_pause or self.etat_cartes[ligne][colonne]:
            return
            
        bouton = self.boutons_cartes[ligne][colonne]
        index = ligne * self.NB_COLONNES + colonne
        valeur = self.valeurs_plateau[index]
        bouton.config(image=self.images_cartes[valeur])
        
        if self.carte_1 is None:
            self.carte_1 = (ligne, colonne, valeur, bouton)
        else:
            self.carte_2 = (ligne, colonne, valeur, bouton)
            self.en_pause = True
            self.fenetre.after(self.TEMPS_RETOUR_MS, self.verifier_paire)

    
    def changer_tour(self):
        self.joueur_actuel = (self.joueur_actuel + 1) % 2
        self.game_area.configure(bg=self.couleurs_joueurs[self.joueur_actuel])
        self.board_container.configure(bg=self.couleurs_joueurs[self.joueur_actuel])
        self.label_tour.config(text=f"Tour de Joueur {self.joueur_actuel + 1}")
    
    def mettre_a_jour_scores(self):
        self.label_j1.config(text=str(self.scores[0]))
        self.label_j2.config(text=str(self.scores[1]))
    
    def verifier_paire(self):
        if self.carte_1[2] == self.carte_2[2]:
            # Paire trouvée
            self.scores[self.joueur_actuel] += 1
            self.mettre_a_jour_scores()
            self.nb_cartes_trouvees += 2
            
            # Marquer les cartes comme trouvées
            l1, c1, _, _ = self.carte_1
            l2, c2, _, _ = self.carte_2
            self.etat_cartes[l1][c1] = True
            self.etat_cartes[l2][c2] = True
            
            # Vérifier si le jeu est terminé
            if self.nb_cartes_trouvees >= self.NB_LIGNES * self.NB_COLONNES:
                self.fin_jeu()
        else:
            # Paire incorrecte - retourner les cartes
            self.carte_1[3].config(image=self.image_dos)
            self.carte_2[3].config(image=self.image_dos)
            self.changer_tour()
        
        self.carte_1 = None
        self.carte_2 = None
        self.en_pause = False

    
    def fin_jeu(self):
        for widget in self.fenetre.winfo_children():
            widget.destroy()
            
        overlay = Frame(self.fenetre, bg="#000000")
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        if self.scores[0] > self.scores[1]:
            winner_text = "🎉 JOUEUR 1 GAGNE ! 🎉"
            winner_color = self.couleurs_joueurs[0]
        elif self.scores[1] > self.scores[0]:
            winner_text = "🎉 JOUEUR 2 GAGNE ! 🎉"
            winner_color = self.couleurs_joueurs[1]
        else:
            winner_text = "🤝 MATCH NUL ! 🤝"
            winner_color = "#FFFFFF"
        
        Label(overlay, text="PARTIE TERMINÉE",
              font=("Arial", 20, "bold"), fg="#FFFFFF", bg="#000000").pack(pady=20)
        Label(overlay, text=winner_text,
              font=("Arial", 20, "bold"), fg=winner_color, bg="#000000").pack(pady=20)
        score_text = f"Score: {self.scores[0]} - {self.scores[1]}"
        Label(overlay, text=score_text,
              font=("Arial", 20), fg="#FFFFFF", bg="#000000").pack(pady=20)
        
        frame_boutons_fin = Frame(overlay, bg="#000000")
        frame_boutons_fin.pack(pady=20)
        Button(frame_boutons_fin, text="REJOUER", command=lambda: [overlay.destroy(), self.lancer_jeu()],
               font=("Arial", 16, "bold"), bg="#33AA33", fg="#FFFFFF", padx=20, pady=10).pack(side=LEFT, padx=10)
        Button(frame_boutons_fin, text="MENU", command=lambda: [overlay.destroy(), self.ecran_accueil()],
               font=("Arial", 16, "bold"), bg=self.accent_color, fg="#FFFFFF", padx=20, pady=10).pack(side=LEFT, padx=10)
    
    def lancer_jeu(self):
        self.reset_jeu()
        for widget in self.fenetre.winfo_children():
            widget.destroy()
        self.creer_plateau()
        
        header = Frame(self.fenetre, bg=self.bgbleumarine, height=100)
        header.pack(fill=X)
        
        frame_j1 = Frame(header, bg=self.bgbleumarine)
        frame_j1.pack(side=LEFT, expand=True)
        Label(frame_j1, text="JOUEUR 1", font=("Arial", 14, "bold"),
              fg="#FFFFFF", bg=self.bgbleumarine).pack()
        self.label_j1 = Label(frame_j1, text="0", font=("Arial", 24, "bold"),
                              fg=self.couleurs_joueurs[0], bg="#FFFFFF", width=3)
        self.label_j1.pack(pady=5)
        
        frame_j2 = Frame(header, bg=self.bgbleumarine)
        frame_j2.pack(side=RIGHT, expand=True)
        Label(frame_j2, text="JOUEUR 2", font=("Arial", 14, "bold"), fg="#FFFFFF", bg=self.bgbleumarine).pack()
        self.label_j2 = Label(frame_j2, text="0", font=("Arial", 24, "bold"),
                              fg=self.couleurs_joueurs[1], bg="#FFFFFF", width=3)
        self.label_j2.pack(pady=5)
        
        self.label_tour = Label(self.fenetre, text="Tour de Joueur 1", font=("Arial", 18, "bold"), bg=self.bgbleumarine, fg="#FFFFFF")
        self.label_tour.pack(pady=10)
        
        self.game_area = Frame(self.fenetre, bg=self.couleurs_joueurs[0])
        self.game_area.pack(expand=True, fill=BOTH)
        
        self.board_container = Frame(self.game_area, bg=self.couleurs_joueurs[0])
        self.board_container.pack(expand=True, fill=BOTH, padx=20, pady=20)
        
        frame_plateau = Frame(self.board_container, bg=self.bgbleumarine)
        frame_plateau.pack(expand=True)
        
        self.boutons_cartes = []
        for l in range(self.NB_LIGNES):
            ligne_boutons = []
            for c in range(self.NB_COLONNES):
                btn = Button(frame_plateau, image=self.image_dos, command=lambda ll=l, cc=c: self.clic_carte(ll, cc))
                btn.grid(row=l, column=c, padx=5, pady=5)
                ligne_boutons.append(btn)
            self.boutons_cartes.append(ligne_boutons)
        
        frame_boutons_bas = Frame(self.fenetre, bg=self.bgbleumarine)
        frame_boutons_bas.pack(pady=30, padx=10)
        
        btn_recommencer = Button(frame_boutons_bas, text="RECOMMENCER", command=self.lancer_jeu, font=("Arial", 14, "bold"), bg="#33AA33", fg="#FFFFFF", padx=20, pady=5)
        btn_recommencer.pack(side=LEFT, padx=10)
        
        btn_menu = Button(frame_boutons_bas, text="MENU", command=self.ecran_accueil, font=("Arial", 14, "bold"), bg=self.accent_color, fg="#FFFFFF", padx=20, pady=5)
        btn_menu.pack(side=LEFT, padx=10)

    def ecran_accueil(self):
        for widget in self.fenetre.winfo_children():
            widget.destroy()
        container = Frame(self.fenetre, bg=self.bgbleumarine, padx=30, pady=1000)
        container.place(relx=0.5, rely=0.5, anchor=CENTER)
        
        img_incone = Image.open("jeux_logo.png")
        img_incone = img_incone.resize((800, 800))
        img_incone = ImageTk.PhotoImage(img_incone)
        Label(container, image=img_incone, bg=self.bgbleumarine).place(relx=0.5, rely=-0.9, anchor="n")
        self.img_incone = img_incone
        
        
        Label(container, text="MEMORY", font=("Arial", 36, "bold"), bg=self.bgbleumarine, fg="#FFFFFF").pack(pady=40)
        btn_play = Button(container, text="JOUER", command=self.lancer_jeu, font=("Arial", 20, "bold"), bg=self.accent_color, fg="#FFFFFF")
        btn_play.pack(pady=(0, 80))
        btn_quit = Button(container, text="QUITTER", command=self.fenetre.quit, font=("Arial", 16), bg="#666666", fg="#FFFFFF")
        btn_quit.pack(pady=(0, 20))


# Lancement du jeu
fenetre = Tk()
game = MemoryGame(fenetre)
fenetre.mainloop()