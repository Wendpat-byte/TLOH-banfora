-- Création de la base de données
CREATE DATABASE IF NOT EXISTS `TLOH_CHR`;
USE `TLOH_CHR`;

-- Table des utilisateurs
CREATE TABLE IF NOT EXISTS `utilisateurs` (
  `id` INT PRIMARY KEY AUTO_INCREMENT,
  `nom` VARCHAR(100) NOT NULL,
  `prenoms` VARCHAR(150) NOT NULL,
  `service` VARCHAR(100) NOT NULL,
  `statut` ENUM('Administrateur', 'Surveillant') NOT NULL,
  `identifiant` VARCHAR(50) UNIQUE NOT NULL,
  `mot_de_passe` VARCHAR(255) NOT NULL,
  `date_creation` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  `actif` BOOLEAN DEFAULT TRUE
);

-- Table des catégories de maladies
CREATE TABLE IF NOT EXISTS `categories_maladies` (
  `id` INT PRIMARY KEY AUTO_INCREMENT,
  `nom_categorie` VARCHAR(50) UNIQUE NOT NULL,
  `description` TEXT
);

-- Table des maladies
CREATE TABLE IF NOT EXISTS `maladies` (
  `id` INT PRIMARY KEY AUTO_INCREMENT,
  `nom_maladie` VARCHAR(200) NOT NULL,
  `categorie_id` INT,
  `collecte_cas` BOOLEAN DEFAULT TRUE,
  `collecte_deces` BOOLEAN DEFAULT TRUE,
  `collecte_notifie` BOOLEAN DEFAULT FALSE,
  `collecte_isole` BOOLEAN DEFAULT FALSE,
  `collecte_communaute` BOOLEAN DEFAULT FALSE,
  `collecte_institution` BOOLEAN DEFAULT FALSE,
  `actif` BOOLEAN DEFAULT TRUE,
  FOREIGN KEY (`categorie_id`) REFERENCES `categories_maladies`(`id`)
);

