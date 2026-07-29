import random
from collections import defaultdict

class MarkovPredictor:
    def __init__(self):
        self.transition_counts = defaultdict(lambda: defaultdict(int))
        self.probabilities = defaultdict(dict)

    def train(self, query_log):
        for sequence in query_log:
            for i in range(len(sequence) - 1):
                current_q = sequence[i]
                next_q = sequence[i+1]
                self.transition_counts[current_q][next_q] += 1
        
        self._calculate_probabilities()

    def _calculate_probabilities(self):
        for current_q, next_queries in self.transition_counts.items():
            total_transitions = sum(next_queries.values())
            for next_q, count in next_queries.items():
                self.probabilities[current_q][next_q] = count / total_transitions

    def predict_next(self, current_query):
        if current_query not in self.probabilities:
            return None, 0.0
        
        next_options = self.probabilities[current_query]
        best_next = max(next_options, key=next_options.get)
        return best_next, next_options[best_next]

training_data = [
    ['Q_SALES_CAT', 'Q_SALES_REG', 'Q_SALES_WEEK'],
    ['Q_SALES_CAT', 'Q_SALES_REG', 'Q_SALES_WEEK'],
    ['Q_SALES_CAT', 'Q_SALES_REG', 'EXIT'],
    ['Q_SALES_CAT', 'EXIT'],
]