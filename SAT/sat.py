from SAT.sts_sat_sym_break_with_pairwise_encoding import build_base_boolean_model_sym_break_pairwise_encoding
from SAT.sat_solver import sat_instance_solver_for_decision, sat_instance_solver_for_optimization
from utilities import os_path_join, run_all_models, run_single_model
from SAT.sts_sat_sym_break import build_base_boolean_model_sym_break
from SAT.sts_sat import build_base_boolean_model
from config import Config


sat_models_list = [
    dict(function=sat_instance_solver_for_optimization, model_function=build_base_boolean_model, save_name="{}_opt", obj=1000),
    dict(function=sat_instance_solver_for_optimization, model_function=build_base_boolean_model_sym_break, save_name="{}_opt_symbreak", obj=1000),
    dict(function=sat_instance_solver_for_optimization, model_function=build_base_boolean_model_sym_break_pairwise_encoding, save_name="{}_opt_symbreak_pairwise", obj=1000),
    dict(function=sat_instance_solver_for_decision, model_function=build_base_boolean_model, save_name="{}_dec", obj="None"),
    dict(function=sat_instance_solver_for_decision, model_function=build_base_boolean_model_sym_break, save_name="{}_dec_symbreak", obj="None"),
    dict(function=sat_instance_solver_for_decision, model_function=build_base_boolean_model_sym_break_pairwise_encoding, save_name="{}_dec_symbreak_pairwise", obj="None"),
]

sat_solver_list = ["z3"]


def run_all_models_sat():
    run_all_models(
        models_list=sat_models_list,
        solver_list=sat_solver_list,
        max_n=Config.MAX_TEAMS,
        save_path=os_path_join(Config.BASE_SAVE_PATH, "SAT")
    )


def run_single_model_sat(save_name, n):
    r = run_single_model(save_name, n, sat_models_list)
    return r


