## Parcoursup 2025 et 2024

repérez les anomalies et corrigez-les dans un script. Chaque choix est documenté.

● Quelles valeurs manquent, et pourquoi ?
● Supprimer, remplacer ou garder : comment justifiez-vous chaque décision ?

### Colonnes non retenues

- Sélectivité : n'est pas pertinent à notre problématique
- Filière de formation détaillée : valeurs de colonnes doublon
- Filière de formation : valeurs de colonnes doublon
- Filière de formation détaillée bis : valeurs de colonnes doublon
- Filière de formation très détaillée : valeurs de colonnes doublon
- Dont effectif des candidats ayant postulé en internat : n'est pas pertinent à notre problématique
- Filière de formation très agrégée : valeurs de colonnes doublon
- Effectif des candidats classés par l’établissement en internat (CPGE) : n'est pas pertinent à notre problématique
- Effectif des candidats classés par l’établissement hors internat (CPGE) : n'est pas pertinent à notre problématique
- Effectif total des candidats ayant reçu une proposition d’admission de la part de l’établissement : n'est pas pertinent à notre problématique
- Effectif total des candidats ayant accepté la proposition de l’établissement (admis) : n'est pas pertinent à notre problématique
- Dont effectif des candidates admises : n'est pas pertinent à notre problématique
- Dont effectif des admis en internat : n'est pas pertinent à notre problématique
- Dont effectif des admis ayant reçu leur proposition d’admission avant le baccalauréat : n'est pas pertinent à notre problématique
- Dont effectif des admis ayant reçu leur proposition d’admission avant la fin de la procédure principale : n'est pas pertinent à notre problématique
- etablissement_id_paysage : n'est pas pertinent à notre problématique
- composante_id_paysage : n'est pas pertinent à notre problématique
- Lien de la formation sur la plateforme Parcoursup : n'est pas pertinent à notre problématique
- Concours communs et banque d'épreuves : n'est pas pertinent à notre problématique
- tri : n'est pas pertinent à notre problématique
- list_com : n'est pas pertinent à notre problématique
- Rang du dernier appelé du groupe 3 : trop de valeurs vides
- Rang du dernier appelé du groupe 3 : trop de valeurs vides
- Regroupement 3 effectué par les formations pour les classements : trop de valeurs vides
- Rang du dernier appelé du groupe 2 : trop de valeurs vides
- Regroupement 2 effectué par les formations pour les classements : trop de valeurs vides
- Dont effectif des admis issus du même établissement (BTS/CPGE) : trop de valeurs vides
- Dont effectif des admises issues du même établissement (BTS/CPGE) : trop de valeurs vides
- Sélectivité : n'est pas pertinent à notre problématique
- Coordonnées : n'est pas pertinent à notre problématique
- Rang du dernier appelé du groupe 1 : n'est pas pertinent à notre problématique : n'est pas pertinent à notre problématique
- Dont effectif des admis néo bacheliers sans information sur la mention au bac : n'est pas pertinent à notre problématique
- Dont effectif des admis néo bacheliers sans mention au bac : n'est pas pertinent à notre problématique
- Dont effectif des admis néo bacheliers avec mention Assez Bien au bac : n'est pas pertinent à notre problématique
- Dont effectif des admis néo bacheliers avec mention Bien au bac : n'est pas pertinent à notre problématique
- Dont effectif des admis néo bacheliers avec mention Très Bien au bac : n'est pas pertinent à notre problématique
- Dont effectif des admis néo bacheliers avec mention Très Bien avec félicitations au bac : n'est pas pertinent à notre problématique
- Effectif des admis néo bacheliers généraux ayant eu une mention au bac : n'est pas pertinent à notre problématique
- Effectif des admis néo bacheliers technologiques ayant eu une mention au bac : n'est pas pertinent à notre problématique
- Effectif des admis néo bacheliers professionnels ayant eu une mention au bac : n'est pas pertinent à notre problématique
- % d’admis néo bacheliers sans information sur la mention au bac : n'est pas pertinent à notre problématique
- % d’admis néo bacheliers sans mention au bac : n'est pas pertinent à notre problématique
- % d’admis néo bacheliers avec mention Assez Bien au bac : n'est pas pertinent à notre problématique
- % d’admis néo bacheliers avec mention Bien au bac : n'est pas pertinent à notre problématique
- % d’admis néo bacheliers avec mention Très Bien au bac : n'est pas pertinent à notre problématique
- % d’admis néo bacheliers avec mention Très Bien avec félicitations au bac : n'est pas pertinent à notre problématique
- taux_acces_ens : n'est pas pertinent à notre problématique

- dep : correction des codes départementaux de la Corse-du-Sud (2A) et de la Haute-Corse (2B). Remplissage des 72 valeurs vides à partir des informations de la colonne dep_lib.
- dep_lib (2024) : remplissage des 2 valeurs vides et uniformisation des noms de départements. Remplacement de « Corse » par « Haute-Corse » ou « Corse-du-Sud » en fonction du nom de la commune renseigné dans la colonne ville_etab.
- region_etab_aff : remplacement des 91 valeurs manquantes par « Étranger » ou « Polynésie française » en fonction du code départemental renseigné dans la colonne dep.
- dep_lib (2025) : remplissage d'une valeur manquante par « Haute-Corse » à partir des informations de la colonne dep.
  
