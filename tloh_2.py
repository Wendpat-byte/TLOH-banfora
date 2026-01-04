import streamlit as st
import pandas as pd
import mysql.connector
from mysql.connector import Error
from datetime import datetime, date, time
import hashlib
import time as time_module

# Configuration de la page
st.set_page_config(
    page_title="Plateforme de gestion des données du TLOH du CHR de Banfora",
    layout="wide"
)

# Connexion à la base de données MySQL
def create_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",  
            password="",  # Laissez vide ou mettez votre mot de passe
            database="TLOH_CHR",
            charset="utf8mb4",
            use_unicode=True
        )
        return connection
    except Error as e:
        st.error(f"Erreur de connexion à la base de données: {e}")
        return None

# Fonction de hachage des mots de passe
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Authentification
def authenticate(username, password):
    # Vérification d'abord avec la base de données
    conn = create_connection()
    if conn:
        try:
            cursor = conn.cursor()
            password_hash = hash_password(password)
            cursor.execute("""
                SELECT id_utilisateur, nom, prenoms, service, statut, identifiant, mot_de_passe 
                FROM utilisateurs 
                WHERE identifiant = %s AND mot_de_passe = %s
            """, (username, password_hash))
            user = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if user:
                return user
        except Error as e:
            st.error(f"Erreur d'authentification: {e}")
    
    # Fallback pour les tests (à supprimer en production)
    if username == "admin" and password == "admin123":
        return [1, "Admin", "System", "Médecine Générale", "Administrateur", "admin", 
                "240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9"]
    
    return None

# Page d'authentification
def login_page():
    st.title("Plateforme de gestion des données du TLOH du CHR de Banfora")
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.container():
            st.subheader("Authentification")
            
            username = st.text_input("Identifiant", key="login_username")
            password = st.text_input("Mot de passe", type="password", key="login_password")
            
            if st.button("Se connecter", use_container_width=True):
                if username and password:
                    user = authenticate(username, password)
                    if user:
                        st.session_state['authenticated'] = True
                        st.session_state['user'] = user
                        st.session_state['user_id'] = user[0]
                        st.session_state['user_name'] = f"{user[1]} {user[2]}"
                        st.session_state['user_role'] = user[4]
                        st.session_state['user_service'] = user[3]
                        st.rerun()
                    else:
                        st.error("Identifiant ou mot de passe incorrect")
                else:
                    st.warning("Veuillez saisir l'identifiant et le mot de passe")

# Fonction pour vérifier les droits d'accès
def check_admin_access():
    """Vérifie si l'utilisateur actuel est administrateur"""
    if 'user_role' not in st.session_state:
        return False
    return st.session_state['user_role'] == 'Administrateur'

