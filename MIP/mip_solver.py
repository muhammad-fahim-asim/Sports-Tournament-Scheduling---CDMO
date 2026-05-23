from MIP.mip_utilities import convert_result_to_json
from amplpy import AMPL, modules
from config import Config
import time
modules.activate(Config.DEFAULT_LICENSE)


def mip_instance_solver(model_file, n, save_name, solver="highs", obj=None, **kwargs):
    # Create an AMPL instance
    ampl = AMPL()

    # Set the solver to use
    ampl.set_option("solver", solver)

    # Set timeout by solver
    if solver == "highs":
        ampl.setOption('highs_options', 'time_limit=298 parallel=off')
    elif solver == "cbc":
        ampl.setOption('cbc_options', 'timelim=298')

    # Read the model from file
    ampl.read(model_file)
    ampl.param["n"] = n

    # Solve
    start_time = time.time()
    ampl.solve()
    end_time = time.time()
    total_time = end_time - start_time

    json_result, time_out_without_solutions = None, False
    conversion_inputs = dict(
        result=ampl,
        n=n,
        save_name=save_name,
        total_time=total_time,
        obj=obj,
        optimal=True,
        satisfiable=True
    )

    if ampl.solve_result == "solved":  # optimized solution
        conversion_inputs["optimal"] = True
    elif ampl.solve_result == "solved_limited" or ampl.solve_result == "solved_feas":
        # found solution but didn't find the optimal sol.
        conversion_inputs["optimal"] = False
    elif ampl.solve_result == "unknown" or ampl.solve_result == "limit":
        # timeout
        conversion_inputs["optimal"] = False
        conversion_inputs["satisfiable"] = False
        conversion_inputs["obj"] = "None"
        time_out_without_solutions = True
    else:
        # unsatisfiable
        conversion_inputs["satisfiable"] = False
        conversion_inputs["obj"] = "None"

    json_result = convert_result_to_json(**conversion_inputs)

    return json_result, time_out_without_solutions
