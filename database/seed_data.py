import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from database.db import get_connection, init_db
from faker import Faker
import random
from datetime import datetime, timedelta

fake = Faker('fr_FR')
random.seed(42)

ZONES = ['Zone-Nord', 'Zone-Sud', 'Zone-Est', 'Zone-Ouest', 'Centre-Ville', 'Port', 'Technopole']
SENSOR_TYPES = ['air', 'bruit', 'trafic', 'temperature']
STATUTS_CAPTEUR = ['INACTIF', 'ACTIF', 'ACTIF', 'ACTIF', 'SIGNALÉ', 'EN_MAINTENANCE', 'HORS_SERVICE']
STATUTS_VEHICULE = ['STATIONNÉ', 'EN_ROUTE', 'EN_ROUTE', 'ARRIVÉ', 'EN_PANNE']
STATUTS_INTERVENTION = ['DEMANDE', 'TECH1_ASSIGNÉ', 'TECH2_VALIDÉ', 'IA_VALIDÉ', 'TERMINÉ']

def seed():
    init_db()
    conn = get_connection()
    
    print("Seeding citoyens...")
    for _ in range(200):
        conn.execute("""
            INSERT OR IGNORE INTO citoyens (nom, email, zone, score_ecolo)
            VALUES (?, ?, ?, ?)
        """, (fake.name(), fake.unique.email(), random.choice(ZONES), round(random.uniform(10, 100), 1)))

    print("Seeding capteurs...")
    for i in range(100):
        conn.execute("""
            INSERT INTO capteurs (nom, type, zone, statut, date_installation, derniere_maintenance)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            f"C-{i+100}",
            random.choice(SENSOR_TYPES),
            random.choice(ZONES),
            random.choice(STATUTS_CAPTEUR),
            fake.date_between(start_date='-3y', end_date='-6m').isoformat(),
            fake.date_between(start_date='-6m', end_date='today').isoformat()
        ))

    print("Seeding vehicules...")
    conn.execute("SELECT id FROM citoyens LIMIT 200")
    citoyen_ids = [row[0] for row in conn.execute("SELECT id FROM citoyens")]
    for i in range(50):
        conn.execute("""
            INSERT INTO vehicules (immatriculation, type, statut, citoyen_id)
            VALUES (?, ?, ?, ?)
        """, (
            fake.unique.license_plate(),
            random.choice(['bus', 'camion', 'voiture_autonome']),
            random.choice(STATUTS_VEHICULE),
            random.choice(citoyen_ids)
        ))

    print("Seeding mesures (time series ~800 rows)...")
    capteur_ids = [row[0] for row in conn.execute("SELECT id FROM capteurs")]
    base_time = datetime.now() - timedelta(days=30)
    for _ in range(800):
        ts = base_time + timedelta(hours=random.randint(0, 720))
        cap_id = random.choice(capteur_ids)
        conn.execute("""
            INSERT INTO mesures (capteur_id, timestamp, valeur, unite, zone, pollution)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            cap_id,
            ts.isoformat(),
            round(random.uniform(5, 200), 2),
            random.choice(['µg/m³', 'dB', 'véh/h', '°C']),
            random.choice(ZONES),
            round(random.uniform(0, 100), 2)
        ))

    print("Seeding interventions...")
    for _ in range(100):
        cap_id = random.choice(capteur_ids)
        conn.execute("""
            INSERT INTO interventions (capteur_id, statut, technicien1, technicien2, date_demande, description)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            cap_id,
            random.choice(STATUTS_INTERVENTION),
            fake.name(),
            fake.name() if random.random() > 0.3 else None,
            fake.date_between(start_date='-2m', end_date='today').isoformat(),
            fake.sentence(nb_words=8)
        ))

    print("Seeding trajets...")
    vehicule_ids = [row[0] for row in conn.execute("SELECT id FROM vehicules")]
    for _ in range(150):
        conn.execute("""
            INSERT INTO trajets (vehicule_id, depart, arrivee, distance_km, economie_co2, date_trajet)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            random.choice(vehicule_ids),
            random.choice(ZONES),
            random.choice(ZONES),
            round(random.uniform(1, 50), 2),
            round(random.uniform(0.5, 20), 2),
            fake.date_between(start_date='-1m', end_date='today').isoformat()
        ))

    conn.commit()
    conn.close()
    print("✅ Database seeded successfully!")

if __name__ == '__main__':
    seed()