# Menu principal avec contrôle d'accès
def main_menu():
    st.sidebar.title(f"{st.session_state['user_name']}")
    st.sidebar.markdown(f"**Service:** {st.session_state.get('user_service', 'Non spécifié')}")
    st.sidebar.markdown(f"**Statut:** {st.session_state['user_role']}")
    st.sidebar.markdown("---")
    
    # Vérifier si l'utilisateur est administrateur
    is_admin = check_admin_access()
    
    # Menu de base pour tous les utilisateurs
    menu_options = {
        "Gestion des données": {
            "Nouvel enregistrement": "new_record",
            "Modifier des données": "edit_data"
        }
    }
    
    # Menu réservé aux administrateurs
    if is_admin:
        menu_options["Gestion des utilisateurs"] = {
            "Ajouter un utilisateur": "add_user",
            "Lister les utilisateurs": "list_users",
            "Supprimer un utilisateur": "delete_user"
        }
        menu_options["Gestion des maladies"] = {
            "Ajouter une maladie": "add_disease",
            "Lister les maladies": "list_diseases",
            "Supprimer une maladie": "delete_disease"
        }
    
    # Menu pour tous (mais avec contrôle d'accès dans les pages)
    menu_options["Visualisation des données"] = "view_data"
    
    # Afficher le menu
    for section, content in menu_options.items():
        with st.sidebar.expander(f"{section}", expanded=True):
            if isinstance(content, dict):
                for submenu, page in content.items():
                    if st.button(submenu, key=f"btn_{page}", use_container_width=True):
                        st.session_state['current_page'] = page
                        st.rerun()
            else:
                if st.button(section, key=f"btn_{content}", use_container_width=True):
                    st.session_state['current_page'] = content
                    st.rerun()
    
    st.sidebar.markdown("---")
    if st.sidebar.button("Déconnexion", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# ============================================
# FONCTIONS DE BASE DE DONNÉES RÉELLES
# ============================================

def get_maladies_by_category(categorie):
    conn = create_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        
        # Récupérer l'ID de la catégorie
        cursor.execute("SELECT id_categorie FROM categories_maladies WHERE id_categorie = %s", (categorie,))
        cat_result = cursor.fetchone()
        
        if not cat_result:
            cursor.close()
            conn.close()
            return []
        
        id_categorie = cat_result[0]
        
        # Récupérer les maladies de cette catégorie
        cursor.execute("""
            SELECT id_maladie, nom_maladie 
            FROM maladies 
            WHERE id_categorie = %s 
            ORDER BY nom_maladie
        """, (id_categorie,))
        
        maladies = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return [maladie[1] for maladie in maladies]  # Retourner seulement les noms
        
    except Error as e:
        st.error(f"Erreur lors de la récupération des maladies: {e}")
        return []

def get_all_diseases():
    conn = create_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT m.id_maladie, m.nom_maladie, c.id_categorie
            FROM maladies m
            JOIN categories_maladies c ON m.id_categorie = c.id_categorie
            ORDER BY c.id_categorie, m.nom_maladie
        """)
        
        maladies = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return maladies
        
    except Error as e:
        st.error(f"Erreur lors de la récupération des maladies: {e}")
        return []

def get_epidemiological_data(numero_tloh, annee):
    conn = create_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Récupérer les données du TLOH
        cursor.execute("""
            SELECT * FROM tloh 
            WHERE numero_tloh LIKE %s AND annee = %s
        """, (f"%{numero_tloh}%", annee))
        
        tloh_data = cursor.fetchall()
        
        if tloh_data:
            # Pour chaque TLOH, récupérer les données détaillées
            for tloh in tloh_data:
                # Récupérer les données par catégorie
                cursor.execute("""
                    SELECT cm.* 
                    FROM tloh_categories tc
                    JOIN categories_maladies cm ON tc.id_categorie = cm.id_categorie
                    WHERE tc.id_tloh = %s
                """, (tloh['id_tloh'],))
                
                categories_data = cursor.fetchall()
                tloh['categories'] = categories_data
        
        cursor.close()
        conn.close()
        
        return tloh_data if tloh_data else None
        
    except Error as e:
        st.error(f"Erreur lors de la récupération des données: {e}")
        return None

def get_user_by_id(identifiant):
    conn = create_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id_utilisateur, nom, prenoms, service, statut, identifiant 
            FROM utilisateurs 
            WHERE identifiant = %s
        """, (identifiant,))
        
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        return user
        
    except Error as e:
        st.error(f"Erreur lors de la recherche de l'utilisateur: {e}")
        return None

def get_all_users():
    conn = create_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id_utilisateur, nom, prenoms, service, statut, identifiant 
            FROM utilisateurs 
            ORDER BY nom, prenoms
        """)
        
        users = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return users
        
    except Error as e:
        st.error(f"Erreur lors de la récupération des utilisateurs: {e}")
        return []

def get_disease_by_name(nom_maladie):
    conn = create_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT m.id_maladie, m.nom_maladie, c.id_categorie
            FROM maladies m
            JOIN categories_maladies c ON m.id_categorie = c.id_categorie
            WHERE m.nom_maladie LIKE %s
        """, (f"%{nom_maladie}%",))
        
        disease = cursor.fetchone()
        cursor.close()
        conn.close()
        
        return disease
        
    except Error as e:
        st.error(f"Erreur lors de la recherche de la maladie: {e}")
        return None

