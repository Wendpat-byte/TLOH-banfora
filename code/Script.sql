-- Suppression de la base de données existante pour une création propre
DROP DATABASE IF EXISTS `TLOH_CHR`;

-- Création de la base de données avec encodage UTF-8
CREATE DATABASE `TLOH_CHR` 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE `TLOH_CHR`;

-- ============================================
-- TABLE DES UTILISATEURS
-- ============================================
CREATE TABLE `utilisateurs` (
  `id_utilisateur` INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  `nom` VARCHAR(100) NOT NULL,
  `prenoms` VARCHAR(150) NOT NULL,
  `service` VARCHAR(100) NOT NULL,
  `statut` ENUM('Administrateur', 'Surveillant') NOT NULL,
  `identifiant` VARCHAR(50) UNIQUE NOT NULL,
  `mot_de_passe` VARCHAR(255) NOT NULL,
  
  INDEX `idx_utilisateurs_service` (`service`),
  INDEX `idx_utilisateurs_statut` (`statut`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- TABLE DES CATÉGORIES DE MALADIES
-- ============================================
CREATE TABLE `categories_maladies` (
  `id_categorie` TINYINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  `cas` INT UNSIGNED DEFAULT 0,
  `deces` INT UNSIGNED DEFAULT 0,
  `notifie` INT UNSIGNED DEFAULT 0,
  `isole` INT UNSIGNED DEFAULT 0,
  `communaute` INT UNSIGNED DEFAULT 0,
  `institution` INT UNSIGNED DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- TABLE DES MALADIES
-- ============================================
CREATE TABLE `maladies` (
  `id_maladie` SMALLINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  `nom_maladie` VARCHAR(200) NOT NULL,
  `id_categorie` TINYINT UNSIGNED NOT NULL,
  
  FOREIGN KEY (`id_categorie`) 
    REFERENCES `categories_maladies`(`id_categorie`)
    ON DELETE RESTRICT
    ON UPDATE CASCADE,
  
  INDEX `idx_maladies_categorie` (`id_categorie`),
  UNIQUE KEY `uk_maladies_nom` (`nom_maladie`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- TABLE DES TLOH (Télégramme Lettre Officielle Hebdomadaire)
-- ============================================
CREATE TABLE `tloh` (
  `id_tloh` INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  `numero_tloh` VARCHAR(20) UNIQUE NOT NULL COMMENT 'Format: S-XX/YYYY',
  `annee` YEAR NOT NULL,
  `date_soumission` DATE NOT NULL,
  `heure_soumission` TIME NOT NULL,
  `date_debut` DATE NOT NULL,
  `date_fin` DATE NOT NULL,
  `service` VARCHAR(100) NOT NULL,
  `id_utilisateur` INT UNSIGNED NOT NULL,
  
  FOREIGN KEY (`id_utilisateur`) 
    REFERENCES `utilisateurs`(`id_utilisateur`)
    ON DELETE RESTRICT
    ON UPDATE CASCADE,
  
  INDEX `idx_tloh_numero` (`numero_tloh`),
  INDEX `idx_tloh_annee` (`annee`),
  INDEX `idx_tloh_service` (`service`),
  INDEX `idx_tloh_dates` (`date_debut`, `date_fin`),
  INDEX `idx_tloh_utilisateur` (`id_utilisateur`),
  
  CONSTRAINT `chk_dates_tloh` CHECK (`date_fin` >= `date_debut`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- INSERTION DES DONNÉES DE RÉFÉRENCE
-- ============================================

-- Insertion des catégories de maladies (avec les totaux initiaux)
INSERT INTO `categories_maladies` (`id_categorie`, `cas`, `deces`, `notifie`, `isole`, `communaute`, `institution`) VALUES
(1, 0, 0, 0, 0, 0, 0), -- Tableau 1
(2, 0, 0, 0, 0, 0, 0), -- Tableau 2
(3, 0, 0, 0, 0, 0, 0); -- Tableau 3

-- Insertion des maladies du Tableau 1
INSERT INTO `maladies` (`nom_maladie`, `id_categorie`) VALUES
('Méningite', 1),
('Rougeole', 1),
('Diarrhée sanguinolente', 1),
('Choléra', 1),
('Ictère fébrile', 1),
('Paralysie flasque aigüe (PFA)', 1),
('Tétanos néonatal (TNN)', 1),
('Paludisme simple total', 1),
('Paludisme simple des moins de 5 ans', 1),
('Paludisme grave total', 1),
('Paludisme grave des moins de 5 ans', 1),
('Dengue suspect', 1),
('Dengue probable', 1),
('Dengue confirmé', 1),
('COVID-19 confirmé', 1);

-- Insertion des maladies du Tableau 2
INSERT INTO `maladies` (`nom_maladie`, `id_categorie`) VALUES
('Ver de Guinée', 2),
('Syndromes grippaux (SG)', 2),
('Infections respiratoires aigües sévères (IRAS)', 2);

-- Insertion des maladies du Tableau 3
INSERT INTO `maladies` (`nom_maladie`, `id_categorie`) VALUES
('Décès maternel', 3),
('Décès périnatal (≤ 7 jours)', 3),
('Mort-né', 3);

-- Insertion de l'utilisateur administrateur par défaut
-- Mot de passe: "admin123" (à hasher en SHA-256 dans l'application)
INSERT INTO `utilisateurs` 
(`nom`, `prenoms`, `service`, `statut`, `identifiant`, `mot_de_passe`) 
VALUES 
('Admin', 'System', 'Médecine Générale', 'Administrateur', 'admin', 
 '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9');

-- ============================================
-- VÉRIFICATIONS FINALES
-- ============================================

SELECT '=== BASE DE DONNÉES TLOH_CHR CRÉÉE AVEC SUCCÈS ===' as message;

SELECT 
  (SELECT COUNT(*) FROM `categories_maladies`) as categories_maladies,
  (SELECT COUNT(*) FROM `maladies`) as maladies,
  (SELECT COUNT(*) FROM `utilisateurs`) as utilisateurs;

SELECT 
  CASE c.id_categorie
    WHEN 1 THEN 'Tableau 1'
    WHEN 2 THEN 'Tableau 2'
    WHEN 3 THEN 'Tableau 3'
  END as categorie,
  COUNT(m.id_maladie) as nombre_maladies,
  GROUP_CONCAT(m.nom_maladie ORDER BY m.nom_maladie SEPARATOR ', ') as maladies
FROM `categories_maladies` c
LEFT JOIN `maladies` m ON c.id_categorie = m.id_categorie
GROUP BY c.id_categorie
ORDER BY c.id_categorie;
-- Table de liaison entre TLOH et catégories
CREATE TABLE IF NOT EXISTS `tloh_categories` (
  `id_tloh_categorie` INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  `id_tloh` INT UNSIGNED NOT NULL,
  `id_categorie` TINYINT UNSIGNED NOT NULL,
  `cas` INT UNSIGNED DEFAULT 0,
  `deces` INT UNSIGNED DEFAULT 0,
  `notifie` INT UNSIGNED DEFAULT 0,
  `isole` INT UNSIGNED DEFAULT 0,
  `communaute` INT UNSIGNED DEFAULT 0,
  `institution` INT UNSIGNED DEFAULT 0,
  
  FOREIGN KEY (`id_tloh`) 
    REFERENCES `tloh`(`id_tloh`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
    
  FOREIGN KEY (`id_categorie`) 
    REFERENCES `categories_maladies`(`id_categorie`)
    ON DELETE RESTRICT
    ON UPDATE CASCADE,
    
  UNIQUE KEY `uk_tloh_categorie` (`id_tloh`, `id_categorie`),
  
  INDEX `idx_tloh_categories_tloh` (`id_tloh`),
  INDEX `idx_tloh_categories_categorie` (`id_categorie`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;