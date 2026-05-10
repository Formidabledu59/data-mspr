SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS fact_resultats_electoraux;
DROP TABLE IF EXISTS dim_famille_politique;
DROP TABLE IF EXISTS dim_temps;
DROP TABLE IF EXISTS dim_commune;

SET FOREIGN_KEY_CHECKS = 1;

-- =========================================================
-- DIMENSION COMMUNE
-- =========================================================
CREATE TABLE dim_commune (
  id_commune INT AUTO_INCREMENT PRIMARY KEY,
  code_commune VARCHAR(5) NOT NULL UNIQUE,
  nom_commune VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =========================================================
-- DIMENSION TEMPS
-- =========================================================
CREATE TABLE dim_temps (
  id_temps INT AUTO_INCREMENT PRIMARY KEY,
  annee INT NOT NULL UNIQUE,
  label_annee VARCHAR(10) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =========================================================
-- DIMENSION FAMILLE POLITIQUE
-- =========================================================
CREATE TABLE dim_famille_politique (
  id_famille INT AUTO_INCREMENT PRIMARY KEY,
  code_famille VARCHAR(5) NOT NULL UNIQUE,
  libelle_famille VARCHAR(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO dim_famille_politique (code_famille, libelle_famille) VALUES
('EG', 'Extrême gauche'),
('G',  'Gauche'),
('C',  'Centre'),
('D',  'Droite'),
('ED', 'Extrême droite');

-- =========================================================
-- TABLE DE FAITS
-- Grain = 1 ligne par commune / année / tour / famille politique
-- =========================================================
CREATE TABLE fact_resultats_electoraux (
  id_fait INT AUTO_INCREMENT PRIMARY KEY,

  id_commune INT NOT NULL,
  id_temps INT NOT NULL,
  id_famille INT NOT NULL,

  tour INT NOT NULL,
  type_evenement VARCHAR(50) NOT NULL,

  inscrits INT NOT NULL,
  exprimes INT NOT NULL,
  voix_famille INT NOT NULL,

  population INT NOT NULL,
  taux_chomage DECIMAL(6,3) NOT NULL,
  taux_infraction_pour_mille DECIMAL(10,3) NOT NULL,

  CONSTRAINT fk_fact_commune FOREIGN KEY (id_commune) REFERENCES dim_commune(id_commune),
  CONSTRAINT fk_fact_temps FOREIGN KEY (id_temps) REFERENCES dim_temps(id_temps),
  CONSTRAINT fk_fact_famille FOREIGN KEY (id_famille) REFERENCES dim_famille_politique(id_famille),

  UNIQUE KEY uq_fact_grain (id_commune, id_temps, tour, id_famille)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;