
class Actif:
    """
    Classe de base représentant un actif financier.
    """
    def __init__(self, nom, quantite, prix_unitaire):
        self.nom = nom
        self.quantite = quantite
        self.prix_unitaire = prix_unitaire

    def valeur_totale(self):
        """Retourne la valeur totale de l'actif : quantité × prix unitaire."""
        return self.quantite * self.prix_unitaire

    def __str__(self):
        return f"{self.nom} — Valeur : {self.valeur_totale():,.2f} FCFA"


class Action(Actif):
    """
    Sous-classe d'Actif représentant une action en bourse.
    Ajoute la notion de dividende annuel.
    """
    def __init__(self, nom, quantite, prix_unitaire, dividende):
        super().__init__(nom, quantite, prix_unitaire)
        self.dividende = dividende  # Dividende annuel par action (en FCFA)

    def rendement_annuel(self):
        """
        Calcule le rendement annuel en pourcentage.
        Formule : (dividende / prix_unitaire) × 100
        """
        if self.prix_unitaire == 0:
            return 0
        return (self.dividende / self.prix_unitaire) * 100

    def __str__(self):
        return (
            f"{self.nom} — Valeur : {self.valeur_totale():,.2f} FCFA "
            f"| Rendement : {self.rendement_annuel():.2f}%"
        )


# ---- Tests rapides ----
if __name__ == "__main__":
    actif_generique = Actif("Crypto BTC", 0.5, 30_000_000)
    print(actif_generique)

    action_orange = Action("Orange Sénégal", 100, 12_000, dividende=600)
    print(action_orange)
    print(f"Rendement annuel : {action_orange.rendement_annuel():.2f}%")
