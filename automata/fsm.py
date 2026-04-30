from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable
from datetime import datetime

@dataclass
class Transition:
    event: str
    target: str
    action: Optional[Callable] = None

class FSM:
    def __init__(self, name: str, initial: str, transitions: Dict[str, List[Transition]], final_states: List[str] = None):
        self.name = name
        self.state = initial
        self.initial = initial
        self.transitions = transitions  # {state: [Transition, ...]}
        self.final_states = final_states or []
        self.history: List[dict] = []

    def trigger(self, event: str) -> dict:
        available = self.transitions.get(self.state, [])
        for t in available:
            if t.event == event:
                old_state = self.state
                self.state = t.target
                log = {
                    'from': old_state,
                    'event': event,
                    'to': self.state,
                    'timestamp': datetime.now().isoformat()
                }
                self.history.append(log)
                if t.action:
                    t.action(old_state, self.state)
                return {'success': True, 'transition': log}
        return {
            'success': False,
            'error': f"Event '{event}' not valid from state '{self.state}'",
            'valid_events': [t.event for t in available]
        }

    def validate_sequence(self, events: List[str]) -> dict:
        temp = FSM(self.name, self.initial, self.transitions, self.final_states)
        for event in events:
            result = temp.trigger(event)
            if not result['success']:
                return {'valid': False, 'stopped_at': event, 'error': result['error']}
        return {'valid': True, 'final_state': temp.state}

    def get_valid_events(self) -> List[str]:
        return [t.event for t in self.transitions.get(self.state, [])]

    def get_transition_table(self) -> List[dict]:
        rows = []
        for state, trans_list in self.transitions.items():
            for t in trans_list:
                rows.append({'État': state, 'Événement': t.event, 'État Suivant': t.target})
        return rows