-- Table des TLOH (Tickets de Liaison et d'Observation Hospitalière)
CREATE TABLE IF NOT EXISTS `tloh` (
  `id` INT PRIMARY KEY AUTO_INCREMENT,
  `numero_tloh` VARCHAR(10) UNIQUE NOT NULL,
  `annee` YEAR NOT NULL,
  `date_soumission` DATE NOT NULL,
  `heure_soumission` TIME NOT NULL,
  `date_debut` DATE NOT NULL,
  `date_fin` DATE NOT NULL,
  `service` VARCHAR(100) NOT NULL,
  `utilisateur_id` INT,
  `date_creation` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (`utilisateur_id`) REFERENCES `utilisateurs`(`id`)
);

-- Table des données épidémiologiques (Tableau 1)
CREATE TABLE IF NOT EXISTS `donnees_tableau1` (
  `id` INT PRIMARY KEY AUTO_INCREMENT,
  `tloh_id` INT NOT NULL,
  `maladie_id` INT NOT NULL,
  `nombre_cas` INT DEFAULT 0,
  `nombre_deces` INT DEFAULT 0,
  FOREIGN KEY (`tloh_id`) REFERENCES `tloh`(`id`) ON DELETE CASCADE,
  FOREIGN KEY (`maladie_id`) REFERENCES `maladies`(`id`)
);

-- Table des données épidémiologiques (Tableau 2)
CREATE TABLE IF NOT EXISTS `donnees_tableau2` (
  `id` INT PRIMARY KEY AUTO_INCREMENT,
  `tloh_id` INT NOT NULL,
  `maladie_id` INT NOT NULL,
  `nombre_notifie` INT DEFAULT 0,
  `nombre_isole` INT DEFAULT 0,
  FOREIGN KEY (`tloh_id`) REFERENCES `tloh`(`id`) ON DELETE CASCADE,
  FOREIGN KEY (`maladie_id`) REFERENCES `maladies`(`id`)
);

-- Table des données épidémiologiques (Tableau 3)
CREATE TABLE IF NOT EXISTS `donnees_tableau3` (
  `id` INT PRIMARY KEY AUTO_INCREMENT,
  `tloh_id` INT NOT NULL,
  `maladie_id` INT NOT NULL,
  `nombre_communaute` INT DEFAULT 0,
  `nombre_institution` INT DEFAULT 0,
  FOREIGN KEY (`tloh_id`) REFERENCES `tloh`(`id`) ON DELETE CASCADE,
  FOREIGN KEY (`maladie_id`) REFERENCES `maladies`(`id`)
);

-- Table des journaux d'activité
CREATE TABLE IF NOT EXISTS `journaux_activite` (
  `id` INT PRIMARY KEY AUTO_INCREMENT,
  `utilisateur_id` INT,
  `action` VARCHAR(200) NOT NULL,
  `details` TEXT,
  `date_action` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (`utilisateur_id`) REFERENCES `utilisateurs`(`id`)
);

-- Insertion des catégories de maladies
INSERT INTO `categories_maladies` (`nom_categorie`, `description`) VALUES
('tableau1', 'Maladies à déclaration obligatoire - Données hebdomadaires'),
('tableau2', 'Maladies sous surveillance spécifique'),
('tableau3', 'Événements sanitaires particuliers');

-- Insertion des maladies du Tableau 1
INSERT INTO `maladies` (`nom_maladie`, `categorie_id`, `collecte_cas`, `collecte_deces`, `collecte_notifie`, `collecte_isole`, `collecte_communaute`, `collecte_institution`) VALUES
('Méningite', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE),
('Rougeole', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE),
('Diarrhée sanguinolente', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE),
('Choléra', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE),
('Ictère fébrile', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE),
('Paralysie flasque aigüe (PFA)', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE),
('Tétanos néonatal (TNN)', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE),
('Paludisme simple total', 1, TRUE, FALSE, FALSE, FALSE, FALSE, FALSE),
('Paludisme simple des moins de 5 ans', 1, TRUE, FALSE, FALSE, FALSE, FALSE, FALSE),
('Paludisme grave total', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE),
('Paludisme grave des moins de 5 ans', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE),
('Dengue suspect', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE),
('Dengue probable', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE),
('Dengue confirmé', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE),
('COVID-19 confirmé', 1, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE);

-- Insertion des maladies du Tableau 2
INSERT INTO `maladies` (`nom_maladie`, `categorie_id`, `collecte_cas`, `collecte_deces`, `collecte_notifie`, `collecte_isole`, `collecte_communaute`, `collecte_institution`) VALUES
('Ver de Guinée', 2, FALSE, FALSE, TRUE, FALSE, FALSE, FALSE),
('Syndromes grippaux (SG)', 2, FALSE, FALSE, TRUE, TRUE, FALSE, FALSE),
('Infections respiratoires aigües sévères (IRAS)', 2, FALSE, FALSE, TRUE, TRUE, FALSE, FALSE);

-- Insertion des maladies du Tableau 3
INSERT INTO `maladies` (`nom_maladie`, `categorie_id`, `collecte_cas`, `collecte_deces`, `collecte_notifie`, `collecte_isole`, `collecte_communaute`, `collecte_institution`) VALUES
('Décès maternel', 3, FALSE, FALSE, FALSE, FALSE, TRUE, TRUE),
('Décès périnatal (≤ 7 jours)', 3, FALSE, FALSE, FALSE, FALSE, TRUE, TRUE),
('Mort-né', 3, FALSE, FALSE, FALSE, FALSE, TRUE, TRUE);

-- Insertion d'un utilisateur administrateur par défaut
-- Mot de passe: "admin123" haché avec SHA-256
INSERT INTO `utilisateurs` (`nom`, `prenoms`, `service`, `statut`, `identifiant`, `mot_de_passe`) VALUES
('Admin', 'System', 'Administration', 'Administrateur', 'admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9');

-- Insertion des numéros TLOH
-- Note: Cette procédure insère 53 numéros TLOH (S-01 à S-53)
DELIMITER //
CREATE PROCEDURE InsertTLOHNums()
BEGIN
  DECLARE i INT DEFAULT 1;
  WHILE i <= 53 DO
    INSERT IGNORE INTO `tloh` (`numero_tloh`, `annee`, `date_soumission`, `heure_soumission`, `date_debut`, `date_fin`, `service`)
    VALUES (CONCAT('S-', LPAD(i, 2, '0')), YEAR(CURDATE()), CURDATE(), CURTIME(), CURDATE(), CURDATE(), 'Médecine Générale');
    SET i = i + 1;
  END WHILE;
END //
DELIMITER ;

-- Appel de la procédure pour insérer les numéros TLOH
CALL InsertTLOHNums();

-- Suppression de la procédure après utilisation
DROP PROCEDURE IF EXISTS InsertTLOHNums;

-- Création des vues pour faciliter les requêtes

-- Vue pour les données complètes du Tableau 1
CREATE VIEW `vue_tableau1_complet` AS
SELECT 
  t.numero_tloh,
  t.annee,
  t.date_soumission,
  t.service,
  m.nom_maladie,
  d.nombre_cas,
  d.nombre_deces
FROM `donnees_tableau1` d
JOIN `tloh` t ON d.tloh_id = t.id
JOIN `maladies` m ON d.maladie_id = m.id
WHERE m.categorie_id = 1;

-- Vue pour les données complètes du Tableau 2
CREATE VIEW `vue_tableau2_complet` AS
SELECT 
  t.numero_tloh,
  t.annee,
  t.date_soumission,
  t.service,
  m.nom_maladie,
  d.nombre_notifie,
  d.nombre_isole
FROM `donnees_tableau2` d
JOIN `tloh` t ON d.tloh_id = t.id
JOIN `maladies` m ON d.maladie_id = m.id
WHERE m.categorie_id = 2;

-- Vue pour les données complètes du Tableau 3
CREATE VIEW `vue_tableau3_complet` AS
SELECT 
  t.numero_tloh,
  t.annee,
  t.date_soumission,
  t.service,
  m.nom_maladie,
  d.nombre_communaute,
  d.nombre_institution
FROM `donnees_tableau3` d
JOIN `tloh` t ON d.tloh_id = t.id
JOIN `maladies` m ON d.maladie_id = m.id
WHERE m.categorie_id = 3;

-- Vue pour les statistiques par service
CREATE VIEW `vue_statistiques_service` AS
SELECT 
  t.service,
  t.annee,
  m.nom_maladie,
  SUM(d1.nombre_cas) as total_cas,
  SUM(d1.nombre_deces) as total_deces
FROM `tloh` t
LEFT JOIN `donnees_tableau1` d1 ON t.id = d1.tloh_id
LEFT JOIN `maladies` m ON d1.maladie_id = m.id
GROUP BY t.service, t.annee, m.nom_maladie;

-- Création des index pour améliorer les performances
CREATE INDEX `idx_tloh_numero` ON `tloh`(`numero_tloh`);
CREATE INDEX `idx_tloh_annee` ON `tloh`(`annee`);
CREATE INDEX `idx_tloh_service` ON `tloh`(`service`);
CREATE INDEX `idx_donnees_tloh_id` ON `donnees_tableau1`(`tloh_id`);
CREATE INDEX `idx_donnees_maladie_id` ON `donnees_tableau1`(`maladie_id`);
CREATE INDEX `idx_utilisateurs_identifiant` ON `utilisateurs`(`identifiant`);
CREATE INDEX `idx_maladies_categorie` ON `maladies`(`categorie_id`);
CREATE INDEX `idx_maladies_nom` ON `maladies`(`nom_maladie`);

-- Création des triggers pour l'audit

-- Trigger pour journaliser les modifications des données
DELIMITER //
CREATE TRIGGER `trg_apres_insert_tloh`
AFTER INSERT ON `tloh`
FOR EACH ROW
BEGIN
  INSERT INTO `journaux_activite` (`utilisateur_id`, `action`, `details`)
  VALUES (NEW.utilisateur_id, 'Création TLOH', CONCAT('TLOH ', NEW.numero_tloh, ' créé pour l''année ', NEW.annee));
END //
DELIMITER ;

-- Trigger pour journaliser les modifications des utilisateurs
DELIMITER //
CREATE TRIGGER `trg_apres_insert_utilisateur`
AFTER INSERT ON `utilisateurs`
FOR EACH ROW
BEGIN
  INSERT INTO `journaux_activite` (`utilisateur_id`, `action`, `details`)
  VALUES (NEW.id, 'Création utilisateur', CONCAT('Utilisateur ', NEW.identifiant, ' créé'));
END //
DELIMITER ;

-- Procédure pour calculer les totaux par période
DELIMITER //
CREATE PROCEDURE `CalculerTotauxPeriode`(
  IN p_date_debut DATE,
  IN p_date_fin DATE,
  IN p_service VARCHAR(100)
)
BEGIN
  SELECT 
    m.nom_maladie,
    SUM(d.nombre_cas) as total_cas,
    SUM(d.nombre_deces) as total_deces
  FROM `donnees_tableau1` d
  JOIN `tloh` t ON d.tloh_id = t.id
  JOIN `maladies` m ON d.maladie_id = m.id
  WHERE t.date_soumission BETWEEN p_date_debut AND p_date_fin
    AND (p_service = 'Tous' OR t.service = p_service)
  GROUP BY m.nom_maladie;
END //
DELIMITER ;

-- Affichage du statut
SELECT 'Base de données créée avec succès!' as Message;
SELECT COUNT(*) as 'Nombre de maladies insérées' FROM `maladies`;
SELECT COUNT(*) as 'Nombre d\'utilisateurs' FROM `utilisateurs`;
SELECT COUNT(*) as 'Nombre de TLOH' FROM `tloh`;