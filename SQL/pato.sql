-- MySQL Workbench Forward Engineering

SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

-- -----------------------------------------------------
-- Schema mydb
-- -----------------------------------------------------
CREATE SCHEMA IF NOT EXISTS `mydb` DEFAULT CHARACTER SET utf8mb4 ;
USE `mydb` ;

-- -----------------------------------------------------
-- Table `Indicateur`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `Indicateur` (
  `idIndicateur` INT NOT NULL AUTO_INCREMENT,
  `nom` VARCHAR(100) NOT NULL,
  `type` VARCHAR(50) NOT NULL,
  PRIMARY KEY (`idIndicateur`),
  UNIQUE KEY `nom_UNIQUE` (`nom`)
) ENGINE = InnoDB;

-- -----------------------------------------------------
-- Table `Utilisateur`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `Utilisateur` (
  `idUtilisateur` INT NOT NULL AUTO_INCREMENT,
  `nom` VARCHAR(100) NOT NULL,
  `prenom` VARCHAR(100) NOT NULL,
  `identifiant` VARCHAR(50) NOT NULL UNIQUE,
  `mot_de_passe` VARCHAR(255) NOT NULL,
  `statut` ENUM('Administrateur','Surveillant') NOT NULL,
  PRIMARY KEY (`idUtilisateur`)
) ENGINE = InnoDB;

-- -----------------------------------------------------
-- Table `Enregistrement`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `Enregistrement` (
  `idEnregistrement` INT NOT NULL AUTO_INCREMENT,
  `numero_TLOH` VARCHAR(50) NOT NULL,
  `date_debut` DATE NOT NULL,
  `date_fin` DATE NOT NULL,
  `institution` INT NOT NULL,
  `date_enregistrement` DATE NOT NULL,
  `communaute` INT DEFAULT 0,
  `notifie` INT DEFAULT 0,
  `deces` INT DEFAULT 0,
  `cas` INT DEFAULT 0,
  `isole` INT DEFAULT 0,
  `service` VARCHAR(100) NOT NULL,
  `Utilisateur_idUtilisateur` INT NOT NULL,
  `Indicateur_idIndicateur` INT NOT NULL,
  PRIMARY KEY (`idEnregistrement`),
  FOREIGN KEY (`Utilisateur_idUtilisateur`) REFERENCES `Utilisateur` (`idUtilisateur`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (`Indicateur_idIndicateur`) REFERENCES `Indicateur` (`idIndicateur`)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE = InnoDB;

SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;

-- -----------------------------------------------------
-- Data for table `Indicateur`
-- -----------------------------------------------------
START TRANSACTION;
INSERT INTO `Indicateur` (`nom`, `type`) VALUES 
('COVID-19 confirmé', 'Maladie endemique'),
('Dengue confirmé', 'Maladie endemique'),
('Dengue probable', 'Maladie endemique'),
('Dengue suspect', 'Maladie endemique'),
('Paludisme grave des moins de 5 ans', 'Maladie endemique'),
('Paludisme grave total', 'Maladie endemique'),
('Paludisme simple des moins de 5 ans', 'Maladie endemique'),
('Paludisme simple total', 'Maladie endemique'),
('Tétanos néonatal', 'Maladie endemique'),
('Paralysie flasque aigüe', 'Maladie endemique'),
('Ictère fébrile', 'Maladie endemique'),
('Choléra', 'Maladie endemique'),
('Diarrhée sanguinolente', 'Maladie endemique'),
('Rougeole', 'Maladie endemique'),
('Méningite', 'Maladie endemique'),
('Ver de Guinée', 'Syndrome sous surveillance'),
('Syndromes grippaux', 'Syndrome sous surveillance'),
('Infections respiratoires aigües sévères', 'Syndrome sous surveillance'),
('Mort-né', 'Deces'),
('Décès périnatal', 'Deces'),
('Décès maternel', 'Deces');
COMMIT;

-- -----------------------------------------------------
-- Data for table `Utilisateur`
-- -----------------------------------------------------
START TRANSACTION;
INSERT INTO `Utilisateur` (`nom`, `prenom`, `identifiant`, `mot_de_passe`, `statut`) 
VALUES ('sawadogo', 'paterne', 'pato', 'saw10', 'Administrateur');
COMMIT;
