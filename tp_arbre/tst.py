import numpy as np
import random

class DataPoint:
    def __init__(self, x, y, cles):
        self.x = {}
        for i in range(len(cles)):
            self.x[cles[i]] = float(x[i])
        self.y = int(y)
        self.dim = len(self.x)
        
    def __repr__(self):
        return 'x: '+str(self.x)+', y: '+str(self.y)


def load_data(filelocation):
    with open(filelocation,'r') as f:
        data = []
        attributs = f.readline()[:-1].split(',')[:-1]
        for line in f:
            z = line.split(',')
            if z[-1] == '\n':
                z = z[:-1]
            x = z[:-1]
            y = int(z[-1])
            data.append(DataPoint(x,y,attributs))
    return data


# 1. Probabilité empirique
def proba_empirique(d):
    """Calcule la proportion d'éléments de chaque classe"""
    if len(d) == 0:
        return [0, 0]
    
    n = len(d)
    n_classe_0 = sum(1 for point in d if point.y == 0)
    n_classe_1 = n - n_classe_0
    
    return [n_classe_0 / n, n_classe_1 / n]


# 2. Question
def question_inf(x, a, s):
    """Renvoie vrai si x[a] < s, faux sinon"""
    return x[a] < s


# 3. Split
def split(d, a, s):
    """Partitionne d selon la question (a, s)"""
    d1 = []
    d2 = []
    
    for point in d:
        if question_inf(point.x, a, s):
            d1.append(point)
        else:
            d2.append(point)
    
    return d1, d2


# 4. Liste des séparations pour un attribut
def list_separ_attributs(d, a):
    """Renvoie la liste des questions pertinentes pour l'attribut a"""
    if len(d) == 0:
        return []
    
    # Récupérer toutes les valeurs de l'attribut a
    valeurs = [point.x[a] for point in d]
    
    # Enlever les doublons et trier
    valeurs_uniques = list(set(valeurs))
    valeurs_uniques.sort()
    
    # Créer les seuils (moyenne entre deux valeurs consécutives)
    questions = []
    for i in range(len(valeurs_uniques) - 1):
        s = (valeurs_uniques[i] + valeurs_uniques[i+1]) / 2
        questions.append((a, s))
    
    return questions


# 5. Liste de toutes les questions
def liste_questions(d):
    """Renvoie la liste de toutes les questions pertinentes"""
    if len(d) == 0:
        return []
    
    # Récupérer tous les attributs
    attributs = list(d[0].x.keys())
    
    questions = []
    for a in attributs:
        questions.extend(list_separ_attributs(d, a))
    
    return questions


# 6. Entropie
def entropie(d):
    """Calcule l'entropie d'une liste de DataPoint"""
    probas = proba_empirique(d)
    
    H = 0
    for p in probas:
        if p > 0:  # Convention: 0*log(0) = 0
            H -= p * np.log2(p)
    
    return H


# 7. Gain d'entropie
def gain_entropie(d, a, s):
    """Calcule le gain d'entropie apporté par la question (a, s)"""
    H_avant = entropie(d)
    
    d1, d2 = split(d, a, s)
    
    n = len(d)
    if n == 0:
        return 0
    
    r1 = len(d1) / n
    r2 = len(d2) / n
    
    gain = H_avant - r1 * entropie(d1) - r2 * entropie(d2)
    
    return gain


# 8. Meilleur split
def best_split(d):
    """Renvoie la meilleure question en terme de gain d'entropie"""
    questions = liste_questions(d)
    
    if len(questions) == 0:
        return None
    
    meilleur_gain = -np.inf
    meilleure_question = None
    
    for (a, s) in questions:
        gain = gain_entropie(d, a, s)
        if gain > meilleur_gain:
            meilleur_gain = gain
            meilleure_question = (a, s)
    
    return meilleure_question


