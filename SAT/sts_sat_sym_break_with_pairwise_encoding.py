# sts_sat.py --
from SAT.sat_utilities import exactly_one_bool_sum, at_most_k_np as at_most, at_least_k_np as at_least
from itertools import combinations
from z3 import *


def build_base_boolean_model_sym_break_pairwise_encoding(n):
    assert n % 2 == 0, "n must be even"
    weeks_count = n - 1
    periods_per_week = n // 2
    teams = list(range(1, n + 1))
    weeks = list(range(1, weeks_count + 1))
    periods = list(range(periods_per_week))  # 0..P-1

    base = Solver()

    # plays[w,t,o] boolean (symmetric; no self)
    plays = {}
    for w in weeks:
        for t in teams:
            for o in teams:
                if o == t: continue
                plays[(w, t, o)] = Bool(f"play_week{w}_team{t}_opp{o}")

    # period[w,t,p] one-hot across p
    period = {}
    for w in weeks:
        for t in teams:
            period_vars = []
            for p in periods:
                b = Bool(f"period_w{w}_t{t}_p{p}")
                period[(w, t, p)] = b
                period_vars.append(b)
            # exactly one period per team in a week
            exactly_one_bool_sum(base, period_vars)

    # is_home[w,t] booleans
    is_home = {}
    for w in weeks:
        for t in teams:
            is_home[(w, t)] = Bool(f"is_home_week{w}_team{t}")

    # ----------------------------
    # Hard constraints (translated to Booleans)
    # ----------------------------

    # C1 -- Unique matches per week and period
    # every team plays once a week (exactly one opponent)
    for w in weeks:
        for t in teams:
            candidate_plays = [plays[(w, t, o)] for o in teams if o != t]
            exactly_one_bool_sum(base, candidate_plays)

    # symmetry: plays[w,t,o] == plays[w,o,t]
    for w in weeks:
        for t, o in combinations(teams, 2):
            base.add(plays[(w, t, o)] == plays[(w, o, t)])

    # C2 -- Period consistency for paired teams
    # For each (w,t,o) and each p: plays -> (period[w,t,p] == period[w,o,p])
    for w in weeks:
        for t, o in combinations(teams, 2):
            for p in periods:
                base.add(Implies(plays[(w, t, o)], period[(w, t, p)] == period[(w, o, p)]))

    # C3 -- Two teams per period
    for w in weeks:
        for p in periods:
            bs = [period[(w, t, p)] for t in teams]
            base.add(at_least(*bs, 2))
            base.add(at_most(*bs, 2))

    # C4 -- Each pair of teams plays exactly once
    for t, o in combinations(teams, 2):
        across_weeks = [plays[(w, t, o)] for w in weeks]
        # exactly one of across_weeks is true
        exactly_one_bool_sum(base, across_weeks)

    # C5 -- Home/away consistency
    for w in weeks:
        for t, o in combinations(teams, 2):
            base.add(Implies(plays[(w, t, o)], is_home[(w, t)] == Not(is_home[(w, o)])))

    # C6 -- Maximum period repetition
    for t in teams:
        for p in periods:
            bs = [period[(w, t, p)] for w in weeks]
            base.add(at_most(*bs, 2))

    # Symmetry breaking: Week 1 pairings via circle method
    for t in range(1, n + 1):
        o = n - t + 1
        base.add(plays[(1, t, o)])  # direction fixed by symmetry constraint

    # Fix home for period 0 in week 1 (local anchor)
    for t, o in combinations(teams, 2):
        base.add(Implies(And(plays[(1, t, o)], period[(1, t, 0)]), is_home[(1, t)]))
        base.add(Implies(And(plays[(1, t, o)], period[(1, o, 0)]), Not(is_home[(1, o)])))

    return base, plays, period, is_home, weeks, periods, teams
