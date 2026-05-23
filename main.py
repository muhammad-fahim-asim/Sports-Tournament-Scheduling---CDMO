from utilities import print_result, load_json, save_json, os_path_join
from SAT.sat import run_single_model_sat, run_all_models_sat
from MIP.mip import run_single_model_mip, run_all_models_mip
from CP.cp import run_single_model_cp, run_all_models_cp
from config import Config
import argparse


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--all', action="store_true", help="run all")
    parser.add_argument('--cp', action="store_true", help="to run a cp model")
    parser.add_argument('--mip', action="store_true", help="to run a sat model")
    parser.add_argument('--sat', action="store_true", help="to run a mip model")
    parser.add_argument('--feasible', action="store_true", help="to run only feasible models")
    parser.add_argument('--save_feasible', action="store_true", help="to save feasible model results to json")
    parser.add_argument('--run_name', type=str, default="", help="run name used in json file")
    parser.add_argument('--n', type=int, default=6, help="number of teams")
    parser.add_argument('--max_n', type=int,
                        default=Config.MAX_TEAMS, help="max number of teams to test (for --all option) (optional)")
    parser.add_argument('--ampl_license', type=str,
                        default=Config.DEFAULT_LICENSE, help="ampl license (optional)")
    opt = parser.parse_args()

    Config.MAX_TEAMS = opt.max_n
    Config.DEFAULT_LICENSE = opt.ampl_license

    r = [None, True]

    # For only feasible
    if opt.feasible:
        feasible_approaches = load_json("all_feasible_approaches.json")

        # Group by model
        grouped_approaches = {}
        for approach in feasible_approaches:
            n = approach["n"]
            run_name = approach["run_name"]
            model_type = approach["model"]

            grouped_approaches[model_type] = grouped_approaches.get(model_type, [])
            grouped_approaches[model_type].append(approach)

        # Determine which models will run
        allowed_models = []
        if opt.all:
            allowed_models = list(grouped_approaches.keys())
        elif opt.cp:
            allowed_models = ["CP"]
        elif opt.sat:
            allowed_models = ["SAT"]
        elif opt.mip:
            allowed_models = ["MIP"]

        # Run all allowed models
        results_to_save = {}
        for model_type in allowed_models:
            approaches = grouped_approaches[model_type]
            result_by_model_type = {}
            # For a single approach
            for approach in approaches:
                n = approach["n"]
                result_by_model_type[n] = result_by_model_type.get(n, {})

                run_name = approach["run_name"]

                if model_type == "CP":
                    r = run_single_model_cp(run_name, n)
                elif model_type == "SAT":
                    r = run_single_model_sat(run_name, n)
                elif model_type == "MIP":
                    r = run_single_model_mip(run_name, n)

                print_result(r, run_name)  # also checks for validity using solution checker

                if r is not None and r[0] is not None and len(r[0]):
                    result_by_model_type[n].update(r[0])

            print("[INFO] All results for ", model_type)
            print(result_by_model_type)

            results_to_save[model_type] = result_by_model_type

        # Save to JSON
        if opt.save_feasible:
            for model_type, model_results_all_n in results_to_save.items():
                group_by_n = {}
                for n, n_result in model_results_all_n.items():
                    if len(n_result):
                        save_json(json_path=os_path_join("res", model_type, f"{n}.json"), json_data=n_result)

    # For all
    elif opt.all:
        run_all_models_cp()
        run_all_models_sat()
        run_all_models_mip()
    # For all cp
    elif opt.cp:
        if not len(opt.run_name):
            run_all_models_cp()
        r = run_single_model_cp(opt.run_name, opt.n)
    # For all sat
    elif opt.sat:
        if not len(opt.run_name):
            run_all_models_sat()
        r = run_single_model_sat(opt.run_name, opt.n)
    # For all mip
    elif opt.mip:
        if not len(opt.run_name):
            run_all_models_mip()
        r = run_single_model_mip(opt.run_name, opt.n)

    print_result(r, opt.run_name)