def save_epidemiological_data(numero_tloh, annee, date_soumission, heure_soumission, date_debut, date_fin, service,
                            data_tableau1, data_tableau2, data_tableau3):
    conn = create_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # Vérifier si le TLOH existe déjà
        cursor.execute("SELECT id_tloh FROM tloh WHERE numero_tloh = %s", (numero_tloh,))
        existing_tloh = cursor.fetchone()
        
        if existing_tloh:
            st.error(f"Le TLOH {numero_tloh} existe déjà!")
            cursor.close()
            conn.close()
            return False
        
        # Insérer le TLOH
        cursor.execute("""
            INSERT INTO tloh (numero_tloh, annee, date_soumission, heure_soumission, 
                            date_debut, date_fin, service, id_utilisateur)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (numero_tloh, annee, date_soumission, heure_soumission, 
              date_debut, date_fin, service, st.session_state['user_id']))
        
        tloh_id = cursor.lastrowid
        
        # Sauvegarder les données par catégorie
        categories_data = [
            (1, data_tableau1),  # Tableau 1
            (2, data_tableau2),  # Tableau 2
            (3, data_tableau3)   # Tableau 3
        ]
        
        for categorie_id, data_list in categories_data:
            if data_list:
                # Calculer les totaux pour la catégorie
                cas_total = sum(item.get('cas', 0) for item in data_list)
                deces_total = sum(item.get('deces', 0) for item in data_list)
                notifie_total = sum(item.get('notifie', 0) for item in data_list)
                isole_total = sum(item.get('isole', 0) for item in data_list)
                communaute_total = sum(item.get('communaute', 0) for item in data_list)
                institution_total = sum(item.get('institution', 0) for item in data_list)
                
                # Insérer les données de la catégorie
                cursor.execute("""
                    INSERT INTO tloh_categories 
                    (id_tloh, id_categorie, cas, deces, notifie, isole, communaute, institution)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (tloh_id, categorie_id, cas_total, deces_total, notifie_total, 
                      isole_total, communaute_total, institution_total))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        st.success(f"Données enregistrées avec succès pour le TLOH {numero_tloh}!")
        return True
        
    except Error as e:
        conn.rollback()
        st.error(f"Erreur lors de l'enregistrement: {e}")
        return False

