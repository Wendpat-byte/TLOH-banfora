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
            password="", 
            database="TLOH CHR"
        )
        return connection
    except Error as e:
        st.error(f"Erreur de connexion à la base de données: {e}")
        return None

# Fonction de hachage des mots de passe
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Authentification (version temporaire sans base de données)
def authenticate(username, password):
    # Identifiants temporaires pour les tests
    if username == "pat10" and password == "pat10":
        # Retourner un utilisateur fictif
        return [1, "Admin", "Test", "Tous", "Administrateur", "pat10", hash_password("pat10")]
    
    # Si la base de données est disponible, essayer de s'y connecter
    conn = create_connection()
    if conn:
        cursor = conn.cursor()
        password_hash = hash_password(password)
        cursor.execute("SELECT * FROM utilisateurs WHERE identifiant = %s AND mot_de_passe = %s", 
                      (username, password_hash))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user
    
    return None

# Page d'authentification
def login_page():
    st.title("Plateforme de gestion des données du TLOH du CHR de Banfora")
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.container():
            st.subheader("Authentification")
            
            username = st.text_input("Identifiant", key="login_username", value="pat10")
            password = st.text_input("Mot de passe", type="password", key="login_password", value="pat10")
            
            if st.button("Se connecter", use_container_width=True):
                if username and password:
                    user = authenticate(username, password)
                    if user:
                        st.session_state['authenticated'] = True
                        st.session_state['user'] = user
                        st.session_state['user_id'] = user[0]
                        st.session_state['user_name'] = f"{user[1]} {user[2]}"
                        st.session_state['user_role'] = user[4]
                        st.rerun()
                    else:
                        st.error("Identifiant ou mot de passe incorrect")
                else:
                    st.warning("Veuillez saisir l'identifiant et le mot de passe")

# Menu principal
def main_menu():
    st.sidebar.title(f"{st.session_state['user_name']}")
    st.sidebar.markdown(f"**Statut:** {st.session_state['user_role']}")
    st.sidebar.markdown("---")
    
    menu_options = {
        "Gestion des données": {
            "Nouvel enregistrement": "new_record",
            "Modifier des données": "edit_data"
        },
        "Gestion des utilisateurs": {
            "Ajouter un utilisateur": "add_user",
            "Supprimer un utilisateur": "delete_user"
        },
        "Gestion des maladies": {
            "Ajouter une maladie": "add_disease",
            "Supprimer une maladie": "delete_disease"
        },
        "Visualisation des données": "view_data"
    }
    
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

# Fonctions utilitaires pour la base de données
def get_maladies_by_category(categorie):
    # Données temporaires pour les tests
    maladies_par_categorie = {
        'tableau1': [
            'Méningite', 'Rougeole', 'Diarrhée sanguinolente', 'Choléra', 'Ictère fébrile',
            'Paralysie flasque aigüe (PFA)', 'Tétanos néonatal (TNN)', 'Paludisme simple total',
            'Paludisme simple des moins de 5 ans', 'Paludisme grave total', 'Paludisme grave des moins de 5 ans',
            'Dengue suspect', 'Dengue probable', 'Dengue confirmé', 'COVID-19 confirmé'
        ],
        'tableau2': [
            'Ver de Guinée', 'Syndromes grippaux (SG)', 'Infections respiratoires aigües sévères (IRAS)'
        ],
        'tableau3': [
            'Décès maternel', 'Décès périnatal (≤ 7 jours)', 'Mort-né'
        ]
    }
    
    return maladies_par_categorie.get(categorie, [])

def get_all_diseases():
    # Données temporaires pour les tests
    maladies = []
    categories = ['tableau1', 'tableau2', 'tableau3']
    
    for categorie in categories:
        maladies_list = get_maladies_by_category(categorie)
        for i, maladie in enumerate(maladies_list):
            maladies.append((i + 1, maladie, categorie))
    
    return maladies

def get_epidemiological_data(numero_tloh, annee):
    # Fonction temporaire - retourne des données fictives
    st.info(f"Recherche de données pour TLOH: {numero_tloh}, Année: {annee}")
    st.warning("La base de données n'est pas encore disponible. Cette fonctionnalité sera opérationnelle après la création de la base de données.")
    return None

def get_user_by_id(identifiant):
    st.warning("La base de données n'est pas encore disponible. Cette fonctionnalité sera opérationnelle après la création de la base de données.")
    return None

def get_disease_by_name(nom_maladie):
    st.warning("La base de données n'est pas encore disponible. Cette fonctionnalité sera opérationnelle après la création de la base de données.")
    return None

