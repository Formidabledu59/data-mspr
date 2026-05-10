-- =========================================================
-- DATA WAREHOUSE MSPR - POLITIQUE / NORD
-- Script complet de création du schéma MySQL
-- =========================================================

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS fact_resultats;
DROP TABLE IF EXISTS fact_socioeco;
DROP TABLE IF EXISTS dim_famille_politique;
DROP TABLE IF EXISTS dim_temps;
DROP TABLE IF EXISTS dim_commune;

SET FOREIGN_KEY_CHECKS = 1;

-- =========================================================
-- 1. DIMENSION COMMUNE
-- Référentiel des communes du Nord
-- Source : communes_nord_reference-2.csv
-- =========================================================
CREATE TABLE dim_commune (
  id_commune INT AUTO_INCREMENT PRIMARY KEY,
  code_commune VARCHAR(5) NOT NULL UNIQUE,
  nom_commune VARCHAR(100) NOT NULL,
  nom_sans_article VARCHAR(100) NULL,
  type_article INT NULL,
  date_creation DATE NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =========================================================
-- 2. DIMENSION TEMPS
-- Année / type d'évènement / tour
-- =========================================================
CREATE TABLE dim_temps (
  id_temps INT AUTO_INCREMENT PRIMARY KEY,
  annee INT NOT NULL,
  type_evenement VARCHAR(50) NOT NULL,
  tour INT NULL,
  date_scrutin DATE NULL,
  UNIQUE KEY uq_dim_temps (annee, type_evenement, tour)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =========================================================
-- 3. DIMENSION FAMILLE POLITIQUE
-- Mapping simplifié des courants politiques
-- =========================================================
CREATE TABLE dim_famille_politique (
  id_famille INT AUTO_INCREMENT PRIMARY KEY,
  code_famille VARCHAR(20) NOT NULL UNIQUE,
  libelle_famille VARCHAR(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =========================================================
-- 4. TABLE DE FAITS SOCIO-ECONOMIQUES
-- Population, chômage, infractions par commune et année
-- =========================================================
CREATE TABLE fact_socioeco (
  id_socioeco INT AUTO_INCREMENT PRIMARY KEY,
  id_commune INT NOT NULL,
  annee INT NOT NULL,
  population INT NULL,
  taux_chomage DECIMAL(6,3) NULL,
  taux_infraction_total DECIMAL(10,3) NULL,
  CONSTRAINT fk_fact_socioeco_commune
    FOREIGN KEY (id_commune) REFERENCES dim_commune(id_commune),
  UNIQUE KEY uq_fact_socioeco (id_commune, annee)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =========================================================
-- 5. TABLE DE FAITS RESULTATS ELECTORAUX
-- Résultats agrégés par commune / année / famille politique
-- =========================================================
CREATE TABLE fact_resultats (
  id_resultat BIGINT AUTO_INCREMENT PRIMARY KEY,
  id_commune INT NOT NULL,
  id_temps INT NOT NULL,
  id_famille INT NOT NULL,
  inscrits INT NULL,
  exprimes INT NULL,
  voix_famille INT NOT NULL,
  pct_voix_famille DECIMAL(6,3) NULL,
  CONSTRAINT fk_fact_resultats_commune
    FOREIGN KEY (id_commune) REFERENCES dim_commune(id_commune),
  CONSTRAINT fk_fact_resultats_temps
    FOREIGN KEY (id_temps) REFERENCES dim_temps(id_temps),
  CONSTRAINT fk_fact_resultats_famille
    FOREIGN KEY (id_famille) REFERENCES dim_famille_politique(id_famille),
  UNIQUE KEY uq_fact_resultats (id_commune, id_temps, id_famille)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =========================================================
-- 6. DONNEES DE REFERENCE - DIMENSION TEMPS
-- =========================================================
INSERT INTO dim_temps (annee, type_evenement, tour, date_scrutin) VALUES
(2017, 'presidentielle', 1, '2017-04-23'),
(2022, 'presidentielle', 1, '2022-04-10');

-- =========================================================
-- 7. DONNEES DE REFERENCE - FAMILLES POLITIQUES
-- =========================================================
INSERT INTO dim_famille_politique (code_famille, libelle_famille) VALUES
('EG', 'Extrême gauche'),
('G',  'Gauche'),
('C',  'Centre'),
('D',  'Droite'),
('ED', 'Extrême droite');