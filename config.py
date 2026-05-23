from utilities import get_file_absolute_path, os_path_join


class Config:
    ROOT_DIR = get_file_absolute_path(__file__)
    BASE_SAVE_PATH = os_path_join(ROOT_DIR, "res")

    CP_PATH = os_path_join(ROOT_DIR, "CP")
    SAT_PATH = os_path_join(ROOT_DIR, "SAT")
    SMT_PATH = os_path_join(ROOT_DIR, "SMT")
    MIP_PATH = os_path_join(ROOT_DIR, "MIP")

    MAX_TEAMS = 22
    DEFAULT_LICENSE = "719deff4-a759-4f44-9b1a-abc980311967"
