"""
database.py — Base de donnees SQLite pour BookMind
Tables : utilisateurs, livres, emprunts
"""

import sqlite3
import hashlib
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bookmind.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Table utilisateurs
    cur.execute("""
        CREATE TABLE IF NOT EXISTS utilisateurs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nom         TEXT    NOT NULL,
            prenom      TEXT    NOT NULL,
            email       TEXT    NOT NULL UNIQUE,
            password    TEXT    NOT NULL,
            role        TEXT    NOT NULL DEFAULT 'user'
        )
    """)

    # Table livres
    cur.execute("""
        CREATE TABLE IF NOT EXISTS livres (
            id_livre            INTEGER PRIMARY KEY AUTOINCREMENT,
            titre               TEXT    NOT NULL,
            auteur              TEXT    NOT NULL,
            categorie           TEXT    NOT NULL,
            annee_publication   INTEGER,
            quantite_totale     INTEGER DEFAULT 1,
            quantite_disponible INTEGER DEFAULT 1,
            statut              TEXT    DEFAULT 'disponible'
        )
    """)

    # Table emprunts
    cur.execute("""
        CREATE TABLE IF NOT EXISTS emprunts (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            id_utilisateur  INTEGER NOT NULL,
            id_livre        INTEGER NOT NULL,
            date_emprunt    TEXT    NOT NULL DEFAULT (date('now')),
            date_retour     TEXT,
            statut          TEXT    DEFAULT 'en_cours',
            FOREIGN KEY (id_utilisateur) REFERENCES utilisateurs(id),
            FOREIGN KEY (id_livre)       REFERENCES livres(id_livre)
        )
    """)

    # Compte admin par defaut
    cur.execute("SELECT COUNT(*) FROM utilisateurs WHERE role='admin'")
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO utilisateurs (nom, prenom, email, password, role) VALUES (?,?,?,?,?)",
            ("Admin", "BookMind", "admin@bookmind.com", hash_password("admin123"), "admin")
        )

    # Livres exemple
    cur.execute("SELECT COUNT(*) FROM livres")
    if cur.fetchone()[0] == 0:
        livres = [
            ("Le Petit Prince",        "Antoine de Saint-Exupery", "Roman",           1943, 3, 3, "disponible"),
            ("Les Miserables",         "Victor Hugo",              "Roman",           1862, 2, 1, "disponible"),
            ("Notre-Dame de Paris",    "Victor Hugo",              "Roman",           1831, 2, 2, "disponible"),
            ("Les Contemplations",     "Victor Hugo",              "Poesie",          1856, 1, 1, "disponible"),
            ("Orgueil et Prejuges",    "Jane Austen",              "Romance",         1813, 2, 2, "disponible"),
            ("Jane Eyre",              "Charlotte Bronte",         "Romance",         1847, 1, 1, "disponible"),
            ("Le Rouge et le Noir",    "Stendhal",                 "Roman",           1830, 2, 1, "disponible"),
            ("1984",                   "George Orwell",            "Science-Fiction", 1949, 3, 2, "disponible"),
            ("Le Meilleur des Mondes", "Aldous Huxley",            "Science-Fiction", 1932, 1, 1, "disponible"),
            ("L'Etranger",             "Albert Camus",             "Roman",           1942, 3, 3, "disponible"),
            ("Harry Potter T1",        "J.K. Rowling",             "Fantasy",         1997, 2, 2, "disponible"),
            ("Dune",                   "Frank Herbert",            "Science-Fiction", 1965, 1, 1, "disponible"),
            ("Introduction a Python",  "Mark Lutz",                "Informatique",    2013, 2, 2, "disponible"),
            ("Clean Code",             "Robert C. Martin",         "Informatique",    2008, 2, 1, "disponible"),
            ("L'Histoire du Monde",    "J.M. Roberts",             "Histoire",        1976, 1, 1, "disponible"),
        ]
        cur.executemany(
            "INSERT INTO livres (titre,auteur,categorie,annee_publication,quantite_totale,quantite_disponible,statut) VALUES (?,?,?,?,?,?,?)",
            livres
        )

    conn.commit()
    conn.close()


# ═══════════════════════════════════════════
# UTILISATEURS
# ═══════════════════════════════════════════

def inscrire_utilisateur(nom, prenom, email, password):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO utilisateurs (nom,prenom,email,password,role) VALUES (?,?,?,?,?)",
            (nom, prenom, email, hash_password(password), "user")
        )
        conn.commit()
        return True, "Compte cree avec succes !"
    except sqlite3.IntegrityError:
        return False, "Cet email est deja utilise."
    finally:
        conn.close()


def connecter_utilisateur(email, password):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM utilisateurs WHERE email=? AND password=?",
                (email, hash_password(password)))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def get_tous_utilisateurs():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id,nom,prenom,email,role FROM utilisateurs ORDER BY id")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def supprimer_utilisateur(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM utilisateurs WHERE id=? AND role!='admin'", (user_id,))
    conn.commit()
    ok = cur.rowcount > 0
    conn.close()
    return ok


def changer_role(user_id, nouveau_role):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE utilisateurs SET role=? WHERE id=?", (nouveau_role, user_id))
    conn.commit()
    conn.close()


# ═══════════════════════════════════════════
# LIVRES
# ═══════════════════════════════════════════

