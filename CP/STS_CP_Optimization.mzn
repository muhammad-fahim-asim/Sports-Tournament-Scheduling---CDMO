include "globals.mzn";

int: n;                      % must be even
constraint n mod 2 = 0;

int: W = n - 1;              % weeks
int: P = n div 2;            % periods per week

set of int: TEAMS = 1..n;
set of int: WEEKS = 1..W;
set of int: PERIODS = 1..P;


% --- Decision variables ---
array[WEEKS, TEAMS] of var TEAMS: WK;        % at week w, team t is against the number indicated in WK[w, t]
array[WEEKS, TEAMS] of var PERIODS: PR;      % at week w, team t plays in period PR[w, t]
array[WEEKS, TEAMS] of var 0..1: HOME;       % orientation


% --- Core constraints ---
% (C1) Exactly one match per (week,period) 
constraint forall(w in WEEKS)(
  symmetric_all_different([WK[w, t] | t in TEAMS])  % teams are symmetric for the same match (1v2=2v1)
);

% (C2) Each team plays exactly once per week (periods are symmetric for the same match) / Shares the same slot
constraint forall(w in WEEKS, t in TEAMS)(
  PR[w, t] = PR[w, WK[w, t]]  
);

% (C3) Each period occurs twice in a week (for a single match = home + away)
constraint forall(w in WEEKS, p in PERIODS)(
  count_eq([ bool2int(PR[w, t] = p) | t in TEAMS ], 1, 2)
);

% (C4) Every team plays with every other team only once;
constraint forall(t in TEAMS, t2 in TEAMS where t != t2)(
%   count_eq([ bool2int(WK[w, t2] = t) | w in WEEKS ], 1, 1)  % alternative
  sum(w in WEEKS)( bool2int(WK[w, t2] = t) ) = 1
);

% (C5) If one team plays at "home", other should be "away"
constraint forall(w in WEEKS, t in TEAMS)(
  HOME[w, t] = 1 - HOME[w, WK[w, t]]
);

% (C6) Each team plays at most twice in the same period
constraint forall(t in TEAMS, p in PERIODS)(
%   count_geq([ bool2int(PR[w, t] = p) | w in WEEKS ], 1, 2)  % alternative
  sum(w in WEEKS)( bool2int(PR[w, t] = p) ) <= 2
);


% --- Implied constraints ---
%(I1) A team cannot play against itself
constraint forall(w in WEEKS, t in TEAMS)(
  WK[w, t] != t
);

% (I2) n must be even (already ensured above by: constraint n mod 2 = 0)
% (I3) W = n - 1, P = n div 2 (definitions ensure schedule structure)


% --- Optimization: balance home/away (minimal additions) ---
array[TEAMS] of var 0..W: home_count =
  [ sum(w in WEEKS)(HOME[w, t]) | t in TEAMS ];

array[TEAMS] of var 0..W: dev;   % absolute deviation from ideal
constraint forall(t in TEAMS) (
  dev[t] >= home_count[t] - (n - 1 - home_count[t]) /\
  dev[t] >= (n - 1 - home_count[t]) - home_count[t]
);

var 1..W: max_dev;               % worst team imbalance
constraint forall(t in TEAMS) ( max_dev >= dev[t] );


% --- Search strategy ---
solve :: seq_search([
  int_search([ WK[w, t] | w in WEEKS, t in TEAMS ], first_fail, indomain_min),
  int_search([ PR[w, t] | w in WEEKS, t in TEAMS ], first_fail, indomain_min),
  int_search([ HOME[w, t] | w in WEEKS, t in TEAMS ], input_order, indomain_min)
]) minimize max_dev;


% --- Output ---
output [
  "WK = \(WK);\n"
] ++ [
  "max_dev = ", show(max_dev), "\n",
  "home counts = [",
  join(", ", [ show(home_count[t]) | t in TEAMS ]),
  "]\n"
];
