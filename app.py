import streamlit as st
import pandas as pd
import numpy as np
from fuzzy_electre import FuzzyElectre, TriangularFuzzyNumber

# Page Configuration
st.set_page_config(page_title="Fuzzy ELECTRE III", layout="wide")

st.title("Fuzzy ELECTRE III - Multi-Criteria Decision Analysis")
st.markdown("""
This application implements the **Fuzzy ELECTRE III** method for decision making under uncertainty.
You can define alternatives, criteria, weights, and fuzzy evaluations (Triangular Fuzzy Numbers).
""")

# --- Sidebar: Configuration ---
st.sidebar.header("Configuration")

# 1. Dimensions
n_alts = st.sidebar.number_input("Number of Alternatives", min_value=2, max_value=10, value=3)
n_crit = st.sidebar.number_input("Number of Criteria", min_value=1, max_value=10, value=3)

# --- Main Area: Inputs ---

# 2. Define Names
st.subheader("1. Definitions")
col1, col2 = st.columns(2)

with col1:
    st.markdown("**Alternatives**")
    alt_names = []
    for i in range(n_alts):
        default_name = f"Option {chr(65+i)}" # Option A, Option B...
        name = st.text_input(f"Alternative {i+1} Name", value=default_name, key=f"alt_name_{i}")
        alt_names.append(name)

with col2:
    st.markdown("**Criteria**")
    crit_names = []
    weights = []
    for i in range(n_crit):
        default_name = f"Critère {i+1}"
        c_col_1, c_col_2 = st.columns([2, 1])
        name = c_col_1.text_input(f"Criterion {i+1} Name", value=default_name, key=f"crit_name_{i}")
        weight = c_col_2.number_input(f"Weight {i+1}", value=1.0/n_crit, min_value=0.0, max_value=1.0, step=0.05, key=f"weight_{i}")
        crit_names.append(name)
        weights.append(weight)

# Normalize weights if needed (optional warning)
if abs(sum(weights) - 1.0) > 0.001:
    st.warning(f"Warning: Sum of weights is {sum(weights):.2f}. It is recommended that they sum to 1.0.")

# 3. Thresholds (Indifference, Preference, Veto)
st.subheader("2. Fuzzy Thresholds (q, p, v)")
st.info("Enter Triangular Fuzzy Numbers (a, b, c) for Indifference (q), Preference (p), and Veto (v) thresholds for each criterion.")

thresholds_data = {
    'indifference': [],
    'preference': [],
    'veto': []
}

# Default values logic to match the user's example if dimensions match
defaults_q = [(0, 0, 1)] * n_crit
defaults_p = [(1, 2, 3)] * n_crit
defaults_v = [(4, 5, 6)] * n_crit

for i, crit in enumerate(crit_names):
    with st.expander(f"Thresholds for {crit}", expanded=False):
        c1, c2, c3 = st.columns(3)
        
        # Indifference (q)
        with c1:
            st.markdown("Indifference (q)")
            qa = st.number_input(f"q_a ({crit})", value=float(defaults_q[i][0]), key=f"qa_{i}")
            qb = st.number_input(f"q_b ({crit})", value=float(defaults_q[i][1]), key=f"qb_{i}")
            qc = st.number_input(f"q_c ({crit})", value=float(defaults_q[i][2]), key=f"qc_{i}")
            thresholds_data['indifference'].append(TriangularFuzzyNumber(qa, qb, qc))
            
        # Preference (p)
        with c2:
            st.markdown("Preference (p)")
            pa = st.number_input(f"p_a ({crit})", value=float(defaults_p[i][0]), key=f"pa_{i}")
            pb = st.number_input(f"p_b ({crit})", value=float(defaults_p[i][1]), key=f"pb_{i}")
            pc = st.number_input(f"p_c ({crit})", value=float(defaults_p[i][2]), key=f"pc_{i}")
            thresholds_data['preference'].append(TriangularFuzzyNumber(pa, pb, pc))

        # Veto (v)
        with c3:
            st.markdown("Veto (v)")
            va = st.number_input(f"v_a ({crit})", value=float(defaults_v[i][0]), key=f"va_{i}")
            vb = st.number_input(f"v_b ({crit})", value=float(defaults_v[i][1]), key=f"vb_{i}")
            vc = st.number_input(f"v_c ({crit})", value=float(defaults_v[i][2]), key=f"vc_{i}")
            thresholds_data['veto'].append(TriangularFuzzyNumber(va, vb, vc))

