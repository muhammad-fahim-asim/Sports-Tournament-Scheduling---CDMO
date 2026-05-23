from z3 import is_true, And, Or, Not, Bool
from itertools import combinations
import numpy as np
import math
import uuid


def random_string():
    return str(uuid.uuid4())


def print_schedule(m, schedule, is_home, weeks, periods):
    for w in weeks:
        print(f"Week {w}:")
        seen = set()
        for p in periods:
            for (t,o,_) in schedule[w][p]:
                if o is None: continue
                key = tuple(sorted((t,o)))
                if key in seen:
                    continue
                seen.add(key)
                t_home = is_true(m.eval(is_home[(w,t)]))
                o_home = is_true(m.eval(is_home[(w,o)]))
                if t_home and not o_home:
                    print(f"  Period {p+1}: Team {t} (home) vs Team {o} (away)")
                elif o_home and not t_home:
                    print(f"  Period {p+1}: Team {o} (home) vs Team {t} (away)")
                else:
                    first, second = (t,o) if t < o else (o,t)
                    print(f"  Period {p+1}: Team {first} (home) vs Team {second} (away)")
        print()


def extract_schedule_from_model(m, plays, period, is_home, weeks, periods, teams):
    schedule = { w: { p: [] for p in periods } for w in weeks }
    opponent_of = { (w,t): None for w in weeks for t in teams }
    for w in weeks:
        for t in teams:
            for o in teams:
                if o == t: continue
                if is_true(m.eval(plays[(w,t,o)])):
                    opponent_of[(w,t)] = o
                    break
    for w in weeks:
        for t in teams:
            p_assigned = None
            for p in periods:
                if is_true(m.eval(period[(w,t,p)])):
                    p_assigned = p
                    break
            home_flag = is_true(m.eval(is_home[(w,t)]))
            o = opponent_of[(w,t)]
            schedule[w][p_assigned].append((t,o,home_flag))
    return schedule


def convert_to_checker_format(schedule, weeks, periods):
    """
    Convert schedule from (t,o,home_flag) to checker-compatible format:
    checker_solution[period][week] = [team, opponent]
    """
    checker_solution = []
    for p in periods:
        period_list = []
        for w in weeks:
            match = None
            for (t, o, home_flag) in schedule[w][p]:
                if o is not None:
                    if home_flag:
                        match = [t, o]
                    else:
                        match = [o, t]
                    break
            if match is None:
                match = [None, None]
            period_list.append(match)
        checker_solution.append(period_list)
    return checker_solution


def convert_result_to_json(result, save_name, total_time, obj=None, optimal=True, satisfiable=True, **kwargs):
    formatted_result = []
    if satisfiable:
        m, schedule, weeks, periods, teams = result
        formatted_result = convert_to_checker_format(schedule, weeks, periods)

    json_result = {
        save_name: {
            "time": int(np.floor(total_time)),
            "optimal": optimal,
            "obj": obj,
            "sol": formatted_result
        }
    }
    return json_result


def at_most_k_seq(*bool_vars_and_k):
    bool_vars = bool_vars_and_k[:-1]
    k = bool_vars_and_k[-1]

    constraints = []
    n = len(bool_vars)
    s = [[Bool(f"s_{i}_{j}" + random_string())
          for j in range(k)] for i in range(n - 1)]
    constraints.append(Or(Not(bool_vars[0]), s[0][0]))
    constraints += [Not(s[0][j]) for j in range(1, k)]

    for i in range(1, n - 1):
        constraints.append(Or(Not(bool_vars[i]), s[i][0]))
        constraints.append(Or(Not(s[i - 1][0]), s[i][0]))
        constraints.append(Or(Not(bool_vars[i]), Not(s[i - 1][k - 1])))
        for j in range(1, k):
            constraints.append(Or(Not(bool_vars[i]),
                                  Not(s[i - 1][j - 1]), s[i][j]))
            constraints.append(Or(Not(s[i - 1][j]), s[i][j]))
        constraints.append(Or(Not(bool_vars[n - 1]), Not(s[n - 2][k - 1])))

    return And(constraints)


def at_least_k_seq(*bool_vars_and_k):
    bool_vars = bool_vars_and_k[:-1]
    k = bool_vars_and_k[-1]
    return at_most_k_seq(*[Not(var) for var in bool_vars], len(bool_vars) - k)


def at_least_k_np(*bool_vars_and_k):
    bool_vars = bool_vars_and_k[:-1]
    k = bool_vars_and_k[-1]
    return at_most_k_np([Not(var) for var in bool_vars], len(bool_vars)-k)


def at_most_k_np(*bool_vars_and_k):
    bool_vars = bool_vars_and_k[:-1]
    k = bool_vars_and_k[-1]
    return And([Or([Not(x) for x in X])
                for X in combinations(bool_vars, k+1)])


def toBinary(num, length = None):
    num_bin = bin(num).split("b")[-1]
    if length:
        return "0" * (length - len(num_bin)) + num_bin
    return num_bin


def at_most_one_bw(*bool_vars_and_k):
    bool_vars = bool_vars_and_k[:-1]

    constraints = []
    n = len(bool_vars)
    m = math.ceil(math.log2(n))
    r = [Bool(f"r_{i}_{random_string()}") for i in range(m)]
    binary_representations = [toBinary(i, m) for i in range(n)]

    for i in range(n):
        for j in range(m):
            phi = Not(r[j])
            if binary_representations[i][j] == "1":
                phi = r[j]
            constraints.append(Or(Not(bool_vars[i]), phi))

    return And(constraints)


def at_least_one_np(*bool_vars_and_k):
    bool_vars = bool_vars_and_k[:-1]
    condition = Or(bool_vars)
    return condition


def exactly_one_bool_sum(solver, bool_vars, at_least_one=at_least_one_np, at_most_one=at_most_one_bw):
    # Exactly one: AtLeast(...) and AtMost(...,1)
    solver.add(at_least_one(*bool_vars, 1))
    solver.add(at_most_one(*bool_vars, 1))