class Noeud:
    def __init__(self, profondeur_max=np.inf, hauteur=0):
        self.question = None
        self.enfants = {}
        self.profondeur_max = profondeur_max
        self.proba = None
        self.hauteur = hauteur
        self.gain = 0

    # 9. Méthode grow
    def grow(self, d):
        """Fait grandir l'arbre récursivement"""
        self.proba = proba_empirique(d)
        
        H = entropie(d)
        
        # Conditions d'arrêt
        if H == 0 or self.hauteur >= self.profondeur_max:
            return
        
        meilleure_question = best_split(d)
        
        if meilleure_question is None:
            return
        
        a, s = meilleure_question
        d1, d2 = split(d, a, s)
        
        # Vérifier que les deux sous-ensembles sont non vides
        if len(d1) == 0 or len(d2) == 0:
            return
        
        # Enregistrer la question et le gain
        self.question = (a, s)
        self.gain = gain_entropie(d, a, s)
        
        # Créer les enfants
        self.enfants['gauche'] = Noeud(self.profondeur_max, self.hauteur + 1)
        self.enfants['droite'] = Noeud(self.profondeur_max, self.hauteur + 1)
        
        # Récursion
        self.enfants['gauche'].grow(d1)
        self.enfants['droite'].grow(d2)

    # 10. Méthode prediction
    def prediction(self, x):
        """Renvoie la probabilité prédite pour x"""
        # Si c'est une feuille
        if self.question is None:
            return self.proba[1]  # Probabilité de la classe 1
        
        # Sinon, descendre dans l'arbre
        a, s = self.question
        if question_inf(x, a, s):
            return self.enfants['gauche'].prediction(x)
        else:
            return self.enfants['droite'].prediction(x)

    # 14. Méthode élagage
    def elagage(self, alpha):
        """Élague l'arbre en retirant les nœuds avec gain < alpha"""
        # Si c'est une feuille, rien à faire
        if self.question is None:
            return
        
        # D'abord élaguer les enfants (de bas en haut)
        if 'gauche' in self.enfants:
            self.enfants['gauche'].elagage(alpha)
        if 'droite' in self.enfants:
            self.enfants['droite'].elagage(alpha)
        
        # Ensuite vérifier si ce nœud doit être élagué
        if self.gain < alpha:
            self.question = None
            self.enfants = {}


# 12. Fonction précision
def precision(noeud, d):
    """Calcule le pourcentage de DataPoint correctement prédits"""
    if len(d) == 0:
        return 0
    
    correct = 0
    for point in d:
        proba_pred = noeud.prediction(point.x)
        classe_pred = 1 if proba_pred >= 0.5 else 0
        if classe_pred == point.y:
            correct += 1
    
    return correct / len(d)


# 19. Fonction bootstrap
def bootstrap(d, n):
    """Tire n points de d avec remise"""
    return [random.choice(d) for _ in range(n)]


# 16. Méthode grow_partial pour Noeud
def grow_partial(self, d, k):
    """Fait grandir l'arbre avec seulement k attributs aléatoires"""
    self.proba = proba_empirique(d)
    
    H = entropie(d)
    
    if H == 0 or self.hauteur >= self.profondeur_max:
        return
    
    if len(d) == 0:
        return
    
    # Sélectionner k attributs au hasard
    tous_attributs = list(d[0].x.keys())
    k_reel = min(k, len(tous_attributs))
    attributs_selectionnes = random.sample(tous_attributs, k_reel)
    
    # Chercher le meilleur split parmi ces attributs
    meilleur_gain = -np.inf
    meilleure_question = None
    
    for a in attributs_selectionnes:
        questions_a = list_separ_attributs(d, a)
        for (a_q, s) in questions_a:
            gain = gain_entropie(d, a_q, s)
            if gain > meilleur_gain:
                meilleur_gain = gain
                meilleure_question = (a_q, s)
    
    if meilleure_question is None:
        return
    
    a, s = meilleure_question
    d1, d2 = split(d, a, s)
    
    if len(d1) == 0 or len(d2) == 0:
        return
    
    self.question = (a, s)
    self.gain = meilleur_gain
    
    self.enfants['gauche'] = Noeud(self.profondeur_max, self.hauteur + 1)
    self.enfants['droite'] = Noeud(self.profondeur_max, self.hauteur + 1)
    
    # Récursion avec k nouveaux attributs aléatoires
    self.enfants['gauche'].grow_partial(d1, k)
    self.enfants['droite'].grow_partial(d2, k)

Noeud.grow_partial = grow_partial


# 17-18-20. Classe ForetAleatoire
class ForetAleatoire:
    def __init__(self):
        self.arbres = []
    
    def prediction(self, x):
        """Renvoie la probabilité moyenne prédite par tous les arbres"""
        if len(self.arbres) == 0:
            return 0.5
        
        probas = [arbre.prediction(x) for arbre in self.arbres]
        return np.mean(probas)
    
    def grow(self, d, k, profondeur_max=np.inf):
        """Fait grandir k arbres avec bootstrap"""
        n = len(d)
        nb_attributs = d[0].dim if len(d) > 0 else 1
        k_attributs = int(np.sqrt(nb_attributs))
        
        for i in range(k):
            # Bootstrap
            d_bootstrap = bootstrap(d, n)
            
            # Créer et faire grandir un arbre
            arbre = Noeud(profondeur_max)
            arbre.grow_partial(d_bootstrap, k_attributs)
            
            self.arbres.append(arbre)


# Exemple d'utilisation
if __name__ == "__main__":
    # Charger les données
    # data = load_data('votre_fichier.csv')
    
    # Séparer en train/test (80/20)
    # random.shuffle(data)
    # n_train = int(0.8 * len(data))
    # train_data = data[:n_train]
    # test_data = data[n_train:]
    
    # Créer et entraîner un arbre
    # arbre = Noeud(profondeur_max=5)
    # arbre.grow(train_data)
    
    # Évaluer
    # print(f"Précision train: {precision(arbre, train_data)}")
    # print(f"Précision test: {precision(arbre, test_data)}")
    
    pass