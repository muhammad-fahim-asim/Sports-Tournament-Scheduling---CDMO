from utilities import os_path_join, run_all_models, run_single_model
from CP.cp_solver import cp_instance_solver
from config import Config


cp_models_list = [
    dict(model_file=os_path_join(Config.CP_PATH, "STS_CP_Optimization.mzn"), save_name="{}_opt", obj=1000),
    dict(model_file=os_path_join(Config.CP_PATH, "STS_CP_Optimization_Sym_Break.mzn"), save_name="{}_opt_symbreak", obj=1000),
    dict(model_file=os_path_join(Config.CP_PATH, "STS_CP_Optimization_Sym_Break_DomWDeg_Search.mzn"), save_name="{}_opt_symbreak_domwdeg_search", obj=1000),
    dict(model_file=os_path_join(Config.CP_PATH, "STS_CP_Decision.mzn"), save_name="{}_dec", obj="None"),
    dict(model_file=os_path_join(Config.CP_PATH, "STS_CP_Decision_Sym_Break.mzn"), save_name="{}_dec_symbreak", obj="None"),
    dict(model_file=os_path_join(Config.CP_PATH, "STS_CP_Decision_Sym_Break_No_Implied.mzn"), save_name="{}_dec_symbreak_no_implied", obj="None"),
]
cp_models_list = [{**m, "function": cp_instance_solver} for m in cp_models_list]
cp_solver_list = ["gecode", "chuffed", "cp-sat"]


def run_all_models_cp():
    run_all_models(
        models_list=cp_models_list,
        solver_list=cp_solver_list,
        save_path=os_path_join(Config.BASE_SAVE_PATH, "CP"),
        max_n=Config.MAX_TEAMS,
        exceptions=[("chuffed", "chuffed_opt_symbreak_domwdeg_search")]  # domWDeg is not implemented in Chuffed
    )


def run_single_model_cp(save_name, n):
    r = run_single_model(save_name, n, cp_models_list, exceptions=[("chuffed", "chuffed_opt_symbreak_domwdeg_search")])
    return r
