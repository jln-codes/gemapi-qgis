# Feuille de route GEMAPI-QGIS

**GEMAPI-FORMULAIRES-01B** corrige les demandes Python répétées dans la recette Windows 0.9.5, modèle 902. [Correctif et qualification](GEMAPI-FORMULAIRES-01B.md). La refonte initiale reste décrite dans [FORMULAIRES-01](GEMAPI-FORMULAIRES-01.md). Main conserve la version stable Desktop 0.9.3. Les chantiers suivants ne sont pas commencés.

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
