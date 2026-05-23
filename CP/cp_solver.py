from minizinc import Model, Solver, Instance, Status
from CP.cp_utilities import convert_result_to_json
import datetime
import time


def cp_instance_solver(model_file, n, save_name, solver="gecode", obj=None, **kwargs):
    solver = Solver.lookup(solver)
    model = Model(model_file)
    instance = Instance(solver, model)
    instance["n"] = n

    # Solve
    start_time = time.time()
    result = instance.solve(timeout=datetime.timedelta(minutes=5))
    end_time = time.time()
    total_time = end_time - start_time

    json_result, time_out_without_solutions = None, False
    conversion_inputs = dict(
        result=result,
        n=n,
        save_name=save_name,
        total_time=total_time,
        obj=obj,
        optimal=True,
        satisfiable=True
    )

    if result.status == Status.OPTIMAL_SOLUTION:  # solve minimize
        conversion_inputs["optimal"] = True
    elif result.status == Status.SATISFIED and obj != "None":  # solve minimize - didn't find the optimal sol.
        conversion_inputs["optimal"] = False
    elif result.status == Status.SATISFIED:  # solve satisfy
        conversion_inputs["optimal"] = True
    elif result.status == Status.UNSATISFIABLE:
        conversion_inputs["satisfiable"] = False
        conversion_inputs["obj"] = "None"
    elif result.status == Status.UNKNOWN:
        conversion_inputs["optimal"] = False
        conversion_inputs["satisfiable"] = False
        conversion_inputs["obj"] = "None"
        time_out_without_solutions = True

    json_result = convert_result_to_json(**conversion_inputs)

    return json_result, time_out_without_solutions
