"""Affichage harmonisé des résultats de requêtes (DataFrames pandas)."""
from __future__ import annotations

import pandas as pd


def afficher_resultats(resultats, apercu: int | None = None) -> None:
    """Affiche une liste de résultats dans la console.

    resultats : liste de tuples ("Titre", dataframe) ou ("Titre", dataframe, n)
                où n limite l'affichage aux n premières lignes (gros résultats).
    apercu    : nombre de lignes par défaut pour tous les résultats (None = tout).
    """
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 1000)

    for entree in resultats:
        titre, df, *reste = entree
        n = reste[0] if reste else apercu
        print(f"\n=== {titre} ===")
        if n is not None and len(df) > n:
            print(f"({len(df)} lignes, aperçu des {n} premières)")
            print(df.head(n).to_string(index=False))
        else:
            print(df.to_string(index=False))
