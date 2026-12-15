# 01 · Documentation de la base

**Groupe :**
**Membres :**
**À remplir : lundi 14 (étapes 2 à 6)**

> Remplissez dans l'ordre. Remplacez chaque `…` par votre réponse. Ne supprimez pas les titres.

---

<a id="constats"></a>

## 1. Constats d'exploration (étape 2)

Nombre de lignes et de colonnes de `crm_clients.csv` : 1245 lignes et 18 colonnes
Nombre de lignes et de colonnes de `journal_connexions.csv` :3272 lignes et 6 colonnes.

Colonnes avec des valeurs manquantes, et combien :

- CRM : date_dernier_achat 173 valeurs manquantes
  consentement_newsletter 136 valeurs manquantes
  commentaire_conseiller 792 valeurs manquantes
- Journal des connexions : 0 valeur manquante dans chacune des 6 colonnes.

Problèmes repérés dans le CRM (un par ligne, avec un exemple d'`id_client`) :

- 40 adresses e-mail en double.
- 48 numéros de téléphone en double.
- 13 vdouble sur la combinaison nom, prénom et date de naissance.
- 136 consentements à la newsletter non renseignés.
- 7 clients présentent un nombre d'achats égal à 0 alors
  qu'un montant total supérieur à 0 et une date de dernier
  achat sont renseignés. Exemple : CLI00274.
- 2 clients présentent une date de dernier achat antérieure
  à leur date de création. Exemples : CLI00232 et CLI00598.
- 12 personnes sont âgées de moins de 15 ans au 14/12/2026,
  dont 5 ayant un consentement à la newsletter égal à "oui".
  Exemple : CLI00238.
- 369 clients et prospects ont une date de dernier contact
  antérieure au 14/12/2023. La durée de conservation de
  trois ans est donc dépassée.
- Formats des numéros de téléphone non homogènes :
  - Format international (+33) : 271
  - Avec espaces : 333
  - Avec points : 324
  - Sans séparateur : 317
    Une normalisation est nécessaire afin d'harmoniser
    les formats et de faciliter la détection des doublons.

Problèmes repérés dans les commentaires (au moins 50 lus) :

- Présence de données bancaires : 12 commentaires
  contiennent un IBAN. Exemple : CLI00021.
- Présence de coordonnées supplémentaires : 64 commentaires
  contenant le caractère @.
  Exemples : CLI00038 (adresse e-mail alternative)
  et CLI00076 (adresse e-mail professionnelle).
- Présence de numéros de téléphone supplémentaires :
  32 commentaires contenant le mot « Joignable ».
  Exemple : CLI00029.
- Présence de données sensibles liées à la santé :
  grossesse, arrêt maladie, handicap. Exemples : CLI00008 (grossesse) et CLI00380 (handicap).
- Présence de données sensibles liées à
  l'appartenance syndicale.
- Présence de jugements subjectifs et dévalorisants
  sur les clients.
- Risque de divulgation de documents à des tiers
  sans autorisation vérifiée.

Problèmes repérés dans le journal des connexions :

- La colonne horodatage est de type texte et nécessite une conversion en datetime. Les 3 272 dates sont convertibles sans erreur.
- 1 950 événements dépassent la durée de conservation d'un an définie dans le brief, soit 59,60 % du journal.
- 12 tentatives contiennent des saisies ressemblant à des mots de passe dans la colonne identifiant_saisi.
- Après suppression des événements trop anciens, 3 saisies suspectes resteront à masquer.
- 37 tentatives utilisent des identifiants génériques (admin, root, test).
- 60 tentatives associées au client HTTP python-requests/2.32 ont toutes échoué. Cela suggère de possibles tentatives automatisées à examiner.

Contrôles de qualité complémentaires :

- Aucun doublon sur les lignes complètes.
- Aucun doublon ni valeur manquante dans id_evenement, qui pourra servir de clé primaire.
- 19 identifiants saisis distincts.
- 561 adresses IP distinctes.
- 2 867 réussites (87,62 %) et 405 échecs (12,38 %).

Source : [Exploration du journal des connexions](../Exploration/exploration_journal.ipynb).

---

<a id="modele"></a>

## 2. Modèle (étape 3)

Lien vers le MCD mis à jour (image ou fichier dans le dépôt) : …
Lien vers le MPD mis à jour : …

Entité CLIENT

- Identifiant : …
- Lien avec les tables de votre projet (oui/non, lequel, pourquoi) : …

Entité UTILISATEUR

- Identifiant : username.
- D'où viennent les utilisateurs : des comptes configurés
  dans le système d'authentification de l'application
  Streamlit (st.secrets).

- Vérification des comptes configurés :
  - 5 comptes récupérés.
  - 5 identifiants uniques.
  - 0 doublon.
  - Seuls username, display_name et role sont préparés.
  - Les empreintes des mots de passe ne sont pas exportées.

- Source : [test_utilisateurs.py](../scripts/test_utilisateurs.py).

Entité CONNEXION

- Identifiant : id_evenement.

Association UTILISATEUR — CONNEXION

- Cardinalité côté UTILISATEUR : (0,N).
  Un utilisateur peut effectuer zéro ou plusieurs
  tentatives de connexion.

- Cardinalité côté CONNEXION : (0,1).
  Une tentative peut correspondre à zéro ou un
  utilisateur connu.

- Que fait-on d'une tentative avec un identifiant inconnu :
  la tentative est conservée avec une clé étrangère NULL,
  sans créer de compte utilisateur fictif.
  Les saisies suspectes doivent être masquées.

---

<a id="scripts"></a>

## 3. Scripts (étape 4)

Chemin du script SQL de création : …
Chemin du script de chargement : …
Commande pour tout recréer depuis zéro : …

Contraintes posées (clé primaire, clé étrangère, NOT NULL, CHECK…) et pourquoi :

- …
- …

Le script est-il rejouable ? Comment l'avez-vous vérifié : …

Nombre de lignes chargées :

- clients : …
- utilisateurs : …
- connexions : …

Journalisation depuis l'application (étape 5)

- Fichier et fonction modifiés : …
- Ce qui est enregistré à chaque tentative : …
- Ce qui n'est jamais enregistré, et pourquoi : …
- Limite connue (hébergement, redéploiement) : …

---

<a id="dictionnaire"></a>

## 4. Dictionnaire des données (étape 6)

> Une fiche par colonne. Copiez le bloc autant de fois que nécessaire.

### Table : clients

**Colonne :** id_client

- Type : str
- Signification : Identifiant unique du client dans la base CRM.
- Brute ou calculée : brut
- Valeurs possibles ou format : CLI suivi de 5 chiffres (ex. CLI00001)
- Donnée personnelle (oui/non) : oui

**Colonne :** civilite

- Type : str
- Signification : homme ou femme
- Brute ou calculée : brute
- Valeurs possibles ou format : M. Mme
- Donnée personnelle (oui/non) : oui

**Colonne :** nom

- Type : str
- Signification : nom de famille
- Brute ou calculée : brute
- Valeurs possibles ou format : texte libre
- Donnée personnelle (oui/non) : oui

**Colonne :** prenom

- Type : str
- Signification : prenom
- Brute ou calculée : brute
- Valeurs possibles ou format : texte libre
- Donnée personnelle (oui/non) : oui

**Colonne :** email

- Type : str
- Signification : adresse mail
- Brute ou calculée : brut
- Valeurs possibles ou format : nom@domaine.extension
- Donnée personnelle (oui/non) : oui

**Colonne :** telephone

- Type : str
- Signification : numero de tel
- Brute ou calculée : brute
- Valeurs possibles ou format : non homogènes :
  avec espaces, points, sans séparateur ou avec +33.
  Une normalisation est nécessaire.
- Donnée personnelle (oui/non) : oui

**Colonne :** date_naissance

- Type : str
- Signification : date d enaissance
- Brute ou calculée : brute
- Valeurs possibles ou format : AAAA-MM-JJ
- Donnée personnelle (oui/non) : oui

**Colonne :** adresse

- Type : str
- Signification : adresse
- Brute ou calculée : brute
- Valeurs possibles ou format : texte libre
- Donnée personnelle (oui/non) : oui

**Colonne :** code_postal

- Type : int64
- Signification : code postale
- Brute ou calculée : brute
- Valeurs possibles ou format : 5 chiffres
- Donnée personnelle (oui/non) : oui

**Colonne :** ville

- Type : str
- Signification : ville
- Brute ou calculée : brute
- Valeurs possibles ou format : texte libre
- Donnée personnelle (oui/non) : oui

**Colonne :** date_creation

- Type : str
- Signification : date de creation
- Brute ou calculée : brute
- Valeurs possibles ou format : AAAA-MM-JJ
- Donnée personnelle (oui/non) : oui

**Colonne :** date_dernier_achat

- Type : str
- Signification : date dernier achat
- Brute ou calculée : brute
- Valeurs possibles ou format : AAAA-MM-JJ
- Donnée personnelle (oui/non) : oui

**Colonne :** date_dernier_contact

- Type : str
- Signification : date dernier contact
- Brute ou calculée : brut
- Valeurs possibles ou format : AAAA-MM-JJ
- Donnée personnelle (oui/non) : oui

**Colonne :** nb_achats

- Type : int64
- Signification : nombre d'achats
- Brute ou calculée : calculée
- Valeurs possibles ou format : chiffres
- Donnée personnelle (oui/non) : oui

**Colonne :** montant_total_eur

- Type : float64
- Signification : montant total
- Brute ou calculée : calculée
- Valeurs possibles ou format : chiffres €
- Donnée personnelle (oui/non) : oui

**Colonne :** consentement_newsletter

- Type : str
- Signification : consent a la newsletter
- Brute ou calculée : brut
- Valeurs possibles ou format : oui non vide
- Donnée personnelle (oui/non) : oui

**Colonne :** canal_acquisition

- Type : str
- Signification : canal acquisition
- Brute ou calculée : brute
- Valeurs possibles ou format : - magasin, site web, salon, téléphone, recommandation, réseaux sociaux
- Donnée personnelle (oui/non) : oui

**Colonne :** commentaire_conseiller

- Type : str
- Signification : commentaire
- Brute ou calculée : brute
- Valeurs possibles ou format : texte libre
- Donnée personnelle (oui/non) : oui

### Table : utilisateurs

**Colonne :** username

- Type : texte (VARCHAR proposé).
- Signification : identifiant unique du compte utilisateur.
- Brute ou calculée : issue de la source, normalisée si nécessaire.
- Valeurs possibles ou format : chaîne de caractères unique.
- Donnée personnelle (oui/non) : oui.

**Colonne :** display_name

- Type : texte (VARCHAR proposé).
- Signification : nom affiché de l'utilisateur dans l'application.
- Brute ou calculée : issue de la configuration des comptes.
- Valeurs possibles ou format : chaîne de caractères.
- Donnée personnelle (oui/non) : oui.

**Colonne :** role

- Type : texte (VARCHAR proposé).
- Signification : rôle attribué au compte utilisateur.
- Brute ou calculée : issue de la configuration, avec une valeur
  par défaut si non renseignée.
- Valeurs possibles ou format : chaîne de caractères,
  valeur par défaut "user".
- Donnée personnelle (oui/non) : oui, indirectement,
  car associée à un compte utilisateur.

### Table : journal_connexions

**Colonne :** id_evenement

- Type : texte (VARCHAR proposé).
- Signification : identifiant unique de chaque tentative de connexion.
- Brute ou calculée : brute pour les événements du CSV.
- Valeurs possibles ou format : chaîne de caractères unique.
  Exemple : EVT00001.
- Donnée personnelle (oui/non) : oui, indirectement,
  car associée à un événement de connexion potentiellement identifiable.

**Colonne :** horodatage

- Type : date et heure (TIMESTAMP proposé).
- Signification : date et heure de la tentative de connexion.
- Brute ou calculée : donnée brute convertie du type texte
  vers datetime.
- Valeurs possibles ou format : AAAA-MM-JJ HH:MM:SS.
- Donnée personnelle (oui/non) : oui, indirectement,
  car associée à l'activité d'un utilisateur.

**Colonne :** identifiant_saisi

- Type : texte (VARCHAR proposé).
- Signification : identifiant renseigné lors de la tentative
  de connexion.
- Brute ou calculée : donnée brute, à masquer si la saisie
  est suspecte.
- Valeurs possibles ou format : adresse e-mail, nom
  d'utilisateur ou saisie incorrecte.
- Donnée personnelle (oui/non) : oui, peut identifier
  directement ou indirectement une personne.

**Colonne :** adresse_ip

- Type : texte (VARCHAR proposé).
- Signification : adresse IP associée à la tentative de connexion.
- Brute ou calculée : donnée brute issue du journal.
- Valeurs possibles ou format : adresse IPv4 ou IPv6.
- Donnée personnelle (oui/non) : oui, donnée indirectement
  identifiante.

**Colonne :** resultat

- Type : texte (VARCHAR proposé).
- Signification : résultat de la tentative de connexion.
- Brute ou calculée : donnée brute issue du journal.
- Valeurs possibles ou format : succes, echec.
- Donnée personnelle (oui/non) : oui, indirectement,
  car associée à l'activité d'un utilisateur.

**Colonne :** navigateur

- Type : texte (VARCHAR proposé).
- Signification : navigateur, système d'exploitation
  ou client HTTP utilisé lors de la tentative.
- Brute ou calculée : donnée brute issue du journal.
- Valeurs possibles ou format : chaîne de caractères.
  Exemples : Chrome 131 / Windows, python-requests/2.32.
- Donnée personnelle (oui/non) : oui, indirectement,
  lorsqu'elle est associée aux autres données du journal.

**Colonne :** username

- Type : texte (VARCHAR proposé).
- Signification : clé étrangère reliant la tentative
  de connexion à un compte utilisateur connu.
- Brute ou calculée : dérivée du rapprochement entre
  l'identifiant saisi et les comptes existants.
- Valeurs possibles ou format : identifiant d'un compte
  existant ou NULL si aucun compte ne correspond.
- Donnée personnelle (oui/non) : oui.

---

<a id="transformations"></a>

## 5. Transformations au chargement (étape 6)

> Une fiche par transformation. Les transformations des procédures de tri (mercredi) vont dans le fichier 03.

**Transformation 1 — Conversion des horodatages**

- Ce qui est fait : conversion des horodatages du type
  texte vers un type date et heure.
- Pourquoi : permettre les comparaisons chronologiques
  et l'application des règles de conservation.
- Colonnes concernées : horodatage.
- Nombre de lignes concernées : 3 272.
- Nombre d'erreurs de conversion : 0.
- Où dans le code : Exploration/exploration_journal.ipynb,
  section 2.7, fonction pd.to_datetime().
- Statut : conversion vérifiée en exploration,
  à intégrer au script de chargement.

**Transformation 2 — Rattachement aux comptes utilisateurs**

- Ce qui est fait : comparaison des identifiants saisis
  dans le journal avec les comptes configurés dans
  l'application.
- Pourquoi : rattacher les événements aux comptes connus
  sans créer de faux utilisateurs.
- Colonnes concernées : identifiant_saisi, username.
- Résultat du test :
  - 5 comptes configurés.
  - 3 272 événements analysés.
  - 0 correspondance exacte.
  - 3 272 événements non rattachables aux comptes actuels.
- Explication : le journal fourni contient des données
  fictives qui ne correspondent pas aux comptes actuels.
- Règle de chargement proposée : conserver les événements
  avec une clé étrangère NULL en l'absence de correspondance.
- Où dans le code : scripts/test_utilisateurs.py,
  méthode pandas isin().
- Statut : rapprochement testé, chargement SQL à réaliser.
