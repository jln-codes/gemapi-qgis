# Feuille de route GEMAPI-QGIS

**GEMAPI-PATRIMOINE-GLOBAL-01** porte la recette Desktop sur la version 0.9.7, modèle 904. Elle livre les surfaces calculées et le parcours de filiation réutilisable. [Infrastructure et qualification](GEMAPI-PATRIMOINE-GLOBAL-01.md).

**GEMAPI-FORMULAIRES-02** a introduit les synthèses SE et AH, les listes d’enfants directs et le sélecteur patrimonial dans le suivi. [Rapport et procédure de recette 0.9.6](GEMAPI-FORMULAIRES-02.md).

La stabilisation de la politique de sécurité des formulaires 0.9.5 reste documentée dans [FORMULAIRES-01B](GEMAPI-FORMULAIRES-01B.md). Main distribue la version Desktop 0.9.6.

## GEMAPI-FORMULAIRES-01 — Livré en recette Windows

Reformater les formulaires natifs QGIS. Fournir un sélecteur patrimonial intelligent **Famille → Objet** pour les parties physiques, structures constitutives, ouvrages hydrauliques, ouvrages particuliers, équipements de mesure, cheminements et végétation. Éliminer l’affichage simultané des multiples FK et des UUID techniques.

Améliorer également la présentation des formulaires des patrimoines structurants, dont la création reste réservée au bureau. Les prestations et le module Surveillance disposent de parcours spécialisés.

## GEMAPI-SURVEILLANCE-01

Étendre l’extension gemapi-qgis à la gestion des désordres, observations et photographies, avec trois parcours :

- signalement d’un nouveau désordre ;
- ajout d’une observation et de photographies à un désordre existant ;
- observation directe d’un patrimoine sans désordre.

Réutiliser les fonctionnalités pertinentes du module Prestations et le code suivi.py existant. Ce lot n’est pas engagé par la consolidation Git.

## GEMAPI-QFIELD-02

Industrialiser la préparation des projets terrain et la réintégration des collectes depuis l’extension Desktop. Prévoir les contrôles de lot, la prévisualisation et la gestion explicite des collisions et conflits ; conserver les garanties transactionnelles et les identités.

## GEMAPI-QFIELD-03

Étendre la saisie terrain aux composants patrimoniaux secondaires et à la surveillance. Adapter les formulaires mobiles à partir des principes ergonomiques validés dans le premier prototype.

La refonte fonctionnelle du plugin, INIT-07, les outils environnementaux et une nouvelle évolution du schéma physique ne font pas partie des stabilisations. Les fonctionnalités ci-dessus nécessitent leurs propres décisions de périmètre et qualifications.
