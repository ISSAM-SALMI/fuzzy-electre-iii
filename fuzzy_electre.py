import numpy as np
import pandas as pd
import skfuzzy as fuzz
import matplotlib.pyplot as plt

class TriangularFuzzyNumber:
    """
    Represents a Triangular Fuzzy Number (TFN) (a, b, c).
    """
    def __init__(self, a, b, c):
        self.a = a
        self.b = b
        self.c = c

    def __repr__(self):
        return f"({self.a}, {self.b}, {self.c})"

    def defuzzify_gmir(self):
        """
        Defuzzifies the TFN using Graded Mean Integration Representation (GMIR).
        Formula: P(A) = (a + 4b + c) / 6  (Standard) or (a + 2b + c) / 4 (Chen)
        We will use the standard (a + 4b + c) / 6 for better centrality.
        """
        return (self.a + 4 * self.b + self.c) / 6

    def to_array(self):
        return np.array([self.a, self.b, self.c])

class FuzzyElectre:
    def __init__(self, alternatives, criteria, weights, fuzzy_scores, fuzzy_thresholds):
        """
        Initialize the Fuzzy ELECTRE III model.
        
        :param alternatives: List of alternative names.
        :param criteria: List of criterion names.
        :param weights: List of weights (sum should be 1).
        :param fuzzy_scores: Dictionary {alternative: [TriangularFuzzyNumber for each criterion]}.
        :param fuzzy_thresholds: Dictionary {'indifference': [TFN], 'preference': [TFN], 'veto': [TFN]}.
        """
        self.alternatives = alternatives
        self.criteria = criteria
        self.weights = np.array(weights)
        self.fuzzy_scores = fuzzy_scores
        self.fuzzy_thresholds = fuzzy_thresholds
        
        self.n_alts = len(alternatives)
        self.n_crit = len(criteria)
        
        # Pre-calculate defuzzified values for ELECTRE III logic
        self.crisp_scores = pd.DataFrame(index=alternatives, columns=criteria)
        self.crisp_thresholds = {
            'q': [], # Indifference
            'p': [], # Preference
            'v': []  # Veto
        }
        
        self._defuzzify_data()

    def _defuzzify_data(self):
        """
        Convert fuzzy data to crisp values using GMIR for the ELECTRE III algorithm.
        This allows using the standard ELECTRE III logic on fuzzy data.
        """
        print("--- Defuzzification (GMIR) ---")
        # Defuzzify Scores
        for alt in self.alternatives:
            scores = []
            for i, f_score in enumerate(self.fuzzy_scores[alt]):
                val = f_score.defuzzify_gmir()
                scores.append(val)
            self.crisp_scores.loc[alt] = scores
        
        print("Crisp Scores Matrix:")
        print(self.crisp_scores)
        print("\n")

        # Defuzzify Thresholds
        for i in range(self.n_crit):
            q = self.fuzzy_thresholds['indifference'][i].defuzzify_gmir()
            p = self.fuzzy_thresholds['preference'][i].defuzzify_gmir()
            v = self.fuzzy_thresholds['veto'][i].defuzzify_gmir()
            
            self.crisp_thresholds['q'].append(q)
            self.crisp_thresholds['p'].append(p)
            self.crisp_thresholds['v'].append(v)
            
        print("Crisp Thresholds (q, p, v):")
        print(pd.DataFrame(self.crisp_thresholds, index=self.criteria))
        print("\n")

    def calculate_concordance_matrix(self):
        """
        Calculates the global concordance matrix.
        """
        concordance_matrix = pd.DataFrame(0.0, index=self.alternatives, columns=self.alternatives)
        
        for a in self.alternatives:
            for b in self.alternatives:
                if a == b:
                    continue
                
                c_ab = 0
                for j in range(self.n_crit):
                    g_a = self.crisp_scores.loc[a].iloc[j]
                    g_b = self.crisp_scores.loc[b].iloc[j]
                    q = self.crisp_thresholds['q'][j]
                    p = self.crisp_thresholds['p'][j]
                    
                    # Marginal Concordance c_j(a, b)
                    # Assuming all criteria are to be maximized (benefit criteria)
                    if g_a + q >= g_b:
                        c_j = 1.0
                    elif g_a + p < g_b:
                        c_j = 0.0
                    else:
                        # Linear interpolation
                        c_j = (g_a + p - g_b) / (p - q)
                    
                    c_ab += self.weights[j] * c_j
                
                concordance_matrix.loc[a, b] = c_ab
        
        self.concordance_matrix = concordance_matrix
        return concordance_matrix

    def calculate_discordance_matrices(self):
        """
        Calculates discordance matrices for each criterion.
        Returns a dictionary of DataFrames.
        """
        discordance_matrices = {}
        
        for j in range(self.n_crit):
            df = pd.DataFrame(0.0, index=self.alternatives, columns=self.alternatives)
            p = self.crisp_thresholds['p'][j]
            v = self.crisp_thresholds['v'][j]
            
            for a in self.alternatives:
                for b in self.alternatives:
                    if a == b:
                        continue
                    
                    g_a = self.crisp_scores.loc[a].iloc[j]
                    g_b = self.crisp_scores.loc[b].iloc[j]
                    
                    # Marginal Discordance d_j(a, b)
                    if g_a + p >= g_b:
                        d_j = 0.0
                    elif g_a + v < g_b:
                        d_j = 1.0
                    else:
                        # Linear interpolation
                        d_j = (g_b - g_a - p) / (v - p)
                    
                    df.loc[a, b] = d_j
            
            discordance_matrices[self.criteria[j]] = df
            
        self.discordance_matrices = discordance_matrices
        return discordance_matrices

    def calculate_credibility_matrix(self):
        """
        Calculates the credibility matrix S(a, b).
        S(a, b) = C(a, b) if no veto.
        Else S(a, b) = C(a, b) * Product((1 - d_j(a, b)) / (1 - C(a, b))) for j where d_j > C(a, b).
        """
        credibility_matrix = pd.DataFrame(0.0, index=self.alternatives, columns=self.alternatives)
        
        for a in self.alternatives:
            for b in self.alternatives:
                if a == b:
                    continue
                
                c_ab = self.concordance_matrix.loc[a, b]
                s_ab = c_ab
                
                # Check for veto
                veto_factor = 1.0
                for j in range(self.n_crit):
                    d_j = self.discordance_matrices[self.criteria[j]].loc[a, b]
                    
                    if d_j > c_ab:
                        veto_factor *= (1 - d_j) / (1 - c_ab)
                
                s_ab = c_ab * veto_factor
                credibility_matrix.loc[a, b] = s_ab
                
        self.credibility_matrix = credibility_matrix
        return credibility_matrix

    def distillations(self):
        """
        Performs the distillation process (Descending and Ascending) to rank alternatives.
        """
        # This is a simplified implementation of the distillation process
        # 1. Determine lambda_max
        # 2. Determine lambda_cutoff
        # 3. Determine qualification
        # 4. Rank
        
        # For simplicity in this example, we will use the Net Flow Score from the Credibility Matrix
        # Net Flow = Sum(S(a, x)) - Sum(S(x, a))
        # This is a common simplification when full distillation is too complex for a basic script,
        # but let's try to implement a basic ranking based on Net Credibility.
        
        net_flows = {}
        for a in self.alternatives:
            outgoing = self.credibility_matrix.loc[a, :].sum()
            incoming = self.credibility_matrix.loc[:, a].sum()
            net_flows[a] = outgoing - incoming
            
        ranking = sorted(net_flows.items(), key=lambda x: x[1], reverse=True)
        return ranking

    def run(self):
        print("--- Step 1: Concordance Matrix ---")
        cm = self.calculate_concordance_matrix()
        print(cm)
        print("\n")
        
        print("--- Step 2: Discordance Matrices ---")
        dms = self.calculate_discordance_matrices()
        for crit, dm in dms.items():
            print(f"Discordance ({crit}):")
            print(dm)
        print("\n")
        
        print("--- Step 3: Credibility Matrix ---")
        sm = self.calculate_credibility_matrix()
        print(sm)
        print("\n")
        
        print("--- Step 4: Final Ranking (Net Flow) ---")
        ranking = self.distillations()
        for rank, (alt, score) in enumerate(ranking, 1):
            print(f"{rank}. {alt} (Score: {score:.4f})")
            
        return ranking

    def plot_fuzzy_inputs(self):
        """
        Uses scikit-fuzzy to plot the fuzzy numbers for the first alternative as an example.
        """
        try:
            fig, ax = plt.subplots()
            x = np.arange(0, 11, 0.1)
            
            alt = self.alternatives[0]
            for i, crit in enumerate(self.criteria):
                tfn = self.fuzzy_scores[alt][i]
                # Create membership function
                mfx = fuzz.trimf(x, [tfn.a, tfn.b, tfn.c])
                ax.plot(x, mfx, label=f"{alt} - {crit}")
                
            ax.set_title(f"Fuzzy Scores for {alt}")
            ax.legend()
            plt.show()
        except Exception as e:
            print(f"Could not plot: {e}")

