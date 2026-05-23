# Sports Tournament Scheduling

## Docker
### 1. Build
In a terminal, change the directory to the project source directory.
```bash
cd path_to_project_source
```
Run the build command.
```
docker build . -t docker-cdmo-asim-fikirdanis -f Dockerfile
```
### 2. Run
Running the container opens a bash terminal inside the container.
```bash
docker run -it docker-cdmo-asim-fikirdanis
```

## Solvers
All solvers can be run using main.py which supports several options.

```commandline
usage: main.py [-h] [--all] [--cp] [--mip] [--sat] [--run_name RUN_NAME] [--n N] [--max_n MAX_N]
               [--ampl_license AMPL_LICENSE]

options:
  -h, --help            show this help message and exit
  --all                 run all
  --cp                  to run a cp model
  --mip                 to run a sat model
  --sat                 to run a mip model
  --feasible            to run only feasible models
  --save_feasible       to save feasible model results to json
  --run_name            run name used in json file
  --n                   number of teams
  --max_n               max number of teams to test (for --all option) (optional)
  --ampl_license        ampl license (optional)
  
```
### 1. Running All Approaches
For all feasible approaches run the below command. 
If feasible is not mentioned then the software will try every 
possible combination (including the ones that timeout) which takes a lot of time.

If JSON results are needed to be saved on the disk add ```--save_feasible```.
Otherwise, results are only printed on the screen.
```bash
python3.11 main.py --all --feasible
```

```bash
python3.11 main.py --all --feasible --save_feasible
```
To run for a single type of model, e.g. CP, instead of ```--all``` indicate 
that model with either as ```--cp```, ```--sat``` or```--mip```. 

An example to run for all CP models:
```bash
python3.11 main.py --cp --feasible
```

### 2. Running A Single Approach
In order to run a single approach, model should be indicated with 
either ```--cp```, ```--sat``` or```--mip```. 

Run names for the models can be found in the JSON files or in 
all_feasible_approaches.json. 

Number of teams to solve for should be indicated with ```--n number_of_teams```

An example run for CP model gecode_dec_symbreak with 18 teams:
```bash
python3.11 main.py --cp --run_name gecode_dec_symbreak --n 18  
```