def get_tous_les_livres():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM livres ORDER BY id_livre")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_livre_par_id(id_livre):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM livres WHERE id_livre=?", (id_livre,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def rechercher_livres(terme):
    conn = get_connection()
    cur = conn.cursor()
    if str(terme).isdigit():
        cur.execute(
            "SELECT * FROM livres WHERE id_livre=? OR titre LIKE ? OR auteur LIKE ?",
            (int(terme), f"%{terme}%", f"%{terme}%")
        )
    else:
        cur.execute(
            "SELECT * FROM livres WHERE titre LIKE ? OR auteur LIKE ? OR categorie LIKE ?",
            (f"%{terme}%", f"%{terme}%", f"%{terme}%")
        )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def ajouter_livre(titre, auteur, categorie, annee, quantite):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO livres (titre,auteur,categorie,annee_publication,quantite_totale,quantite_disponible,statut) VALUES (?,?,?,?,?,?,?)",
        (titre, auteur, categorie, annee, quantite, quantite, "disponible")
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def modifier_livre(id_livre, titre, auteur, categorie, annee, quantite):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE livres SET titre=?,auteur=?,categorie=?,annee_publication=?,quantite_totale=? WHERE id_livre=?",
        (titre, auteur, categorie, annee, quantite, id_livre)
    )
    conn.commit()
    conn.close()


def supprimer_livre(id_livre):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM livres WHERE id_livre=?", (id_livre,))
    conn.commit()
    ok = cur.rowcount > 0
    conn.close()
    return ok


def get_stats():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM livres")
    total_livres = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM utilisateurs WHERE role='user'")
    total_users = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM emprunts WHERE statut='en_cours'")
    emprunts_actifs = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM livres WHERE quantite_disponible>0")
    livres_dispo = cur.fetchone()[0]
    conn.close()
    return {
        "total_livres": total_livres,
        "total_users": total_users,
        "emprunts_actifs": emprunts_actifs,
        "livres_dispo": livres_dispo
    }


def get_catalogue_chatbot():
    livres = get_tous_les_livres()
    lignes = []
    for l in livres:
        lignes.append(
            f"[ID:{l['id_livre']}] {l['titre']} | Auteur:{l['auteur']} | "
            f"Cat:{l['categorie']} | Annee:{l['annee_publication']} | "
            f"Dispo:{l['quantite_disponible']}/{l['quantite_totale']}"
        )
    return "\n".join(lignes)


# ═══════════════════════════════════════════
# EMPRUNTS
# ═══════════════════════════════════════════

def emprunter_livre(id_utilisateur, id_livre):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT quantite_disponible FROM livres WHERE id_livre=?", (id_livre,))
    row = cur.fetchone()
    if not row or row["quantite_disponible"] < 1:
        conn.close()
        return False, "Livre non disponible."
    cur.execute(
        "SELECT id FROM emprunts WHERE id_utilisateur=? AND id_livre=? AND statut='en_cours'",
        (id_utilisateur, id_livre)
    )
    if cur.fetchone():
        conn.close()
        return False, "Vous avez deja emprunte ce livre."
    cur.execute(
        "INSERT INTO emprunts (id_utilisateur,id_livre,date_emprunt,statut) VALUES (?,?,date('now'),'en_cours')",
        (id_utilisateur, id_livre)
    )
    cur.execute(
        "UPDATE livres SET quantite_disponible=quantite_disponible-1, statut=CASE WHEN quantite_disponible-1=0 THEN 'emprunte' ELSE 'disponible' END WHERE id_livre=?",
        (id_livre,)
    )
    conn.commit()
    conn.close()
    return True, "Emprunt enregistre avec succes !"


def retourner_livre(id_emprunt):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_livre FROM emprunts WHERE id=? AND statut='en_cours'", (id_emprunt,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return False
    id_livre = row["id_livre"]
    cur.execute(
        "UPDATE emprunts SET statut='retourne', date_retour=date('now') WHERE id=?",
        (id_emprunt,)
    )
    cur.execute(
        "UPDATE livres SET quantite_disponible=quantite_disponible+1, statut='disponible' WHERE id_livre=?",
        (id_livre,)
    )
    conn.commit()
    conn.close()
    return True


def get_emprunts_utilisateur(id_utilisateur):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT e.id, l.titre, l.auteur, e.date_emprunt, e.date_retour, e.statut
        FROM emprunts e
        JOIN livres l ON e.id_livre = l.id_livre
        WHERE e.id_utilisateur = ?
        ORDER BY e.id DESC
    """, (id_utilisateur,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_tous_emprunts():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT e.id, u.nom||' '||u.prenom as utilisateur, u.email,
               l.titre, l.auteur, e.date_emprunt, e.date_retour, e.statut
        FROM emprunts e
        JOIN livres l ON e.id_livre = l.id_livre
        JOIN utilisateurs u ON e.id_utilisateur = u.id
        ORDER BY e.id DESC
    """)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def modifier_utilisateur(user_id, nom, prenom, email, password=None, role="user"):
    """Modifie les infos d'un utilisateur. Si password=None, on garde l'ancien."""
    conn = get_connection()
    cur = conn.cursor()
    if password:
        cur.execute(
            "UPDATE utilisateurs SET nom=?,prenom=?,email=?,password=?,role=? WHERE id=?",
            (nom, prenom, email, hash_password(password), role, user_id)
        )
    else:
        cur.execute(
            "UPDATE utilisateurs SET nom=?,prenom=?,email=?,role=? WHERE id=?",
            (nom, prenom, email, role, user_id)
        )
    conn.commit()
    conn.close()
