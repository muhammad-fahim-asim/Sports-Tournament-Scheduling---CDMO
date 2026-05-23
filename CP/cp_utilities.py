import numpy as np


def format_cp_result(result, n):
    home = np.array(result.solution.HOME)
    pr = np.array(result.solution.PR)
    week = np.array(result.solution.WK)

    week_limit = n - 1
    period_limit = n // 2

    formatted_result = np.zeros((period_limit, week_limit, 2), dtype=int)
    for w in range(week_limit):
        for team in range(n):
            p = pr[w, team] - 1
            other_team = week[w, team]
            is_home = home[w, team]
            if is_home:
                formatted_result[p, w, 0] = team + 1
                formatted_result[p, w, 1] = other_team
            else:
                formatted_result[p, w, 1] = team + 1
                formatted_result[p, w, 0] = other_team

    formatted_result = formatted_result.tolist()
    return formatted_result


def convert_result_to_json(result, n, save_name, total_time, obj=None, optimal=True, satisfiable=True, **kwargs):
    formatted_result = []
    if satisfiable:
        formatted_result = format_cp_result(result, n)

    if obj != "None" and result.solution is not None and hasattr(result.solution, "objective"):
        obj = result.solution.objective

    json_result = {
        save_name: {
            "time": int(np.floor(total_time)),
            "optimal": optimal,
            "obj": obj,
            "sol": formatted_result
        }
    }
    return json_result
