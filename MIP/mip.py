from utilities import os_path_join, run_all_models, run_single_model
from MIP.mip_solver import mip_instance_solver
from config import Config


mip_models_list = [
    dict(model_file=os_path_join(Config.MIP_PATH, "STS_MIP_Optimization.mod"), save_name="{}_opt", obj=1000),
    dict(model_file=os_path_join(Config.MIP_PATH, "STS_MIP_Optimization_Sym_Break.mod"), save_name="{}_opt_symbreak", obj=1000),
    dict(model_file=os_path_join(Config.MIP_PATH, "STS_MIP_Decision.mod"), save_name="{}_dec", obj="None"),
    dict(model_file=os_path_join(Config.MIP_PATH, "STS_MIP_Decision_Sym_Break.mod"), save_name="{}_dec_symbreak", obj="None"),
    dict(model_file=os_path_join(Config.MIP_PATH, "STS_MIP_Decision_Sym_Break_No_Implied.mod"), save_name="{}_dec_symbreak_no_implied", obj="None"),
]
mip_models_list = [{**m, "function": mip_instance_solver} for m in mip_models_list]
mip_solver_list = ["highs", "cbc"]


def run_all_models_mip():
    run_all_models(
        models_list=mip_models_list,
        solver_list=mip_solver_list,
        max_n=Config.MAX_TEAMS,
        save_path=os_path_join(Config.BASE_SAVE_PATH, "MIP")
    )


def run_single_model_mip(save_name, n):
    r = run_single_model(save_name, n, mip_models_list)
    return r