def get_visualization_data(service, maladie, annee):
    st.warning("La base de données n'est pas encore disponible. Cette fonctionnalité sera opérationnelle après la création de la base de données.")
    return None

def save_epidemiological_data(numero_tloh, annee, date_soumission, heure_soumission, date_debut, date_fin, service,
                            data_tableau1, data_tableau2, data_tableau3):
    st.success("Données simulées - Enregistrement réussi!")
    st.info("Note: En mode test, les données ne sont pas réellement sauvegardées.")
    st.info(f"Données enregistrées pour: TLOH {numero_tloh}, Service {service}, Année {annee}")
    time_module.sleep(2)
    return True

def add_user_to_db(nom, prenoms, service, statut, identifiant, mot_de_passe):
    st.success(f"Utilisateur {nom} {prenoms} ajouté avec succès (simulation)!")
    st.info("Note: En mode test, l'utilisateur n'est pas réellement ajouté à la base de données.")
    time_module.sleep(2)
    return True

def delete_user_from_db(user_id):
    st.success("Utilisateur supprimé avec succès (simulation)!")
    st.info("Note: En mode test, l'utilisateur n'est pas réellement supprimé.")
    time_module.sleep(2)
    return True

def add_disease_to_db(nom_maladie, categorie):
    st.success(f"Maladie '{nom_maladie}' ajoutée avec succès (simulation)!")
    st.info("Note: En mode test, la maladie n'est pas réellement ajoutée à la base de données.")
    time_module.sleep(2)
    return True

def delete_disease_from_db(disease_id):
    st.success("Maladie supprimée avec succès (simulation)!")
    st.info("Note: En mode test, la maladie n'est pas réellement supprimée.")
    time_module.sleep(2)
    return True

# Page: Nouvel enregistrement
def new_record_page():
    st.title("Nouvel enregistrement")
    
    with st.form("nouvel_enregistrement"):
        st.header("Informations générales")
        
        col1, col2 = st.columns(2)
        with col1:
            date_soumission = st.date_input("Date de soumission", datetime.now())
            heure_soumission = st.time_input("Heure de soumission", datetime.now().time())
            annee = st.number_input("Année", min_value=2000, max_value=2100, value=datetime.now().year)
            service = st.selectbox("Service", ["Pédiatrie", "Médecine Générale", "Urgences", "Gynéco-Obstétrique"])
        
        with col2:
            numero_tloh = st.selectbox("Numéro TLOH", [f"S-{str(i).zfill(2)}" for i in range(1, 54)])
            date_debut = st.date_input("Date de début")
            date_fin = st.date_input("Date de fin")
        
        st.markdown("---")
        st.header("Données épidémiologiques")
        
        # Tableau 1
        st.subheader("Tableau 1")
        maladies_tableau1 = get_maladies_by_category('tableau1')
        data_tableau1 = []
        
        # Définir les maladies pour lesquelles les décès ne sont pas applicables
        maladies_sans_deces = ['Paludisme simple total', 'Paludisme simple des moins de 5 ans']
        
        for maladie in maladies_tableau1:
            masquer_deces = maladie in maladies_sans_deces
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.text(maladie)
            with col2:
                cas = st.number_input(f"Cas {maladie}", min_value=0, value=0, key=f"cas_t1_{maladie}")
            with col3:
                if masquer_deces:
                    # Utiliser un placeholder au lieu d'un champ de saisie
                    st.markdown("<div style='height: 38px; display: flex; align-items: center; color: #666;'>—</div>", 
                               unsafe_allow_html=True)
                    deces = 0
                else:
                    deces = st.number_input(f"Décès {maladie}", min_value=0, value=0, key=f"deces_t1_{maladie}")
            
            data_tableau1.append({
                'maladie': maladie,
                'cas': cas,
                'deces': deces
            })
        
        # Tableau 2
        st.subheader("Tableau 2")
        maladies_tableau2 = get_maladies_by_category('tableau2')
        data_tableau2 = []
        
        for maladie in maladies_tableau2:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.text(maladie)
            with col2:
                notifie = st.number_input(f"Notifié {maladie}", min_value=0, value=0, key=f"notifie_{maladie}")
            with col3:
                isole = st.number_input(f"Isolé {maladie}", min_value=0, value=0, key=f"isole_{maladie}")
            data_tableau2.append({
                'maladie': maladie,
                'notifie': notifie,
                'isole': isole
            })
        
        # Tableau 3
        st.subheader("Tableau 3")
        maladies_tableau3 = get_maladies_by_category('tableau3')
        data_tableau3 = []
        
        for maladie in maladies_tableau3:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.text(maladie)
            with col2:
                communaute = st.number_input(f"Communauté {maladie}", min_value=0, value=0, key=f"comm_{maladie}")
            with col3:
                institution = st.number_input(f"Institution {maladie}", min_value=0, value=0, key=f"inst_{maladie}")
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
            # Sauvegarder les données
            if save_epidemiological_data(numero_tloh, annee, date_soumission, heure_soumission, date_debut, date_fin, service,
                                       data_tableau1, data_tableau2, data_tableau3):
                st.rerun()

