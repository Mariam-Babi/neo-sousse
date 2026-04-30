from automata.fsm import FSM, Transition

def make_vehicle_fsm(vehicle_id: str = "generic") -> FSM:
    transitions = {
        'STATIONNÉ': [
            Transition('départ', 'EN_ROUTE')
        ],
        'EN_ROUTE': [
            Transition('arrivée', 'ARRIVÉ'),
            Transition('panne', 'EN_PANNE')
        ],
        'EN_PANNE': [
            Transition('réparation', 'EN_ROUTE'),
            Transition('remorquage', 'STATIONNÉ')
        ],
        'ARRIVÉ': [
            Transition('nouveau_trajet', 'EN_ROUTE'),
            Transition('stationner', 'STATIONNÉ')
        ]
    }
    return FSM(
        name=f"Véhicule-{vehicle_id}",
        initial='STATIONNÉ',
        transitions=transitions,
        final_states=[]
    )