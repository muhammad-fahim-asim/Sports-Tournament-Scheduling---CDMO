# Parameters
param n;
param W = n - 1;              # weeks
param P = n div 2;            # periods per week

# Sets
set TEAMS = 1..n;
set WEEKS = 1..W;
set PERIODS = 1..P;

# Decision variables
var deltaWeek {WEEKS, TEAMS, TEAMS} binary;
var deltaPeriod {WEEKS, TEAMS, PERIODS} binary;
var deltaHome {WEEKS, TEAMS} binary;

# Variable for optimization
var max_dev integer >= 1, <= W;  # Maximum difference between home and away games

# --- Core constraints ---
# (C1) Each match in a week must involve two distinct teams, and each team participates in exactly one match per week.
# Each team plays against only one team
subject to Row_Sum_C1{w in WEEKS, t in TEAMS}:
    sum {t2 in TEAMS} deltaWeek[w, t, t2] = 1;

# I2 -- Each team is picked only once in a week (plays exactly 1 match)
subject to Col_Sum_C1{w in WEEKS, t2 in TEAMS}:
    sum {t in TEAMS} deltaWeek[w, t, t2] = 1;

# Symmetric - teams are symmetric for the same match (1v2=2v1)
subject to Symmetric_C1{w in WEEKS, t in TEAMS, t2 in TEAMS}:
    deltaWeek[w, t, t2] = deltaWeek[w, t2, t];

# C2 -- Period consistency for paired teams
# When deltaWeek[w,t,t2]=1 (t plays against t2 in week w) then periods are equal
# When deltaWeek[w,t,t2]=0 (t does not play against t2 in week w) then no additional constraints
subject to Sym_Period_LE{w in WEEKS, t in TEAMS, p in PERIODS, t2 in TEAMS: t<t2}:
    deltaPeriod[w,t,p] <= deltaPeriod[w,t2,p] + (1 - deltaWeek[w,t,t2]);

subject to Sym_Period_GE{w in WEEKS, t in TEAMS, p in PERIODS, t2 in TEAMS: t<t2}:
    deltaPeriod[w,t,p] >= deltaPeriod[w,t2,p] - (1 - deltaWeek[w,t,t2]);

# C3 -- Two teams per period:
subject to Twice_In_Week_Constraint{w in WEEKS, p in PERIODS}:
    sum{t in TEAMS} deltaPeriod[w, t, p] = 2;
    
# C4 -- Each pair of teams plays exactly once
subject to Team_vs_Team_Constraint{t in TEAMS, t2 in TEAMS: t <> t2}:
    sum {w in WEEKS} deltaWeek[w, t, t2] = 1;

# C5 -- Home/away consistency
# If one team plays at "home", other should be "away"
# When deltaWeek[w,t,t2]=1 (t plays against t2 in week w) then deltaHome of t is equal to 1-deltaHome of t2
# When deltaWeek[w,t,t2]=0 (t does not play against t2 in week w) then no additional constraints
subject to Sym_Home_LE{w in WEEKS, t in TEAMS, t2 in TEAMS: t < t2}:
    deltaHome[w, t] <= (1 - deltaHome[w, t2]) + (1 - deltaWeek[w, t, t2]);

subject to Sym_Home_GE{w in WEEKS, t in TEAMS, t2 in TEAMS: t < t2}:
    deltaHome[w, t] >= (1 - deltaHome[w, t2])- (1 - deltaWeek[w, t, t2]);

# C6 -- Maximum period repetition
subject to Twice_In_Period_Constraint{t in TEAMS, p in PERIODS}:
    sum {w in WEEKS} deltaPeriod[w, t, p] <= 2;

# Each match is assigned a single period
subject to Single_Period_Per_Match_Constraint{w in WEEKS, t in TEAMS}:
    sum{p in PERIODS} deltaPeriod[w, t, p] = 1;
    
# I1 -- A team cannot play against itself
subject to Not_Against_Itself_Constraint{w in WEEKS, t in TEAMS}:
    deltaWeek[w, t, t] = 0;

# Symmetry breaking
# Fix matches of first week
subject to Fix_Week1_Constraint{t in TEAMS}:
    deltaWeek[1, t, n - t + 1] = 1;

# Fix period for team 1 in week 1 to period 1
subject to Fix_Team1_Week1_To_Period1:
    deltaPeriod[1, 1, 1] = 1;

# Fix home/away for week 1: team 1 is home, team n is away
subject to Fix_Home_Week1_For_Team_1:
    deltaHome[1, 1] = 1;

subject to Fix_Home_Week1__For_Team_n:
    deltaHome[1, n] = 0;

# Home/Away balance constraints
# Calculate the difference between home and away games for each team
subject to Home_Away_Balance_Upper{t in TEAMS}:
    sum{w in WEEKS} (deltaHome[w, t] - (1 - deltaHome[w, t])) <= max_dev;

subject to Home_Away_Balance_Lower{t in TEAMS}:
    sum{w in WEEKS} (deltaHome[w, t] - (1 - deltaHome[w, t])) >= -max_dev;

# Optimization objective
minimize Home_Away_Balance: max_dev;
