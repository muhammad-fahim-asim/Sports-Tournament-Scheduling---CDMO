import numpy as np


def format_mip_result(ampl, n):
    def get_index_of_one(array):
        return np.where(array.to_numpy() > 0.5)[0][0]

    week = ampl.getVariable("deltaWeek").get_values().to_pandas()
    period = ampl.getVariable("deltaPeriod").get_values().to_pandas()
    home = ampl.get_variable("deltaHome").get_values().to_pandas()

    week_limit = n - 1
    period_limit = n // 2

    formatted_result = np.zeros((period_limit, week_limit, 2), dtype=int)
    for w in range(week_limit):
        for team in range(n):
            p = get_index_of_one(period.loc[w+1, team+1])
            other_team = get_index_of_one(week.loc[w+1, team+1]) + 1
            is_home = bool(home.loc[w+1, team+1].iloc[0] > 0.5)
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
        formatted_result = format_mip_result(result, n)

    if obj != "None":
        obj = int(result.getObjective("Home_Away_Balance").get_values().to_pandas().to_numpy())

    json_result = {
        save_name: {
            "time": int(np.floor(total_time)),
            "optimal": optimal,
            "obj": obj,
            "sol": formatted_result
        }
    }
    return json_result
