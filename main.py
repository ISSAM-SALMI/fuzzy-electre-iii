from fuzzy_electre import FuzzyElectre, TriangularFuzzyNumber

def main():
    # 1. Define Alternatives and Criteria
    alternatives = ['Option A', 'Option B', 'Option C']
    criteria = ['Critère 1', 'Critère 2', 'Critère 3']
    
    # 2. Define Weights
    poids = [0.4, 0.35, 0.25]

    # 3. Define Fuzzy Scores (Triangular Fuzzy Numbers)
    # Format: (a, b, c)
    scores_flous = {
        'Option A': [
            TriangularFuzzyNumber(3, 4, 5), 
            TriangularFuzzyNumber(6, 7, 8), 
            TriangularFuzzyNumber(2, 3, 4)
        ],
        'Option B': [
            TriangularFuzzyNumber(4, 5, 6), 
            TriangularFuzzyNumber(5, 6, 7), 
            TriangularFuzzyNumber(3, 4, 5)
        ],
        'Option C': [
            TriangularFuzzyNumber(2, 3, 4), 
            TriangularFuzzyNumber(7, 8, 9), 
            TriangularFuzzyNumber(1, 2, 3)
        ]
    }

    # 4. Define Fuzzy Thresholds
    seuils_flous = {
        'indifference': [
            TriangularFuzzyNumber(0, 0, 1), 
            TriangularFuzzyNumber(0, 0, 1), 
            TriangularFuzzyNumber(0, 0, 1)
        ],
        'preference': [
            TriangularFuzzyNumber(1, 2, 3), 
            TriangularFuzzyNumber(1, 2, 3), 
            TriangularFuzzyNumber(1, 2, 3)
        ],
        'veto': [
            TriangularFuzzyNumber(4, 5, 6), 
            TriangularFuzzyNumber(4, 5, 6), 
            TriangularFuzzyNumber(4, 5, 6)
        ]
    }

    print("=== Starting Fuzzy ELECTRE III Analysis ===")
    
    # Initialize the model
    model = FuzzyElectre(
        alternatives=alternatives,
        criteria=criteria,
        weights=poids,
        fuzzy_scores=scores_flous,
        fuzzy_thresholds=seuils_flous
    )

    # Run the analysis
    model.run()
    
    # Optional: Plot fuzzy inputs
    # model.plot_fuzzy_inputs()

if __name__ == "__main__":
    main()
