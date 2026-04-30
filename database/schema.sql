-- Capteurs (Sensors)
CREATE TABLE IF NOT EXISTS capteurs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    type TEXT NOT NULL,  -- 'air', 'bruit', 'trafic', 'temperature'
    zone TEXT NOT NULL,
    statut TEXT NOT NULL DEFAULT 'INACTIF',  -- INACTIF, ACTIF, SIGNALÉ, EN_MAINTENANCE, HORS_SERVICE
    date_installation TEXT,
    derniere_maintenance TEXT
);

-- Citoyens
CREATE TABLE IF NOT EXISTS citoyens (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    email TEXT UNIQUE,
    zone TEXT NOT NULL,
    score_ecolo REAL DEFAULT 0.0
);

-- Véhicules
CREATE TABLE IF NOT EXISTS vehicules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    immatriculation TEXT UNIQUE NOT NULL,
    type TEXT NOT NULL,  -- 'bus', 'camion', 'voiture_autonome'
    statut TEXT NOT NULL DEFAULT 'STATIONNÉ',  -- STATIONNÉ, EN_ROUTE, EN_PANNE, ARRIVÉ
    citoyen_id INTEGER,
    FOREIGN KEY (citoyen_id) REFERENCES citoyens(id)
);

-- Interventions
CREATE TABLE IF NOT EXISTS interventions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    capteur_id INTEGER NOT NULL,
    statut TEXT NOT NULL DEFAULT 'DEMANDE',  -- DEMANDE, TECH1_ASSIGNÉ, TECH2_VALIDÉ, IA_VALIDÉ, TERMINÉ
    technicien1 TEXT,
    technicien2 TEXT,
    date_demande TEXT,
    date_fin TEXT,
    description TEXT,
    FOREIGN KEY (capteur_id) REFERENCES capteurs(id)
);

-- Mesures (time series)
CREATE TABLE IF NOT EXISTS mesures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    capteur_id INTEGER NOT NULL,
    timestamp TEXT NOT NULL,
    valeur REAL NOT NULL,
    unite TEXT NOT NULL,  -- 'µg/m³', 'dB', 'véh/h', '°C'
    zone TEXT NOT NULL,
    pollution REAL DEFAULT 0.0,
    FOREIGN KEY (capteur_id) REFERENCES capteurs(id)
);

-- Trajets (vehicle routes)
CREATE TABLE IF NOT EXISTS trajets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicule_id INTEGER NOT NULL,
    depart TEXT NOT NULL,
    arrivee TEXT NOT NULL,
    distance_km REAL,
    economie_co2 REAL DEFAULT 0.0,
    date_trajet TEXT,
    FOREIGN KEY (vehicule_id) REFERENCES vehicules(id)
);