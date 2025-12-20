import numpy as np
import pandas as pd

class TriangularFuzzyNumber:
    def __init__(self, l, m, u):
        self.l = float(l)
        self.m = float(m)
        self.u = float(u)

    def __repr__(self):
        return f"({self.l:.2f}, {self.m:.2f}, {self.u:.2f})"

    def __add__(self, other):
        return TriangularFuzzyNumber(self.l + other.l, self.m + other.m, self.u + other.u)

    def __sub__(self, other):
        return TriangularFuzzyNumber(self.l - other.u, self.m - other.m, self.u - other.l)

    def __mul__(self, other):
        if isinstance(other, (int, float)):
            return TriangularFuzzyNumber(self.l * other, self.m * other, self.u * other)
        return TriangularFuzzyNumber(self.l * other.l, self.m * other.m, self.u * other.u)
    
    def __truediv__(self, other):
        if isinstance(other, (int, float)):
            return TriangularFuzzyNumber(self.l / other, self.m / other, self.u / other)
        # Approximation for division
        return TriangularFuzzyNumber(self.l / other.u, self.m / other.m, self.u / other.l)

    def crisp(self):
        """Defuzzification using Graded Mean Integration Representation (GMIR)"""
        return (self.l + 4 * self.m + self.u) / 6.0

    def distance(self, other):
        """Vertex method distance"""
        return np.sqrt(((self.l - other.l)**2 + (self.m - other.m)**2 + (self.u - other.u)**2) / 3)

class FuzzyElectre:
    def __init__(self, alternatives, criteria, weights, fuzzy_scores, fuzzy_thresholds, criteria_types=None):
        self.alternatives = alternatives
        self.criteria = criteria
        self.weights = weights
        self.scores = fuzzy_scores
        self.thresholds = fuzzy_thresholds
        self.criteria_types = criteria_types if criteria_types else ['max'] * len(criteria)
        
        # Pre-calculate crisp values for display/debugging
        self.crisp_scores = pd.DataFrame(index=alternatives, columns=criteria)
        for alt in alternatives:
            for i, crit in enumerate(criteria):
                self.crisp_scores.loc[alt, crit] = self.scores[alt][i].crisp()
                
        self.crisp_thresholds = {
            'q': [t.crisp() for t in self.thresholds['indifference']],
            'p': [t.crisp() for t in self.thresholds['preference']],
            'v': [t.crisp() for t in self.thresholds['veto']]
        }

    def calculate_concordance_matrix(self):
        n_crit = len(self.criteria)
        concordance_matrix = pd.DataFrame(index=self.alternatives, columns=self.alternatives, dtype=float)

        for a in self.alternatives:
            for b in self.alternatives:
                if a == b:
                    concordance_matrix.loc[a, b] = 1.0
                    continue
                
                weighted_concordance_sum = 0.0
                weight_sum = 0.0
                
                for j in range(n_crit):
                    w = self.weights[j].crisp()
                    weight_sum += w
                    
                    g_a = self.scores[a][j]
                    g_b = self.scores[b][j]
                    
                    q = self.thresholds['indifference'][j].crisp()
                    p = self.thresholds['preference'][j].crisp()
                    
                    if self.criteria_types[j] == 'min':
                        diff = g_b.crisp() - g_a.crisp()
                    else:
                        diff = g_a.crisp() - g_b.crisp()
                    
                    cj = 0.0
                    if diff >= -q:
                        cj = 1.0
                    elif diff <= -p:
                        cj = 0.0
                    else:
                        cj = (diff + p) / (p - q)
                    
                    weighted_concordance_sum += w * cj
                
                concordance_matrix.loc[a, b] = weighted_concordance_sum / weight_sum if weight_sum > 0 else 0
        
        self.concordance_matrix = concordance_matrix
        return concordance_matrix

    def calculate_discordance_matrices(self):
        n_crit = len(self.criteria)
        discordance_matrices = {}
        
        for j, crit in enumerate(self.criteria):
            df = pd.DataFrame(index=self.alternatives, columns=self.alternatives, dtype=float)
            p = self.thresholds['preference'][j].crisp()
            v = self.thresholds['veto'][j].crisp()
            
            for a in self.alternatives:
                for b in self.alternatives:
                    if a == b:
                        df.loc[a, b] = 0.0
                        continue
                    
                    g_a = self.scores[a][j].crisp()
                    g_b = self.scores[b][j].crisp()
                    
                    if self.criteria_types[j] == 'min':
                        opp_diff = g_a - g_b
                    else:
                        opp_diff = g_b - g_a
                        
                    dj = 0.0
                    if opp_diff <= p:
                        dj = 0.0
                    elif opp_diff >= v:
                        dj = 1.0
                    else:
                        dj = (opp_diff - p) / (v - p)
                    
                    df.loc[a, b] = dj
            discordance_matrices[crit] = df
            
        self.discordance_matrices = discordance_matrices
        return discordance_matrices

    def calculate_credibility_matrix(self):
        if not hasattr(self, 'concordance_matrix'):
            self.calculate_concordance_matrix()
        if not hasattr(self, 'discordance_matrices'):
            self.calculate_discordance_matrices()
            
        credibility_matrix = pd.DataFrame(index=self.alternatives, columns=self.alternatives, dtype=float)
        
        for a in self.alternatives:
            for b in self.alternatives:
                if a == b:
                    credibility_matrix.loc[a, b] = 1.0
                    continue
                
                c_ab = self.concordance_matrix.loc[a, b]
                
                discordance_factor = 1.0
                for crit in self.criteria:
                    d_j = self.discordance_matrices[crit].loc[a, b]
                    if d_j > c_ab:
                        discordance_factor *= (1 - d_j) / (1 - c_ab)
                
                credibility_matrix.loc[a, b] = c_ab * discordance_factor
        
        self.credibility_matrix = credibility_matrix
        return credibility_matrix

    def distillations(self):
        if not hasattr(self, 'credibility_matrix'):
            self.calculate_credibility_matrix()
            
        net_flows = {}
        for a in self.alternatives:
            outgoing = self.credibility_matrix.loc[a, :].sum() - 1
            incoming = self.credibility_matrix.loc[:, a].sum() - 1
            net_flows[a] = outgoing - incoming
            
        sorted_alts = sorted(net_flows.items(), key=lambda x: x[1], reverse=True)
        return sorted_alts

    def run(self):
        print("Running Fuzzy ELECTRE III...")
        self.calculate_concordance_matrix()
        self.calculate_discordance_matrices()
        self.calculate_credibility_matrix()
        ranking = self.distillations()
        
        print("\nGlobal Concordance Matrix:")
        print(self.concordance_matrix.round(3))
        
        print("\nCredibility Matrix:")
        print(self.credibility_matrix.round(3))
        
        print("\nFinal Ranking (Net Flow):")
        for i, (alt, score) in enumerate(ranking):
            print(f"{i+1}. {alt} (Score: {score:.3f})")