# 4. Fuzzy Scores
st.subheader("3. Fuzzy Scores (Performance Matrix)")
st.info("Enter the performance of each alternative on each criterion as a Triangular Fuzzy Number (a, b, c).")

# Default scores logic (simplified random or fixed pattern if not matching example)
# We'll try to map the example values if indices match, else default to (1,2,3)
example_scores = [
    [(3,4,5), (6,7,8), (2,3,4)], # A
    [(4,5,6), (5,6,7), (3,4,5)], # B
    [(2,3,4), (7,8,9), (1,2,3)]  # C
]

fuzzy_scores = {}

tabs = st.tabs(alt_names)

for idx_alt, alt in enumerate(alt_names):
    with tabs[idx_alt]:
        st.markdown(f"**Scores for {alt}**")
        alt_scores = []
        for idx_crit, crit in enumerate(crit_names):
            # Determine default
            if idx_alt < 3 and idx_crit < 3:
                def_val = example_scores[idx_alt][idx_crit]
            else:
                def_val = (1.0, 2.0, 3.0)
            
            col_a, col_b, col_c = st.columns([1, 1, 1])
            with col_a:
                sa = st.number_input(f"{crit} (a)", value=float(def_val[0]), key=f"s_{idx_alt}_{idx_crit}_a")
            with col_b:
                sb = st.number_input(f"{crit} (b)", value=float(def_val[1]), key=f"s_{idx_alt}_{idx_crit}_b")
            with col_c:
                sc = st.number_input(f"{crit} (c)", value=float(def_val[2]), key=f"s_{idx_alt}_{idx_crit}_c")
            
            alt_scores.append(TriangularFuzzyNumber(sa, sb, sc))
        fuzzy_scores[alt] = alt_scores

# --- Calculation ---
st.markdown("---")
if st.button("Run Fuzzy ELECTRE III Analysis", type="primary"):
    try:
        # Initialize Model
        model = FuzzyElectre(
            alternatives=alt_names,
            criteria=crit_names,
            weights=weights,
            fuzzy_scores=fuzzy_scores,
            fuzzy_thresholds=thresholds_data
        )
        
        # Run Steps
        st.success("Model initialized successfully!")
        
        # 1. Defuzzification (Hidden or Expandable)
        with st.expander("Step 0: Defuzzified Data (GMIR)", expanded=False):
            st.write("Crisp Scores:")
            st.dataframe(model.crisp_scores)
            st.write("Crisp Thresholds:")
            st.dataframe(pd.DataFrame(model.crisp_thresholds, index=crit_names))

        # 2. Concordance
        st.subheader("Step 1: Concordance Matrix")
        cm = model.calculate_concordance_matrix()
        st.dataframe(cm.style.background_gradient(cmap='Greens', axis=None))

        # 3. Discordance
        st.subheader("Step 2: Discordance Matrices")
        dms = model.calculate_discordance_matrices()
        
        # Display discordance matrices in tabs
        disc_tabs = st.tabs(crit_names)
        for i, crit in enumerate(crit_names):
            with disc_tabs[i]:
                st.write(f"Discordance Matrix for **{crit}**")
                st.dataframe(dms[crit].style.background_gradient(cmap='Reds', axis=None))

        # 4. Credibility
        st.subheader("Step 3: Credibility Matrix")
        cred_matrix = model.calculate_credibility_matrix()
        st.dataframe(cred_matrix.style.background_gradient(cmap='Blues', axis=None))

        # 5. Ranking
        st.subheader("Step 4: Final Ranking")
        ranking = model.distillations()
        
        # Create a nice dataframe for ranking
        rank_df = pd.DataFrame(ranking, columns=['Alternative', 'Net Flow Score'])
        rank_df.index = rank_df.index + 1
        st.table(rank_df)
        
        # Winner
        winner = ranking[0][0]
        st.balloons()
        st.success(f"The best alternative is **{winner}**")

    except Exception as e:
        st.error(f"An error occurred during calculation: {e}")