def add_user_to_db(nom, prenoms, service, statut, identifiant, mot_de_passe):
    conn = create_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # Vérifier si l'identifiant existe déjà
        cursor.execute("SELECT id_utilisateur FROM utilisateurs WHERE identifiant = %s", (identifiant,))
        if cursor.fetchone():
            st.error("Cet identifiant existe déjà!")
            cursor.close()
            conn.close()
            return False
        
        # Hacher le mot de passe
        mot_de_passe_hash = hash_password(mot_de_passe)
        
        # Insérer l'utilisateur
        cursor.execute("""
            INSERT INTO utilisateurs (nom, prenoms, service, statut, identifiant, mot_de_passe)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (nom, prenoms, service, statut, identifiant, mot_de_passe_hash))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        st.success(f"Utilisateur {nom} {prenoms} ajouté avec succès!")
        return True
        
    except Error as e:
        conn.rollback()
        st.error(f"Erreur lors de l'ajout de l'utilisateur: {e}")
        return False

def delete_user_from_db(user_id):
    conn = create_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # Vérifier si l'utilisateur a des TLOH associés
        cursor.execute("SELECT COUNT(*) FROM tloh WHERE id_utilisateur = %s", (user_id,))
        tloh_count = cursor.fetchone()[0]
        
        if tloh_count > 0:
            st.warning(f"Cet utilisateur a {tloh_count} TLOH(s) associé(s). La suppression n'est pas autorisée.")
            cursor.close()
            conn.close()
            return False
        
        # Supprimer l'utilisateur
        cursor.execute("DELETE FROM utilisateurs WHERE id_utilisateur = %s", (user_id,))
        
        if cursor.rowcount == 0:
            st.error("Utilisateur non trouvé!")
            cursor.close()
            conn.close()
            return False
        
        conn.commit()
        cursor.close()
        conn.close()
        
        st.success("Utilisateur supprimé avec succès!")
        return True
        
    except Error as e:
        conn.rollback()
        st.error(f"Erreur lors de la suppression: {e}")
        return False

def add_disease_to_db(nom_maladie, categorie_id):
    conn = create_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # Vérifier si la maladie existe déjà
        cursor.execute("SELECT id_maladie FROM maladies WHERE nom_maladie = %s", (nom_maladie,))
        if cursor.fetchone():
            st.error("Cette maladie existe déjà!")
            cursor.close()
            conn.close()
            return False
        
        # Vérifier si la catégorie existe
        cursor.execute("SELECT id_categorie FROM categories_maladies WHERE id_categorie = %s", (categorie_id,))
        if not cursor.fetchone():
            st.error("Catégorie invalide!")
            cursor.close()
            conn.close()
            return False
        
        # Insérer la maladie
        cursor.execute("""
            INSERT INTO maladies (nom_maladie, id_categorie)
            VALUES (%s, %s)
        """, (nom_maladie, categorie_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        st.success(f"Maladie '{nom_maladie}' ajoutée avec succès!")
        return True
        
    except Error as e:
        conn.rollback()
        st.error(f"Erreur lors de l'ajout de la maladie: {e}")
        return False

def delete_disease_from_db(disease_id):
    conn = create_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # Vérifier si la maladie est utilisée dans des TLOH
        # (À implémenter si vous avez une table de liaison)
        
        # Supprimer la maladie
        cursor.execute("DELETE FROM maladies WHERE id_maladie = %s", (disease_id,))
        
        if cursor.rowcount == 0:
            st.error("Maladie non trouvée!")
            cursor.close()
            conn.close()
            return False
        
        conn.commit()
        cursor.close()
        conn.close()
        
        st.success("Maladie supprimée avec succès!")
        return True
        
    except Error as e:
        conn.rollback()
        st.error(f"Erreur lors de la suppression: {e}")
        return False

def get_visualization_data(service, maladie, annee):
    conn = create_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Construire la requête dynamiquement
        query = """
            SELECT 
                t.numero_tloh,
                t.annee,
                t.service,
                t.date_debut,
                t.date_fin,
                tc.cas,
                tc.deces,
                tc.notifie,
                tc.isole,
                tc.communaute,
                tc.institution
            FROM tloh t
            LEFT JOIN tloh_categories tc ON t.id_tloh = tc.id_tloh
            LEFT JOIN categories_maladies cm ON tc.id_categorie = cm.id_categorie
            WHERE 1=1
        """
        
        params = []
        
        if service != "Tous":
            query += " AND t.service = %s"
            params.append(service)
        
        if annee:
            query += " AND t.annee = %s"
            params.append(annee)
        
        query += " ORDER BY t.date_debut DESC"
        
        cursor.execute(query, params)
        data = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return data if data else []
        
    except Error as e:
        st.error(f"Erreur lors de la récupération des données: {e}")
        return []

# ============================================
# PAGES DE L'APPLICATION AVEC CONTRÔLE D'ACCÈS
# ============================================

def new_record_page():
    st.title("Nouvel enregistrement")
    
    with st.form("nouvel_enregistrement", clear_on_submit=True):
        st.header("Informations générales")
        
        col1, col2 = st.columns(2)
        with col1:
            date_soumission = st.date_input("Date de soumission", datetime.now())
            heure_soumission = st.time_input("Heure de soumission", datetime.now().time())
            annee = st.number_input("Année", min_value=2000, max_value=2100, value=datetime.now().year)
            service = st.selectbox("Service", ["Pédiatrie", "Médecine Générale", "Urgences", "Gynéco-Obstétrique"])
        
        with col2:
            numero_tloh = st.text_input("Numéro TLOH", placeholder="Ex: S-01/2024")
            date_debut = st.date_input("Date de début")
            date_fin = st.date_input("Date de fin")
        
        st.markdown("---")
        st.header("Données épidémiologiques")
        
        # Tableau 1
        st.subheader("Tableau 1")
        maladies_tableau1 = get_maladies_by_category(1)
        data_tableau1 = []
        
        for maladie in maladies_tableau1:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.text(maladie)
            with col2:
                cas = st.number_input(f"Cas", min_value=0, value=0, key=f"cas_t1_{maladie}")
            with col3:
                deces = st.number_input(f"Décès", min_value=0, value=0, key=f"deces_t1_{maladie}")
            
            data_tableau1.append({
                'maladie': maladie,
                'cas': cas,
                'deces': deces
            })
        
        # Tableau 2
        st.subheader("Tableau 2")
        maladies_tableau2 = get_maladies_by_category(2)
        data_tableau2 = []
        
        for maladie in maladies_tableau2:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.text(maladie)
            with col2:
                notifie = st.number_input(f"Notifié", min_value=0, value=0, key=f"notifie_{maladie}")
            with col3:
                isole = st.number_input(f"Isolé", min_value=0, value=0, key=f"isole_{maladie}")
            data_tableau2.append({
                'maladie': maladie,
                'notifie': notifie,
                'isole': isole
            })
        
        # Tableau 3
        st.subheader("Tableau 3")
        maladies_tableau3 = get_maladies_by_category(3)
        data_tableau3 = []
        
        for maladie in maladies_tableau3:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.text(maladie)
            with col2:
                communaute = st.number_input(f"Communauté", min_value=0, value=0, key=f"comm_{maladie}")
            with col3:
                institution = st.number_input(f"Institution", min_value=0, value=0, key=f"inst_{maladie}")
            data_tableau3.append({
                'maladie': maladie,
                'communaute': communaute,
                'institution': institution
            })
        
        col_submit1, col_submit2 = st.columns(2)
        with col_submit1:
            submit_button = st.form_submit_button("Enregistrer", use_container_width=True)
        with col_submit2:
            cancel_button = st.form_submit_button("Annuler", use_container_width=True)
        
        if submit_button:
            if not numero_tloh:
                st.error("Le numéro TLOH est obligatoire")
            elif date_fin < date_debut:
                st.error("La date de fin doit être postérieure à la date de début")
            else:
                # Sauvegarder les données
                if save_epidemiological_data(numero_tloh, annee, date_soumission, heure_soumission, 
                                           date_debut, date_fin, service,
                                           data_tableau1, data_tableau2, data_tableau3):
                    time_module.sleep(1)
                    st.rerun()

def edit_data_page():
    st.title("Modifier des données")
    
    col1, col2 = st.columns(2)
    with col1:
        numero_tloh = st.text_input("Numéro TLOH", placeholder="Ex: S-01")
    with col2:
        annee = st.number_input("Année", min_value=2000, max_value=2100, value=datetime.now().year)
    
    if st.button("Rechercher", use_container_width=True):
        data = get_epidemiological_data(numero_tloh, annee)
        if data:
            st.session_state['edit_data'] = data
            st.success(f"{len(data)} enregistrement(s) trouvé(s)!")
        else:
            st.warning("Aucune donnée trouvée pour ces critères")

def add_user_page():
    # Vérifier l'accès administrateur
    if not check_admin_access():
        st.error(" Accès refusé : Cette fonctionnalité est réservée aux administrateurs.")
        st.info("Veuillez contacter un administrateur pour accéder à cette fonctionnalité.")
        return
    
    st.title("Ajouter un utilisateur")
    
    with st.form("add_user_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            nom = st.text_input("Nom*")
            prenoms = st.text_input("Prénoms*")
            service = st.selectbox("Service*", ["Maternité", "Urgence", "Médecine générale", 
                                              "Pédiatrie", "SPIH", "Administration"])
        
        with col2:
            statut = st.selectbox("Statut*", ["Administrateur", "Surveillant"])
            identifiant = st.text_input("Identifiant*")
            mot_de_passe = st.text_input("Mot de passe*", type="password")
            confirmer_mdp = st.text_input("Confirmer mot de passe*", type="password")
        
        st.caption("* Champs obligatoires")
        
        col_submit1, col_submit2 = st.columns(2)
        with col_submit1:
            submit_button = st.form_submit_button("Enregistrer", use_container_width=True)
        with col_submit2:
            cancel_button = st.form_submit_button("Annuler", use_container_width=True)
        
        if submit_button:
            if not all([nom, prenoms, service, statut, identifiant, mot_de_passe]):
                st.error("Tous les champs obligatoires doivent être remplis")
            elif mot_de_passe != confirmer_mdp:
                st.error("Les mots de passe ne correspondent pas")
            elif len(mot_de_passe) < 6:
                st.error("Le mot de passe doit contenir au moins 6 caractères")
            else:
                if add_user_to_db(nom, prenoms, service, statut, identifiant, mot_de_passe):
                    time_module.sleep(1)
                    st.rerun()

def list_users_page():
    # Vérifier l'accès administrateur
    if not check_admin_access():
        st.error(" Accès refusé : Cette fonctionnalité est réservée aux administrateurs.")
        st.info("Veuillez contacter un administrateur pour accéder à cette fonctionnalité.")
        return
    
    st.title("Liste des utilisateurs")
    
    users = get_all_users()
    
    if users:
        # Créer un DataFrame pour l'affichage
        df = pd.DataFrame(users, columns=['ID', 'Nom', 'Prénoms', 'Service', 'Statut', 'Identifiant'])
        
        # Afficher le tableau
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Statistiques
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total utilisateurs", len(users))
        with col2:
            admin_count = len([u for u in users if u[4] == 'Administrateur'])
            st.metric("Administrateurs", admin_count)
        with col3:
            surveillant_count = len([u for u in users if u[4] == 'Surveillant'])
            st.metric("Surveillants", surveillant_count)
        
        # Option d'export
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Exporter en CSV",
            data=csv,
            file_name=f"utilisateurs_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    else:
        st.info("Aucun utilisateur trouvé dans la base de données.")

def delete_user_page():
    # Vérifier l'accès administrateur
    if not check_admin_access():
        st.error("Accès refusé : Cette fonctionnalité est réservée aux administrateurs.")
        st.info("Veuillez contacter un administrateur pour accéder à cette fonctionnalité.")
        return
    
    st.title("Supprimer un utilisateur")
    
    st.info("Recherchez d'abord l'utilisateur par son identifiant")
    
    identifiant = st.text_input("Identifiant de l'utilisateur")
    
    if st.button("Rechercher", use_container_width=True):
        user = get_user_by_id(identifiant)
        if user:
            st.session_state['user_to_delete'] = user
            st.success(f"Utilisateur trouvé: {user[1]} {user[2]}")
        else:
            st.warning("Utilisateur non trouvé")
    
    if 'user_to_delete' in st.session_state:
        user = st.session_state['user_to_delete']
        
        st.subheader("Informations de l'utilisateur")
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**Nom:** {user[1]}")
            st.info(f"**Prénoms:** {user[2]}")
        with col2:
            st.info(f"**Service:** {user[3]}")
            st.info(f"**Statut:** {user[4]}")
        
        st.warning("**Attention:** Cette action est irréversible!")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Confirmer la suppression", use_container_width=True, type="primary"):
                if delete_user_from_db(user[0]):
                    del st.session_state['user_to_delete']
                    time_module.sleep(1)
                    st.rerun()
        with col2:
            if st.button("Annuler", use_container_width=True):
                del st.session_state['user_to_delete']
                st.rerun()

def add_disease_page():
    # Vérifier l'accès administrateur
    if not check_admin_access():
        st.error("Accès refusé : Cette fonctionnalité est réservée aux administrateurs.")
        st.info("Veuillez contacter un administrateur pour accéder à cette fonctionnalité.")
        return
    
    st.title("Ajouter une maladie")
    
    with st.form("add_disease_form", clear_on_submit=True):
        nom_maladie = st.text_input("Nom de la maladie*")
        categorie = st.selectbox("Catégorie*", 
                               [(1, "Tableau 1"), (2, "Tableau 2"), (3, "Tableau 3")],
                               format_func=lambda x: x[1])
        
        st.caption("* Champs obligatoires")
        
        col_submit1, col_submit2 = st.columns(2)
        with col_submit1:
            submit_button = st.form_submit_button("Enregistrer", use_container_width=True)
        with col_submit2:
            cancel_button = st.form_submit_button("Annuler", use_container_width=True)
        
        if submit_button and nom_maladie:
            if add_disease_to_db(nom_maladie, categorie[0]):
                time_module.sleep(1)
                st.rerun()

def list_diseases_page():
    # Vérifier l'accès administrateur
    if not check_admin_access():
        st.error("Accès refusé : Cette fonctionnalité est réservée aux administrateurs.")
        st.info("Veuillez contacter un administrateur pour accéder à cette fonctionnalité.")
        return
    
    st.title("Liste des maladies")
    
    diseases = get_all_diseases()
    
    if diseases:
        # Créer un DataFrame pour l'affichage
        df = pd.DataFrame(diseases, columns=['ID', 'Maladie', 'Catégorie'])
        
        # Mapper les catégories
        categorie_map = {1: "Tableau 1", 2: "Tableau 2", 3: "Tableau 3"}
        df['Catégorie'] = df['Catégorie'].map(categorie_map)
        
        # Afficher le tableau avec filtres
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Statistiques par catégorie
        st.subheader("Statistiques par catégorie")
        stats = df['Catégorie'].value_counts()
        
        cols = st.columns(len(stats))
        for idx, (categorie, count) in enumerate(stats.items()):
            with cols[idx]:
                st.metric(categorie, count)
        
        # Option d'export
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Exporter en CSV",
            data=csv,
            file_name=f"maladies_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    else:
        st.info("Aucune maladie trouvée dans la base de données.")

def delete_disease_page():
    # Vérifier l'accès administrateur
    if not check_admin_access():
        st.error("Accès refusé : Cette fonctionnalité est réservée aux administrateurs.")
        st.info("Veuillez contacter un administrateur pour accéder à cette fonctionnalité.")
        return
    
    st.title("Supprimer une maladie")
    
    st.info("Recherchez d'abord la maladie par son nom")
    
    nom_maladie = st.text_input("Nom de la maladie")
    
    if st.button("Rechercher", use_container_width=True):
        maladie = get_disease_by_name(nom_maladie)
        if maladie:
            st.session_state['disease_to_delete'] = maladie
            st.success(f"Maladie trouvée: {maladie[1]}")
        else:
            st.warning("Maladie non trouvée")
    
    if 'disease_to_delete' in st.session_state:
        maladie = st.session_state['disease_to_delete']
        
        st.subheader("Informations de la maladie")
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**Nom:** {maladie[1]}")
        with col2:
            categorie_map = {1: "Tableau 1", 2: "Tableau 2", 3: "Tableau 3"}
            st.info(f"**Catégorie:** {categorie_map.get(maladie[2], 'Inconnue')}")
        
        st.warning("**Attention:** Cette action est irréversible!")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Confirmer la suppression", use_container_width=True, type="primary"):
                if delete_disease_from_db(maladie[0]):
                    del st.session_state['disease_to_delete']
                    time_module.sleep(1)
                    st.rerun()
        with col2:
            if st.button("Annuler", use_container_width=True):
                del st.session_state['disease_to_delete']
                st.rerun()

def view_data_page():
    # Vérifier l'accès administrateur
    if not check_admin_access():
        st.error("⛔ Accès refusé : Cette fonctionnalité est réservée aux administrateurs.")
        st.info("Veuillez contacter un administrateur pour accéder à cette fonctionnalité.")
        return
    
    st.title("Visualisation des données")
    
    # Filtres
    col1, col2, col3 = st.columns(3)
    with col1:
        service = st.selectbox("Service", ["Tous", "Pédiatrie", "Médecine Générale", 
                                         "Urgences", "Gynéco-Obstétrique"])
    with col2:
        annee = st.selectbox("Année", ["Toutes"] + list(range(2020, datetime.now().year + 1)))
    with col3:
        # Récupérer les maladies disponibles
        diseases = get_all_diseases()
        maladie_options = ["Toutes"] + [d[1] for d in diseases]
        maladie = st.selectbox("Maladie", maladie_options)
    
    if st.button("Afficher les données", use_container_width=True):
        # Récupérer les données avec les filtres
        service_filter = None if service == "Tous" else service
        annee_filter = None if annee == "Toutes" else int(annee)
        
        data = get_visualization_data(service_filter, maladie, annee_filter)
        
        if data:
            # Créer un DataFrame
            df = pd.DataFrame(data)
            
            # Afficher le tableau
            st.dataframe(df, use_container_width=True)
            
            # Calculer les totaux
            total_cas = df['cas'].sum() if 'cas' in df.columns else 0
            total_deces = df['deces'].sum() if 'deces' in df.columns else 0
            
            # Afficher les statistiques
            st.subheader("Statistiques")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total des cas", total_cas)
            with col2:
                st.metric("Total des décès", total_deces)
            
            # Graphiques
            st.subheader("Visualisations")
            if len(df) > 0 and 'service' in df.columns:
                # Graphique par service
                chart_data = df.groupby('service').agg({'cas': 'sum'}).reset_index()
                st.bar_chart(chart_data.set_index('service'))
            
            # Option d'export
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Télécharger en CSV",
                data=csv,
                file_name=f"donnees_sanitaires_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        else:
            st.info("Aucune donnée trouvée pour les critères sélectionnés.")

def reports_page():
    # Vérifier l'accès administrateur
    if not check_admin_access():
        st.error("Accès refusé : Cette fonctionnalité est réservée aux administrateurs.")
        st.info("Veuillez contacter un administrateur pour accéder à cette fonctionnalité.")
        return
    
    st.title("Rapports et statistiques")
    st.info("Page des rapports - À développer")

# ============================================
# POINT D'ENTRÉE PRINCIPAL
# ============================================

def main():
    # Initialiser l'état de session
    if 'authenticated' not in st.session_state:
        st.session_state['authenticated'] = False
    if 'current_page' not in st.session_state:
        st.session_state['current_page'] = 'new_record'
    
    # Afficher la page d'authentification ou le menu principal
    if not st.session_state['authenticated']:
        login_page()
    else:
        main_menu()
        
        # Afficher la page courante
        pages = {
            'new_record': new_record_page,
            'edit_data': edit_data_page,
            'add_user': add_user_page,
            'list_users': list_users_page,
            'delete_user': delete_user_page,
            'add_disease': add_disease_page,
            'list_diseases': list_diseases_page,
            'delete_disease': delete_disease_page,
            'view_data': view_data_page,
            'reports': reports_page
        }
        
        current_page = st.session_state.get('current_page', 'new_record')
        if current_page in pages:
            pages[current_page]()
        else:
            new_record_page()

if __name__ == "__main__":
    main()