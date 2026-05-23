from solution_checker import check_solution
from matplotlib.colors import to_hex
from itertools import permutations
import matplotlib.pyplot as plt
from math import perm
import pandas as pd
import numpy as np
import json
import os


def get_file_absolute_path(system_info):
    current_path, _ = os.path.split(os.path.abspath(system_info))
    current_path = backslash_to_slash(current_path)
    return current_path


def backslash_to_slash(string_value):
    return string_value.replace("\\", "/")


def os_path_join(*paths):
    return os.path.join(*paths).replace("\\", "/")


def get_previous_folder_path(path):
    previous_folder, _ = os.path.split(path)
    previous_folder = backslash_to_slash(previous_folder)
    return previous_folder


def save_json(json_path, json_data):
    folder_path = get_previous_folder_path(json_path)
    os.makedirs(folder_path, exist_ok=True)

    with open(json_path, "w") as f:
        json.dump(json_data, f, indent=4)


def load_json(json_path):
    with open(json_path, "r") as data:
        data = json.load(data)

    return data


def get_model_info_from_save_name(save_name, models_list):
    name_split = save_name.split("_")
    original_solver_name = "{}_" + "_".join(name_split[1:])

    model_info = [m for m in models_list if m["save_name"] == original_solver_name]

    if len(model_info):
        return model_info[0]

    return None


def run_all_models(models_list, solver_list, save_path, max_n, exceptions=()):
    for n in range(4, max_n+2, 2):
        n_result = {}
        number_of_time_outs = 0
        for solver_name in solver_list:
            for model_info in models_list:
                save_name = model_info["save_name"].format(solver_name)

                # If this is an exception skip solving
                is_valid = True
                for exception_tuple in exceptions:
                    if (solver_name, save_name) == exception_tuple:
                        is_valid = False
                        break

                if not is_valid:
                    continue

                # Solve for instance
                instance_solver = model_info["function"]
                instance_solver_args = {
                    **model_info,
                    "n": n, "save_name": save_name,
                    "solver": solver_name,
                    "obj": model_info["obj"]
                }

                print("[INFO] Solving:", instance_solver_args)
                json_result, time_out_without_solutions = instance_solver(**instance_solver_args)

                if time_out_without_solutions:
                    number_of_time_outs += 1

                n_result.update(json_result)

        if number_of_time_outs == len(n_result):
            break

        if len(n_result):
            save_json(json_path=os_path_join(save_path, f"{n}.json"), json_data=n_result)
        else:
            break


def run_single_model(save_name, n, models_list, exceptions=()):
    name_split = save_name.split("_")
    solver_name = name_split[0]

    model_info = get_model_info_from_save_name(save_name, models_list)

    for exception_tuple in exceptions:
        if (solver_name, save_name) == exception_tuple:
            print("[ERROR] No model associated with this name found!")
            return None

    if model_info is None:
        print("[ERROR] No model associated with this name found!")
        return None

    instance_solver = model_info["function"]
    instance_solver_args = {
        **model_info,
        "n": n, "save_name": save_name,
        "solver": solver_name,
        "obj": model_info["obj"]
    }
    json_result, time_out_without_solutions = instance_solver(**instance_solver_args)

    return json_result, time_out_without_solutions


def permute_solution(solution):
    number_of_periods = len(solution)
    number_of_weeks = len(solution[0])

    period_permutations = permutations(np.arange(number_of_periods))
    week_permutations = permutations(np.arange(number_of_weeks))

    number_of_permutations = perm(number_of_periods)
    number_of_permutations += perm(number_of_weeks)
    print(number_of_permutations)

    if number_of_permutations > 1000000:
        return []

    other_valid_solutions = []

    for period_permutation in period_permutations:
        valid_solution = []
        for i in period_permutation:
            valid_solution.append(solution[i])
        other_valid_solutions.append(valid_solution)

    for week_permutation in week_permutations:
        valid_solution = []
        for i in range(number_of_periods):
            valid_solution.append([])
            for j in week_permutation:
                valid_solution[-1].append(solution[i][j])
        other_valid_solutions.append(valid_solution)

    return other_valid_solutions