# Page: Modifier des données
def edit_data_page():
    st.title("Modifier des données")
    
    st.info("Mode test - Fonctionnalité limitée")
    
    col1, col2 = st.columns(2)
    with col1:
        numero_tloh = st.selectbox("Numéro TLOH", [f"S-{str(i).zfill(2)}" for i in range(1, 54)])
    with col2:
        annee = st.number_input("Année", min_value=2000, max_value=2100, value=datetime.now().year)
    
    if st.button("Rechercher", use_container_width=True):
        # Récupérer les données existantes
        data = get_epidemiological_data(numero_tloh, annee)
        if data:
            st.session_state['edit_data'] = data
            st.success("Données trouvées!")
        else:
            st.warning("Aucune donnée trouvée pour ces critères")
    
    if 'edit_data' in st.session_state:
        # Afficher le formulaire de modification
        st.subheader("Modifier les données")
        st.info("Fonctionnalité de modification à implémenter après la création de la base de données")

# Page: Ajouter un utilisateur
def add_user_page():
    st.title("Ajouter un utilisateur")
    
    st.info("Mode test - Les utilisateurs ne sont pas réellement sauvegardés")
    
    with st.form("add_user_form"):
        col1, col2 = st.columns(2)
        with col1:
            nom = st.text_input("Nom")
            prenoms = st.text_input("Prénoms")
            service = st.selectbox("Service", ["Maternité", "Urgence", "Médecine générale", "Pédiatrie", "SPIH"])
        
        with col2:
            statut = st.selectbox("Statut", ["Administrateur", "Surveillant d'unité de soins"])
            identifiant = st.text_input("Identifiant")
            mot_de_passe = st.text_input("Mot de passe", type="password")
            confirmer_mdp = st.text_input("Confirmer mot de passe", type="password")
        
        col_submit1, col_submit2 = st.columns(2)
        with col_submit1:
            submit_button = st.form_submit_button("Enregistrer", use_container_width=True)
        with col_submit2:
            cancel_button = st.form_submit_button("Annuler", use_container_width=True)
        
        if submit_button:
            if not all([nom, prenoms, service, statut, identifiant, mot_de_passe]):
                st.error("Tous les champs sont obligatoires")
            elif mot_de_passe != confirmer_mdp:
                st.error("Les mots de passe ne correspondent pas")
            elif len(mot_de_passe) < 6:
                st.error("Le mot de passe doit contenir au moins 6 caractères")
            else:
                if add_user_to_db(nom, prenoms, service, statut, identifiant, mot_de_passe):
                    st.rerun()

# Page: Supprimer un utilisateur
def delete_user_page():
    st.title("Supprimer un utilisateur")
    
    st.info("Mode test - Les utilisateurs ne sont pas réellement supprimés")
    
    identifiant = st.text_input("Identifiant de l'utilisateur")
    
    if st.button("Rechercher", use_container_width=True):
        user = get_user_by_id(identifiant)
        if user:
            st.session_state['user_to_delete'] = user
            st.success("Utilisateur trouvé!")
        else:
            st.warning("Utilisateur non trouvé")
    
    if 'user_to_delete' in st.session_state:
        user = st.session_state['user_to_delete']
        st.subheader("Informations de l'utilisateur")
        st.write(f"**Nom:** {user[1]}")
        st.write(f"**Prénoms:** {user[2]}")
        st.write(f"**Service:** {user[3]}")
        st.write(f"**Statut:** {user[4]}")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Confirmer la suppression", use_container_width=True, type="primary"):
                if delete_user_from_db(user[0]):
                    del st.session_state['user_to_delete']
                    st.rerun()
        with col2:
            if st.button("Annuler", use_container_width=True):
                del st.session_state['user_to_delete']
                st.rerun()

