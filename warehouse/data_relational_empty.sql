SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS elections_commune_famille;
DROP TABLE IF EXISTS infractions_commune;
DROP TABLE IF EXISTS chomage_commune;
DROP TABLE IF EXISTS population_commune;
DROP TABLE IF EXISTS commune;
DROP TABLE IF EXISTS famille_politique;

SET FOREIGN_KEY_CHECKS = 1;

-- =========================================================
-- 1. COMMUNE
-- Référentiel des communes du Nord
-- =========================================================
CREATE TABLE commune (
  id_commune INT AUTO_INCREMENT PRIMARY KEY,
  code_commune VARCHAR(5) NOT NULL UNIQUE,
  nom_commune VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =========================================================
-- 2. FAMILLE POLITIQUE
-- =========================================================
CREATE TABLE famille_politique (
  code_famille VARCHAR(5) PRIMARY KEY,
  libelle_famille VARCHAR(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO famille_politique (code_famille, libelle_famille) VALUES
('EG', 'Extrême gauche'),
('G',  'Gauche'),
('C',  'Centre'),
('D',  'Droite'),
('ED', 'Extrême droite');

-- =========================================================
-- 3. POPULATION PAR COMMUNE / ANNÉE
-- =========================================================
CREATE TABLE population_commune (
  id_population INT AUTO_INCREMENT PRIMARY KEY,
  code_commune VARCHAR(5) NOT NULL,
  annee INT NOT NULL,
  population INT NOT NULL,
  CONSTRAINT fk_pop_commune FOREIGN KEY (code_commune) REFERENCES commune(code_commune),
  UNIQUE KEY uq_population_commune_annee (code_commune, annee)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =========================================================
-- 4. CHÔMAGE PAR COMMUNE / ANNÉE
-- =========================================================
CREATE TABLE chomage_commune (
  id_chomage INT AUTO_INCREMENT PRIMARY KEY,
  code_commune VARCHAR(5) NOT NULL,
  annee INT NOT NULL,
  taux_chomage DECIMAL(6,3) NOT NULL,
  CONSTRAINT fk_chomage_commune FOREIGN KEY (code_commune) REFERENCES commune(code_commune),
  UNIQUE KEY uq_chomage_commune_annee (code_commune, annee)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =========================================================
-- 5. INFRACTIONS PAR COMMUNE / ANNÉE
-- (taux global agrégé par commune/année)
-- =========================================================
CREATE TABLE infractions_commune (
  id_infraction INT AUTO_INCREMENT PRIMARY KEY,
  code_commune VARCHAR(5) NOT NULL,
  annee INT NOT NULL,
  taux_infraction_pour_mille DECIMAL(10,3) NOT NULL,
  CONSTRAINT fk_infraction_commune FOREIGN KEY (code_commune) REFERENCES commune(code_commune),
  UNIQUE KEY uq_infraction_commune_annee (code_commune, annee)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =========================================================
-- 6. RÉSULTATS ÉLECTORAUX PAR COMMUNE / ANNÉE / FAMILLE
-- =========================================================
CREATE TABLE elections_commune_famille (
  id_resultat INT AUTO_INCREMENT PRIMARY KEY,
  code_commune VARCHAR(5) NOT NULL,
  annee INT NOT NULL,
  tour INT NOT NULL,
  type_evenement VARCHAR(50) NOT NULL,
  code_famille VARCHAR(5) NOT NULL,
  inscrits INT NULL,
  exprimes INT NULL,
  voix_famille INT NOT NULL,
  CONSTRAINT fk_elec_commune FOREIGN KEY (code_commune) REFERENCES commune(code_commune),
  CONSTRAINT fk_elec_famille FOREIGN KEY (code_famille) REFERENCES famille_politique(code_famille),
  UNIQUE KEY uq_elections_commune_annee_tour_famille (code_commune, annee, tour, code_famille)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;