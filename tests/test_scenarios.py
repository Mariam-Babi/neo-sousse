import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from database.db import init_db, execute_query
from database.seed_data import seed
from compiler.compiler import compile_nl_to_sql
from automata.sensor_fsm import make_sensor_fsm
from automata.intervention_fsm import make_intervention_fsm
from automata.vehicle_fsm import make_vehicle_fsm
from ai_module.report_generator import generate_air_quality_report, generate_sensor_suggestion

def run_tests():
    print("=" * 60)
    print("SMART CITY — SCÉNARIOS DE TEST")
    print("=" * 60)

    passed = 0
    failed = 0

    def test(name, condition, detail=""):
        nonlocal passed, failed
        status = "✅ PASS" if condition else "❌ FAIL"
        print(f"{status} | {name}")
        if detail:
            print(f"      └─ {detail}")
        if condition:
            passed += 1
        else:
            failed += 1

    # ── SCENARIO 1: Sensor FSM ───────────────────────────────────────
    print("\n📍 Scénario 1 : Cycle de vie capteur")
    fsm = make_sensor_fsm("C-TEST")
    r1 = fsm.trigger("installation")
    test("1.1 Installation → ACTIF", fsm.state == "ACTIF", f"État: {fsm.state}")
    r2 = fsm.trigger("anomalie_détectée")
    test("1.2 Anomalie → SIGNALÉ", fsm.state == "SIGNALÉ", f"État: {fsm.state}")
    r3 = fsm.trigger("intervention_lancée")
    test("1.3 Intervention → EN_MAINTENANCE", fsm.state == "EN_MAINTENANCE")
    r4 = fsm.trigger("réparation")
    test("1.4 Réparation → ACTIF", fsm.state == "ACTIF")

    # ── SCENARIO 2: Invalid transition ──────────────────────────────
    print("\n📍 Scénario 2 : Transition invalide")
    fsm2 = make_sensor_fsm("C-INVALID")
    result = fsm2.trigger("panne_irréparable")
    test("2.1 Transition invalide refusée", not result['success'], result.get('error', ''))

    # ── SCENARIO 3: Intervention workflow ──────────────────────────
    print("\n📍 Scénario 3 : Workflow intervention complet")
    inv = make_intervention_fsm("I-001")
    events = ["assigner_tech1", "valider_tech2", "valider_ia", "terminer"]
    for e in events:
        inv.trigger(e)
    test("3.1 Workflow complet → TERMINÉ", inv.state == "TERMINÉ")

    # ── SCENARIO 4: Sequence validation ────────────────────────────
    print("\n📍 Scénario 4 : Validation de séquence")
    fsm3 = make_sensor_fsm("C-SEQ")
    valid = fsm3.validate_sequence(["installation", "anomalie_détectée", "intervention_lancée"])
    test("4.1 Séquence valide", valid['valid'], valid.get('final_state', ''))
    invalid = fsm3.validate_sequence(["réparation", "installation"])
    test("4.2 Séquence invalide détectée", not invalid['valid'])

    # ── SCENARIO 5: Compiler - zones polluées ──────────────────────
    print("\n📍 Scénario 5 : Compilation requêtes")
    r = compile_nl_to_sql("Affiche les 5 zones les plus polluées")
    test("5.1 Compile zones polluées", r['sql'] is not None, r.get('sql', r.get('error')))

    r = compile_nl_to_sql("Combien de capteurs sont hors service ?")
    test("5.2 Compile COUNT capteurs", 'COUNT' in (r['sql'] or ''), r.get('sql', ''))

    r = compile_nl_to_sql("Quels citoyens ont un score écologique > 80 ?")
    test("5.3 Compile filtre score", 'score_ecolo' in (r['sql'] or ''), r.get('sql', ''))

    r = compile_nl_to_sql("Donne-moi le trajet le plus économique en CO2")
    test("5.4 Compile CO2 trajet", 'economie_co2' in (r['sql'] or ''), r.get('sql', ''))

    # ── SCENARIO 6: SQL execution ───────────────────────────────────
    print("\n📍 Scénario 6 : Exécution SQL")
    r = compile_nl_to_sql("Combien de capteurs sont hors service ?")
    if r['sql']:
        data, err = execute_query(r['sql'])
        test("6.1 SQL s'exécute sans erreur", err is None, err or "OK")

    # ── SCENARIO 7: AI Report ───────────────────────────────────────
    print("\n📍 Scénario 7 : Génération rapport IA")
    mock_data = [
        {'zone': 'Zone-Nord', 'avg_pollution': 80},
        {'zone': 'Zone-Sud', 'avg_pollution': 45},
        {'zone': 'Centre', 'avg_pollution': 92},
    ]
    report = generate_air_quality_report(mock_data, "2026-03-15")
    test("7.1 Rapport IA généré", len(report) > 50, f"{len(report)} chars")
    test("7.2 Rapport mentionne zones critiques", "CRITIQUE" in report or "CRITIQUES" in report)

    # ── SCENARIO 8: Sensor suggestion ──────────────────────────────
    print("\n📍 Scénario 8 : Suggestion capteur")
    suggestion = generate_sensor_suggestion({'nom': 'C-452', 'statut': 'HORS_SERVICE', 'zone': 'Centre'})
    test("8.1 Suggestion hors service", "ALERTE" in suggestion or "critique" in suggestion.lower())

    # ── SCENARIO 9: Vehicle FSM ─────────────────────────────────────
    print("\n📍 Scénario 9 : Automate véhicule")
    v = make_vehicle_fsm("V-001")
    v.trigger("départ")
    test("9.1 Véhicule EN_ROUTE après départ", v.state == "EN_ROUTE")
    v.trigger("panne")
    test("9.2 Véhicule EN_PANNE après panne", v.state == "EN_PANNE")
    v.trigger("réparation")
    test("9.3 Véhicule EN_ROUTE après réparation", v.state == "EN_ROUTE")

    # ── SCENARIO 10: Full pipeline ──────────────────────────────────
    print("\n📍 Scénario 10 : Pipeline complet")
    # Step 1: sensor goes signaled
    s = make_sensor_fsm("C-PIPE")
    s.trigger("installation")
    s.trigger("anomalie_détectée")
    test("10.1 Capteur SIGNALÉ", s.state == "SIGNALÉ")
    # Step 2: auto-generate intervention
    inv2 = make_intervention_fsm("auto")
    inv2.trigger("assigner_tech1")
    inv2.trigger("valider_tech2")
    inv2.trigger("valider_ia")
    # Step 3: user query via compiler
    q = compile_nl_to_sql("Liste les interventions en cours")
    test("10.2 Requête interventions compilée", q['sql'] is not None)
    data, err = execute_query(q['sql']) if q['sql'] else (None, "no sql")
    test("10.3 Résultats obtenus", err is None)

    # ── Summary ─────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print(f"RÉSULTATS : {passed} passés / {passed + failed} total")
    print(f"Score : {100 * passed // (passed + failed)}%")
    print("=" * 60)

if __name__ == '__main__':
    init_db()
    seed()
    run_tests()