def visualize_solution(solution, cell_colours=None, color_by_row=False, color_by_column=False, color_map="Accent"):
    number_of_periods = len(solution)
    number_of_weeks = len(solution[0])

    flattened_solution = [[f"{teams[0]}v{teams[1]}" for teams in period] for period in solution]

    week_names = [f"Week {i}" for i in range(1, number_of_weeks + 1)]
    period_names = [f"Period {i}" for i in range(1, number_of_periods + 1)]
    df = pd.DataFrame(flattened_solution, columns=week_names)

    # Plotting
    fig, ax = plt.subplots(figsize=(5, 3))
    ax.axis('off')  # Hide axis

    if cell_colours is None:
        if color_by_row:
            colors = [plt.get_cmap(color_map).colors[i] for i in range(number_of_periods)]
            cell_colours = [[to_hex(colors[i]) for _ in period] for i, period in enumerate(solution)]
        elif color_by_column:
            colors = [plt.get_cmap(color_map).colors[i] for i in range(number_of_weeks)]
            cell_colours = [[to_hex(colors[i]) for i, _ in enumerate(period)] for period in solution]

    # Create table
    ax.table(
        cellText=df.values.astype(str),
        colLabels=df.columns,
        rowLabels=period_names,
        cellColours=cell_colours,
        loc="center",
        cellLoc="center"
    )

    plt.tight_layout()
    plt.show()
    return cell_colours


def home_away_difference_from_solution(solution):
    team_home_counts = {}
    for period in solution:
        for week in period:
            home, away = week

            team_home_counts[home] = team_home_counts.get(home, 0) + 1

    n = len(team_home_counts)
    number_of_matches = n - 1
    differences = [abs(count - (number_of_matches - count)) for count in team_home_counts.values()]
    max_difference = max(differences)
    return max_difference


def convert_results_to_table(path):
    decision_results = {}
    optimization_results = {}
    for json_path in os.scandir(path):
        n = json_path.name.replace(".json", "")
        json_data = load_json(json_path.path)

        decision_results[n] = {}
        optimization_results[n] = {}
        for model_name, model_result in json_data.items():
            string_result = ""
            if model_result["optimal"] and not len(model_result["sol"]):
                string_result = "UNSAT"
            elif not len(model_result["sol"]) and model_result["time"] >= 290:
                string_result = "N/A"

            if "_opt" in model_name:
                if not len(string_result):
                    # string_result = str(home_away_difference_from_solution(model_result["sol"]))
                    string_result = str(model_result["obj"])
                optimization_results[n][model_name] = string_result
            else:
                if not len(string_result):
                    string_result = str(model_result["time"])
                decision_results[n][model_name] = string_result

    return decision_results, optimization_results


def dict_to_latex_table(data):
    # Sort IDs numerically
    sorted_ids = sorted(data.keys(), key=lambda x: int(x))

    # Collect all possible column names from the data
    all_columns = []
    all_formatted_columns = []
    for row in data.values():
        for col in row.keys():
            if col not in all_columns:
                col_formatted = col.replace("_", " ").replace(" opt", "").replace(" dec", "").capitalize()

                all_columns.append(col)
                all_formatted_columns.append(col_formatted)

    # Start LaTeX table
    print(r"\begin{table}[ht]")
    print(r"\centering")
    print(r"\begin{tabular}{c|" + "c" * len(all_columns) + "}")

    # Header row
    header = "ID & " + " & ".join(all_formatted_columns) + r" \\"
    print(header)
    print(r"\hline")

    # Data rows
    for id_key in sorted_ids:
        row = data[id_key]
        values = [row.get(col, "N/A") for col in all_columns]
        print(f"{id_key} & " + " & ".join(values) + r" \\")

    # End LaTeX table
    print(r"\end{tabular}")
    print(r"\caption{Results from all solvers and configurations in the dataset.}")
    print(r"\label{table:tab1}")
    print(r"\end{table}")


def all_feasible_approaches(path_to_results):
    all_feasible = []
    for model in os.scandir(path_to_results):
        model_name = model.name

        for json_file in os.scandir(model.path):
            n = int(json_file.name.replace(".json", ""))

            json_data = load_json(json_file.path)

            for approach_name, approach_info in json_data.items():
                if len(approach_info["sol"]):
                    all_feasible.append({"run_name": approach_name, "n": n, "model": model_name})

    print(all_feasible)


def print_result(r, run_name):
    if r is not None and r[0] is not None:
        if "_opt" in run_name and len(r[0]) and run_name in r[0] and len(r[0][run_name]["sol"]):
            solution = r[0][run_name]["sol"]
            print("Max difference = ", home_away_difference_from_solution(solution))

        if len(r[0]) and run_name in r[0] and len(r[0][run_name]):
            check_result = check_solution(
                r[0][run_name]["sol"],
                obj=r[0][run_name]["obj"],
                time=r[0][run_name]["time"],
                optimal=r[0][run_name]["optimal"]
            )
            print(check_result)
        print(r[0])

