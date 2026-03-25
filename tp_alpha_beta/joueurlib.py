import interfacelib
import numpy as np
import time


class Joueur:
	def __init__(self, partie, couleur, opts={}):
		self.couleur = couleur
		self.couleurval = interfacelib.couleur_to_couleurval(couleur)
		self.jeu = partie
		self.opts = opts

	def demande_coup(self):
		pass


class Humain(Joueur):

	def demande_coup(self):
		pass



class IA(Joueur):

	def __init__(self, partie, couleur, opts={}):
		super().__init__(partie,couleur,opts)
		self.temps_exe = 0
		self.nb_appels_jouer = 0
		


class Random(IA):
	
	def demande_coup(self):
		#pass  #A remplacer par ce qui va bien
		coups_valides = self.jeu.plateau.liste_coups_valides(self.couleurval)
		if coups_valides == [[]] :
			return []
		
		i = np.random.randint(0, len(coups_valides))
		return coups_valides[i]


class Minmax(IA):
	def evaluation_position(self, plateau):
		taille = plateau.taille
		mes_pions = 0
		pions_adversaire = 0
		bonus_coins = 0

		coins = [(0,0), (0,taille-1), (taille-1, 0), (taille-1, taille-1)]

		for i in range(taille) :
			for j in range(taille) :
				if plateau.tableau_cases[i][j] == self.couleurval:
					mes_pions += 1
					if (i, j) in coins :
						bonus_coins += 10

				if plateau.tableau_cases[i][j] == -self.couleurval:
					pions_adversaire += 1
					if(i, j) in coins :
						bonus_coins -= 10

		score = (mes_pions - pions_adversaire) + bonus_coins
		return score
	
	def minmax(self, plateau, profondeur, j) :
		self.nb_appels_jouer += 1 #question 5
		if profondeur == 0 :
			return (self.evaluation_position(plateau), None)

		if j == 1 :
			couleur = self.couleurval
		else :
			couleur = -self.couleurval

		coups_valides = plateau.liste_coups_valides(couleur)

		if coups_valides == [[]] :
			val, _ = self.minmax(plateau, profondeur - 1, -j)
			return (val, [])

		if j == 1 :
			meilleure_val = float('-inf')
			meilleur_coup = None
			for coup in coups_valides:
				plateau_copie = plateau.copie()
				plateau_copie.jouer(coup, couleur)
				val, _ = self.minmax(plateau_copie, profondeur-1, -j)
				if val > meilleure_val:
					meilleure_val = val
					meilleur_coup = coup
			return (meilleure_val, meilleur_coup)
		else:
			meilleure_val = float('inf')
			meilleur_coup = None
			for coup in coups_valides:
				plateau_copie = plateau.copie()
				plateau_copie.jouer(coup, couleur)
				val, _ = self.minmax(plateau_copie, profondeur-1, -j)
				if val < meilleure_val:
					meilleure_val = val
					meilleur_coup = coup
			return (meilleure_val, meilleur_coup)


				 
	def demande_coup(self):
		self.nb_appels_jouer = 0 #question 5
		debut = time.time() #question 6 : compteur de temps
		profondeur = self.opts.get("profondeur", 5)
		_, coup = self.minmax(self.jeu.plateau, profondeur, 1)

		fin = time.time()
		self.temps_exe = fin - debut
		return coup if coup is not None else []


class AlphaBeta(IA):

	def evaluation_position(self, plateau):
		taille = plateau.taille
		score = 0
		coins = [(0,0), (0,taille-1), (taille-1,0), (taille-1,taille-1)]

		for i in range(taille):
			for j in range(taille):
				if plateau.tableau_cases[i][j] == self.couleurval:
					score += 1
					if (i, j) in coins:
						score += 10
				elif plateau.tableau_cases[i][j] == -self.couleurval:
					score -= 1
					if (i, j) in coins:
						score -= 10
		return score


	def alphabeta(self, plateau, profondeur, alpha, beta, j):
		self.nb_appels_jouer += 1

		if profondeur == 0:
			return self.evaluation_position(plateau), None

		couleur = self.couleurval if j == 1 else -self.couleurval
		coups_valides = plateau.liste_coups_valides(couleur)

		if coups_valides == [[]]:
			val, _ = self.alphabeta(plateau, profondeur-1, alpha, beta, -j)
			return val, []

		meilleur_coup = None

		if j == 1:  # MAX
			val = float('-inf')
			for coup in coups_valides:
				p = plateau.copie()
				p.jouer(coup, couleur)
				score, _ = self.alphabeta(p, profondeur-1, alpha, beta, -j)

				if score > val:
					val = score
					meilleur_coup = coup

				alpha = max(alpha, val)
				if beta <= alpha:
					break

			return val, meilleur_coup

		else:  # MIN
			val = float('inf')
			for coup in coups_valides:
				p = plateau.copie()
				p.jouer(coup, couleur)
				score, _ = self.alphabeta(p, profondeur-1, alpha, beta, -j)

				if score < val:
					val = score
					meilleur_coup = coup

				beta = min(beta, val)
				if beta <= alpha:
					break

			return val, meilleur_coup


	def demande_coup(self):
		self.nb_appels_jouer = 0
		debut = time.time()
		profondeur = self.opts.get("profondeur", 5)

		_, coup = self.alphabeta(
			self.jeu.plateau,
			profondeur,
			float('-inf'),
			float('inf'),
			1
		)

		self.temps_exe = time.time() - debut
		return coup if coup is not None else []