# Page: Ajouter une maladie
def add_disease_page():
    st.title("Ajouter une maladie")
    
    st.info("Mode test - Les maladies ne sont pas réellement sauvegardées")
    
    with st.form("add_disease_form"):
        nom_maladie = st.text_input("Nom de la maladie")
        categorie = st.selectbox("Catégorie", ["tableau1", "tableau2", "tableau3"])
        
        col_submit1, col_submit2 = st.columns(2)
        with col_submit1:
            submit_button = st.form_submit_button("Enregistrer", use_container_width=True)
        with col_submit2:
            cancel_button = st.form_submit_button("Annuler", use_container_width=True)
        
        if submit_button and nom_maladie:
            if add_disease_to_db(nom_maladie, categorie):
                st.rerun()

# Page: Supprimer une maladie
def delete_disease_page():
    st.title("Supprimer une maladie")
    
    st.info("Mode test - Les maladies ne sont pas réellement supprimées")
    
    nom_maladie = st.text_input("Nom de la maladie")
    
    if st.button("Rechercher", use_container_width=True):
        maladie = get_disease_by_name(nom_maladie)
        if maladie:
            st.session_state['disease_to_delete'] = maladie
            st.success("Maladie trouvée!")
        else:
            st.warning("Maladie non trouvée")
    
    if 'disease_to_delete' in st.session_state:
        maladie = st.session_state['disease_to_delete']
        st.subheader("Informations de la maladie")
        st.write(f"**Nom:** {maladie[1]}")
        st.write(f"**Catégorie:** {maladie[2]}")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Confirmer la suppression", use_container_width=True, type="primary"):
                if delete_disease_from_db(maladie[0]):
                    del st.session_state['disease_to_delete']
                    st.rerun()
        with col2:
            if st.button("Annuler", use_container_width=True):
                del st.session_state['disease_to_delete']
                st.rerun()

# Page: Visualisation des données
def view_data_page():
    st.title("Visualisation des données")
    
    st.info("Mode test - Affichage de données fictives")
    
    # Sélection du service et de la maladie
    col1, col2 = st.columns(2)
    with col1:
        service = st.selectbox("Service", ["Tous", "Pédiatrie", "Médecine Générale", "Urgences", "Gynéco-Obstétrique"])
    with col2:
        all_diseases = get_all_diseases()
        maladie_options = ["Toutes"] + [m[1] for m in all_diseases]
        maladie = st.selectbox("Maladie", maladie_options)
    
    annee = st.selectbox("Année", list(range(2020, datetime.now().year + 1)))
    
    if st.button("Afficher les données", use_container_width=True):
        # Données fictives pour démonstration
        data = [
            {
                'numero_tloh': 'S-01',
                'annee': annee,
                'service': service if service != "Tous" else "Pédiatrie",
                'maladie': maladie if maladie != "Toutes" else "Paludisme simple total",
                'cas': 45,
                'deces': 2,
                'notifie': 40,
                'isole': 5,
                'communaute': 35,
                'institution': 10
            },
            {
                'numero_tloh': 'S-02',
                'annee': annee,
                'service': service if service != "Tous" else "Médecine Générale",
                'maladie': maladie if maladie != "Toutes" else "Diarrhée sanguinolente",
                'cas': 23,
                'deces': 1,
                'notifie': 20,
                'isole': 3,
                'communaute': 18,
                'institution': 5
            }
        ]
        
        # Créer un DataFrame pour l'affichage
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)
        
        # Exporter les données
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Télécharger en CSV",
            data=csv,
            file_name=f"donnees_sanitaires_{service}_{annee}.csv",
            mime="text/csv"
        )
        
        # Statistiques
        st.subheader("Statistiques")
        total_cas = df['cas'].sum()
        total_deces = df['deces'].sum()
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total des cas", total_cas)
        with col2:
            st.metric("Total des décès", total_deces)

# Point d'entrée principal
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
            'delete_user': delete_user_page,
            'add_disease': add_disease_page,
            'delete_disease': delete_disease_page,
            'view_data': view_data_page
        }
        
        current_page = st.session_state.get('current_page', 'new_record')
        if current_page in pages:
            pages[current_page]()
        else:
            new_record_page()

if __name__ == "__main__":
    main()


def create_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",  
            password="votre_mot_de_passe",  # Remplacez par votre mot de passe
            database="TLOH_CHR",  # Nom de la base de données
            port=3306,
            auth_plugin='mysql_native_password'
        )
        return connection
    except Error as e:
        st.error(f"Erreur de connexion à la base de données: {e}")
        return None