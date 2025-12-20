from fuzzy_electre import FuzzyElectre, TriangularFuzzyNumber

def main():
    # 1. Define Alternatives and Criteria
    alternatives = ['A1 (Alpha)', 'A2 (Beta)', 'A3 (Gamma)']
    criteria = ['C1: Cost', 'C2: Quality', 'C3: Delay', 'C4: Flexibility', 'C5: Reputation']
    criteria_types = ['min', 'max', 'min', 'max', 'max']
    
    # 2. Define Weights (Triangular Fuzzy Numbers)
    poids = [
        TriangularFuzzyNumber(0.20, 0.25, 0.30), # C1
        TriangularFuzzyNumber(0.30, 0.35, 0.40), # C2
        TriangularFuzzyNumber(0.10, 0.15, 0.20), # C3
        TriangularFuzzyNumber(0.05, 0.10, 0.15), # C4
        TriangularFuzzyNumber(0.05, 0.10, 0.15)  # C5
    ]

    # 3. Define Fuzzy Scores (Triangular Fuzzy Numbers)
    scores_flous = {
        'A1 (Alpha)': [
            TriangularFuzzyNumber(1.8, 2.0, 2.2),   # C1
            TriangularFuzzyNumber(90, 95, 98),      # C2
            TriangularFuzzyNumber(6, 7, 8),         # C3
            TriangularFuzzyNumber(0.7, 0.8, 0.9),   # C4
            TriangularFuzzyNumber(0.8, 0.9, 1.0)    # C5
        ],
        'A2 (Beta)': [
            TriangularFuzzyNumber(1.5, 1.7, 1.9),   # C1
            TriangularFuzzyNumber(85, 90, 95),      # C2
            TriangularFuzzyNumber(5, 6, 7),         # C3
            TriangularFuzzyNumber(0.6, 0.7, 0.8),   # C4
            TriangularFuzzyNumber(0.5, 0.6, 0.7)    # C5
        ],
        'A3 (Gamma)': [
            TriangularFuzzyNumber(2.0, 2.3, 2.5),   # C1
            TriangularFuzzyNumber(95, 98, 100),     # C2
            TriangularFuzzyNumber(7, 8, 9),         # C3
            TriangularFuzzyNumber(0.8, 0.9, 1.0),   # C4
            TriangularFuzzyNumber(0.7, 0.8, 0.9)    # C5
        ]
    }

    # 4. Define Fuzzy Thresholds
    seuils_flous = {
        'indifference': [
            TriangularFuzzyNumber(0.05, 0.10, 0.15), # C1
            TriangularFuzzyNumber(1, 2, 3),          # C2
            TriangularFuzzyNumber(0.5, 1, 1.5),      # C3
            TriangularFuzzyNumber(0.05, 0.10, 0.15), # C4
            TriangularFuzzyNumber(0.05, 0.10, 0.15)  # C5
        ],
        'preference': [
            TriangularFuzzyNumber(0.20, 0.30, 0.40), # C1
            TriangularFuzzyNumber(3, 5, 7),          # C2
            TriangularFuzzyNumber(1.5, 2, 2.5),      # C3
            TriangularFuzzyNumber(0.15, 0.20, 0.25), # C4
            TriangularFuzzyNumber(0.15, 0.20, 0.25)  # C5
        ],
        'veto': [
            TriangularFuzzyNumber(0.50, 0.60, 0.70), # C1
            TriangularFuzzyNumber(8, 10, 12),        # C2
            TriangularFuzzyNumber(3, 4, 5),          # C3
            TriangularFuzzyNumber(0.30, 0.40, 0.50), # C4
            TriangularFuzzyNumber(0.30, 0.40, 0.50)  # C5
        ]
    }

    print("=== Starting Fuzzy ELECTRE III Analysis: Strategic Supplier Selection ===")
    
    # Initialize the model
    model = FuzzyElectre(
        alternatives=alternatives,
        criteria=criteria,
        weights=poids,
        fuzzy_scores=scores_flous,
        fuzzy_thresholds=seuils_flous,
        criteria_types=criteria_types
    )

    # Run the analysis
    model.run()

if __name__ == "__main__":
    main()
