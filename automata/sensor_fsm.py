from automata.fsm import FSM, Transition

def make_sensor_fsm(sensor_id: str = "generic") -> FSM:
    transitions = {
        'INACTIF': [
            Transition('installation', 'ACTIF')
        ],
        'ACTIF': [
            Transition('anomalie_détectée', 'SIGNALÉ'),
            Transition('panne', 'HORS_SERVICE')
        ],
        'SIGNALÉ': [
            Transition('intervention_lancée', 'EN_MAINTENANCE'),
            Transition('panne', 'HORS_SERVICE')
        ],
        'EN_MAINTENANCE': [
            Transition('réparation', 'ACTIF'),
            Transition('panne_irréparable', 'HORS_SERVICE')
        ],
        'HORS_SERVICE': []
    }
    return FSM(
        name=f"Capteur-{sensor_id}",
        initial='INACTIF',
        transitions=transitions,
        final_states=['HORS_SERVICE']
    )