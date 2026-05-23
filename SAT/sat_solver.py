from SAT.sat_utilities import (at_most_k_seq as at_most, at_least_k_seq as at_least,
                               extract_schedule_from_model, print_schedule, convert_result_to_json)
from z3 import *
import time


def sat_instance_solver_for_decision(model_function, n, save_name, solver="z3", obj=None, timeout=300.0, **kwargs):
    start_time = time.time()
    base, plays, period, is_home, weeks, periods, teams = model_function(n)
    W = len(weeks)

    remaining_time = timeout - (time.time() - start_time)

    time_out_without_solutions = False
    conversion_inputs = dict(
        result=[],
        n=n,
        save_name=save_name,
        total_time=timeout,
        obj=obj,
        optimal=True,
        satisfiable=True
    )

    s = Solver()
    s.set("timeout", round(remaining_time * 1000))

    for c in base.assertions():
        s.add(c)

    check = s.check()
    if check == sat:
        m = s.model()
        schedule = extract_schedule_from_model(m, plays, period, is_home, weeks, periods, teams)

        # -------------------
        # ADD FULL LOG PRINTS
        # -------------------
        print(f"SAT Solver | n={n}, weeks={W}, periods/week={len(periods)}")
        print_schedule(m, schedule, is_home, weeks, periods)

        end_time = time.time()
        total_time = end_time - start_time
        print(f"Solve time: {total_time:.2f} sec")

        conversion_inputs["result"] = [m, schedule, weeks, periods, teams]
        conversion_inputs["total_time"] = total_time
        json_result = convert_result_to_json(**conversion_inputs)

        return json_result, time_out_without_solutions
    elif check == unsat:
        conversion_inputs["satisfiable"] = False
    else:
        print("[ERROR] No feasible schedule found (in time limit).")
        conversion_inputs["optimal"] = False
        conversion_inputs["satisfiable"] = False
        time_out_without_solutions = True
    json_result = convert_result_to_json(**conversion_inputs)

    return json_result, time_out_without_solutions


def sat_instance_solver_for_optimization(model_function, n, save_name, solver="z3", obj=None, timeout=300.0, **kwargs):
    start_time = time.time()
    base, plays, period, is_home, weeks, periods, teams = model_function(n)
    W = len(weeks)

    remaining_time = timeout - (time.time() - start_time)

    time_out_without_solutions = False
    conversion_inputs = dict(
        result=[],
        n=n,
        save_name=save_name,
        total_time=timeout,
        obj=obj,
        optimal=True,
        satisfiable=True
    )

    for k in range(1, W + 1):
        s = Solver()
        s.set("timeout", round(remaining_time * 1000))

        for c in base.assertions():
            s.add(c)

        for t in teams:
            lb = (W - k + 1) // 2  # e.g. n=6, lb=(5-1+1)//2=2
            ub = (W + k) // 2  # e.g. n=6, ub=(5+1)//2=3
            home_bools = [is_home[(w, t)] for w in weeks]
            s.add(at_least(*home_bools, lb))
            s.add(at_most(*home_bools, ub))

        check = s.check()
        if check == sat:
            m = s.model()
            schedule = extract_schedule_from_model(m, plays, period, is_home, weeks, periods, teams)

            # -------------------
            # ADD FULL LOG PRINTS
            # -------------------
            print(f"SAT Solver | n={n}, weeks={W}, periods/week={len(periods)}")
            print_schedule(m, schedule, is_home, weeks, periods)

            print("Home counts and imbalance:")
            for t in teams:
                hc = sum(1 for w in weeks if is_true(m.eval(is_home[(w, t)])))
                diff = abs(2 * hc - W)
                print(f"  Team {t}: home={hc}, away={W - hc}, |home-away|={diff}")
            print(f"\nFound minimum max imbalance k = {k}")
            end_time = time.time()
            total_time = end_time - start_time
            print(f"Solve time: {total_time:.2f} sec")

            conversion_inputs["obj"] = int(k)
            conversion_inputs["result"] = [m, schedule, weeks, periods, teams]
            conversion_inputs["total_time"] = total_time
            json_result = convert_result_to_json(**conversion_inputs)

            return json_result, time_out_without_solutions

        end_time = time.time()
        total_time = end_time - start_time
        remaining_time = timeout - total_time

        # Timeout
        if remaining_time <= 5:
            conversion_inputs["optimal"] = False
            conversion_inputs["obj"] = "None"
            time_out_without_solutions = True
            break

    print("[ERROR] No feasible schedule found for any k (in time limit).")
    conversion_inputs["satisfiable"] = False
    conversion_inputs["obj"] = "None"

    if conversion_inputs["optimal"]:  # UNSAT
        end_time = time.time()
        total_time = end_time - start_time
        conversion_inputs["total_time"] = total_time
    json_result = convert_result_to_json(**conversion_inputs)

    return json_result, time_out_without_solutions
