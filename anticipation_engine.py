import os
import json
from collections import defaultdict

class MarkovAnticipationEngine:
    def __init__(self, memory_file="ultron_transitions.json"):
        self.memory_file = memory_file
        # State map: { current_state: { next_state: transition_count } }
        self.transitions = defaultdict(lambda: defaultdict(int))
        self.last_state = None
        self.load_engine_state()

    def load_engine_state(self):
        """Loads historical transition metrics from previous sessions, Sir."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, "r", encoding="utf-8") as f:
                    stored_data = json.load(f)
                    for state, next_states in stored_data.items():
                        self.transitions[state].update(next_states)
            except Exception as e:
                print(f"[Anticipation Warning]: Failed to restore transition matrix: {e}")

    def save_engine_state(self):
        """Persists the updated probability configurations locally."""
        try:
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump(self.transitions, f, indent=4)
        except Exception as e:
            print(f"[Anticipation Error]: Critical I/O write failure: {e}")

    def register_transition(self, current_raw_command):
        """Analyzes incoming input strings, extracts intents, and maps paths."""
        # Classify raw text into clean discrete states
        detected_state = "idle"
        cmd = current_raw_command.lower()

        if "suggest" in cmd or "brainstorm" in cmd or "idea" in cmd:
            detected_state = "brainstorming"
        elif "volume" in cmd or "mute" in cmd:
            detected_state = "audio_control"
        elif "brightness" in cmd:
            detected_state = "display_control"
        elif "whatsapp" in cmd or "message" in cmd or "call" in cmd:
            detected_state = "comms_pipeline"
        elif "screenshot" in cmd or "camera" in cmd:
            detected_state = "vision_capture"
        
        # If transitioning from a known state, update weights
        if self.last_state and self.last_state != detected_state:
            self.transitions[self.last_state][detected_state] += 1
            self.save_engine_state()
            
        self.last_state = detected_state
        return detected_state

    def anticipate_next_intent(self):
        """Evaluates the matrix weights to predict your next action path."""
        if not self.last_state or not self.transitions[self.last_state]:
            return None

        # Select the transition path with the highest execution frequency
        possible_paths = self.transitions[self.last_state]
                # Force strict key mapping to resolve the type check
        predicted_state = max(possible_paths.keys(), key=lambda k: possible_paths[k])

        
        # Calculate strict mathematical likelihood
        total_transitions = sum(possible_paths.values())
        probability = (possible_paths[predicted_state] / total_transitions) * 100
        
        return {
            "prediction": predicted_state,
            "confidence": round(probability, 2),
            "current_node": self.last_state
        }
