from automata.fsm import FSM, Transition

def make_intervention_fsm(intervention_id: str = "generic") -> FSM:
    transitions = {
        'DEMANDE': [
            Transition('assigner_tech1', 'TECH1_ASSIGNÉ')
        ],
        'TECH1_ASSIGNÉ': [
            Transition('valider_tech2', 'TECH2_VALIDÉ')
        ],
        'TECH2_VALIDÉ': [
            Transition('valider_ia', 'IA_VALIDÉ')
        ],
        'IA_VALIDÉ': [
            Transition('terminer', 'TERMINÉ')
        ],
        'TERMINÉ': []
    }
    return FSM(
        name=f"Intervention-{intervention_id}",
        initial='DEMANDE',
        transitions=transitions,
        final_states=['TERMINÉ']
    )