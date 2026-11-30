"""
Phase 55B.2-T7 Evaluation & Contractual Verification Script.
Compares Candidate T7 (PID with Filtered Derivative) against Candidate T5 (PI).
Verifies strict contractual thresholds without prior rounding.
"""

import os
import json
import pandas as pd
import numpy as np

def run_t7_evaluation():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    t5_json_path = os.path.join(script_dir, "phase55b2_tuning_t5_results.json")
    t7_json_path = os.path.join(script_dir, "phase55b2_tuning_t7_results.json")
    
    if not os.path.isfile(t5_json_path):
        raise FileNotFoundError(f"Missing T5 results: {t5_json_path}")
    if not os.path.isfile(t7_json_path):
        raise FileNotFoundError(f"Missing T7 results: {t7_json_path}")
        
    with open(t5_json_path, 'r', encoding='utf-8') as f:
        t5_data = json.load(f)
    with open(t7_json_path, 'r', encoding='utf-8') as f:
        t7_data = json.load(f)
        
    print("=" * 110)
    print("PHASE 55B.2-T7 EVALUATION : CANDIDATE T7 (PID) vs CANDIDATE T5 (PI)")
    print("=" * 110)
    
    thresholds = {
        'S1': 1.00,
        'S2': 2.00,
        'S3': 7.00,
        'S4': 3.00,
        'S5': 7.00
    }
    
    print("\n" + "=" * 110)
    print(f"{'Scénario':<8} | {'Seuil Requis':<13} | {'T5 Overshoot':<14} | {'T7 Overshoot':<14} | {'Écart T7 vs Seuil':<18} | {'Verdict T7'}")
    print("-" * 110)
    
    all_passed = True
    for scen in ['S1', 'S2', 'S3', 'S4', 'S5']:
        thresh = thresholds[scen]
        t5_pct = t5_data[scen]['overshoot_pct']
        t7_pct = t7_data[scen]['overshoot_pct']
        diff_vs_thresh = t7_pct - thresh
        
        # Strict evaluation without rounding
        passed = (t7_pct <= thresh)
        if not passed:
            all_passed = False
            verdict = "FAIL"
        else:
            verdict = "PASS"
            
        sign = "+" if diff_vs_thresh > 0 else ""
        print(f"{scen:<8} | <= {thresh:<8.2f}% | {t5_pct:<13.4f}% | {t7_pct:<13.4f}% | {sign}{diff_vs_thresh:<16.4f}% | {verdict}")
        
    print("=" * 110)
    
    if 'S4b' in t7_data:
        t7_s4b = t7_data['S4b']
        t5_s4b = t5_data.get('S4b', {})
        print(f"\n[SCÉNARIO COMPLÉMENTAIRE] S4b (Rampe lente 0.5 m/s/s de 11.4 à 15.0 m/s) :")
        print(f"  T5 : Overshoot = {t5_s4b.get('overshoot_pct', 0):.3f}%, Omega_max = {t5_s4b.get('omega_max', 0):.3f} rad/s, Clamping = {t5_s4b.get('energy_clipped_MJ', 0):.3f} MJ")
        print(f"  T7 : Overshoot = {t7_s4b['overshoot_pct']:.3f}%, Omega_max = {t7_s4b['omega_max']:.3f} rad/s, Clamping = {t7_s4b['energy_clipped_MJ']:.3f} MJ")
        
    print("\n" + "=" * 110)
    print("COMPARAISON DÉTAILLÉE T5 vs T7 SUR LES GRANDEURS DYNAMIQUES ET ÉNERGÉTIQUES")
    print("=" * 110)
    print(f"{'Scénario':<6} | {'Grandeur':<24} | {'Candidat T5 (PI)':<18} | {'Candidat T7 (PID)':<18} | {'Évolution / Gain':<20}")
    print("-" * 110)
    
    metrics_to_compare = [
        ('omega_max', 'Vitesse max (rad/s)', '{:.4f} rad/s'),
        ('overshoot_pct', 'Survitesse (%)', '{:.4f} %'),
        ('t_settled', 'Temps établ. 2% (s)', '{:.2f} s'),
        ('omega_ss_err', 'Erreur statique (rad/s)', '{:.4f} rad/s'),
        ('max_pitch_rate', 'Vitesse pas max (°/s)', '{:.2f} deg/s'),
        ('pitch_ss', 'Angle pas final (°)', '{:.2f} deg'),
        ('energy_clipped_MJ', 'Énergie écrêtée (MJ)', '{:.3f} MJ'),
        ('clamp_duration_s', 'Durée écrêtage (s)', '{:.3f} s')
    ]
    
    for scen in ['S1', 'S2', 'S3', 'S4', 'S5']:
        print(f"--- {scen} ---")
        for key, label, fmt in metrics_to_compare:
            v5 = t5_data[scen][key]
            v7 = t7_data[scen][key]
            diff = v7 - v5
            v5_str = fmt.format(v5)
            v7_str = fmt.format(v7)
            sign = "+" if diff > 0 else ""
            diff_str = f"{sign}{diff:.4f}"
            print(f"{scen:<6} | {label:<24} | {v5_str:<18} | {v7_str:<18} | {diff_str:<20}")
            
    print("=" * 110)
    print(f"DÉCISION GLOBALE CONTRACTUELLE CANDIDAT T7 : {'TOTALEMENT CONFORME' if all_passed else 'NON CONFORME (AU MOINS UN SEUIL VIOLÉ)'}")
    print("=" * 110)

if __name__ == '__main__':
    run_t7_evaluation()
