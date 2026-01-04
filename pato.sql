-- MySQL Workbench Forward Engineering

SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

-- -----------------------------------------------------
-- Schema mydb
-- -----------------------------------------------------

-- -----------------------------------------------------
-- Schema mydb
-- -----------------------------------------------------
CREATE SCHEMA IF NOT EXISTS `mydb` DEFAULT CHARACTER SET utf8 ;
USE `mydb` ;

-- -----------------------------------------------------
-- Table `mydb`.`Indicateur`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`Indicateur` (
  `idIndicateur` INT GENERATED ALWAYS AS () VIRTUAL,
  `nom` VARCHAR(45) NOT NULL,
  `type` VARCHAR(45) NULL,
  PRIMARY KEY (`idIndicateur`),
  UNIQUE INDEX `idIndicateur_UNIQUE` (`idIndicateur` ASC) VISIBLE,
  UNIQUE INDEX `nom_UNIQUE` (`nom` ASC) VISIBLE)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Table `mydb`.`Utilisateur`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`Utilisateur` (
  `idUtilisateur` INT NOT NULL AUTO_INCREMENT,
  `nom` VARCHAR(45) NOT NULL,
  `prénom` VARCHAR(45) NOT NULL,
  `identifiant` VARCHAR(45) NOT NULL,
  `mot de passe` VARCHAR(45) NOT NULL,
  `statut` VARCHAR(45) NOT NULL,
  PRIMARY KEY (`idUtilisateur`))
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Table `mydb`.`Enregistrement`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`Enregistrement` (
  `idEnregistrement` INT GENERATED ALWAYS AS () VIRTUAL,
  `numéro TLOH` INT NOT NULL,
  `date de début` DATE NOT NULL,
  `date de fin` DATE NOT NULL,
  `institution` INT NOT NULL,
  `date d'enregistrement` DATE NOT NULL,
  `communauté` INT NOT NULL,
  `notifié` INT NOT NULL,
  `décès` INT NOT NULL,
  `cas` INT NOT NULL,
  `isolé` INT NOT NULL,
  `service` VARCHAR(45) NOT NULL,
  `Utilisateur_idUtilisateur` INT NOT NULL,
  `Indicateur_idIndicateur` INT NOT NULL,
  PRIMARY KEY (`idEnregistrement`, `Utilisateur_idUtilisateur`, `Indicateur_idIndicateur`),
  UNIQUE INDEX `idEnregistrement_UNIQUE` (`idEnregistrement` ASC) VISIBLE,
  INDEX `fk_Enregistrement_Utilisateur_idx` (`Utilisateur_idUtilisateur` ASC) VISIBLE,
  INDEX `fk_Enregistrement_Indicateur1_idx` (`Indicateur_idIndicateur` ASC) VISIBLE,
  CONSTRAINT `fk_Enregistrement_Utilisateur`
    FOREIGN KEY (`Utilisateur_idUtilisateur`)
    REFERENCES `mydb`.`Utilisateur` (`idUtilisateur`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION,
  CONSTRAINT `fk_Enregistrement_Indicateur1`
    FOREIGN KEY (`Indicateur_idIndicateur`)
    REFERENCES `mydb`.`Indicateur` (`idIndicateur`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION)
ENGINE = InnoDB;


SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;

-- -----------------------------------------------------
-- Data for table `mydb`.`Indicateur`
-- -----------------------------------------------------
START TRANSACTION;
USE `mydb`;
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (1, 'COVID-19 confirmé', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (2, 'Dengue confirmé', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (3, 'Dengue probable', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (4, 'Dengue suspect', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (5, 'Paludisme grave des moins de 5 ans', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (6, 'Paludisme grave total', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (7, 'Paludisme simple des moins de 5 ans', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (8, 'Paludisme simple total', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (9, 'Tétanos néonatal ', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (10, 'Paralysie flasque aigüe ', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (11, 'Ictère fébrile', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (12, 'Choléra', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (13, 'Diarrhée sanguinolente', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (14, 'Rougeole', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (15, 'Méningite', 'Maladie endémique');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (16, 'Ver de Guinée', 'Maladies Tropicales Négligées');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (17, 'Syndromes grippaux ', 'Maladies Tropicales Négligées');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (18, 'Infections respiratoires aigües sévères', 'Maladies Tropicales Négligées');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (19, 'Mort-né', 'Décès');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (20, 'Décès périnatal', 'Décès');
INSERT INTO `mydb`.`Indicateur` (`idIndicateur`, `nom`, `type`) VALUES (21, 'Décès maternel', 'Décès');

COMMIT;


-- -----------------------------------------------------
-- Data for table `mydb`.`Utilisateur`
-- -----------------------------------------------------
START TRANSACTION;
USE `mydb`;
INSERT INTO `mydb`.`Utilisateur` (`idUtilisateur`, `nom`, `prénom`, `identifiant`, `mot de passe`, `statut`) VALUES (1, 'sawadogo', 'paterne', 'pato', 'saw10', 'Administrateur');

COMMIT;

