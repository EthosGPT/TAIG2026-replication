"""One synthetic case. A score measures a stated view, never a funding instruction."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from allocations import priority, shares, fit
from mechanism import eq

# Fictional Harbor in the bilingual simulator. Order follows allocations.ITEMS.
HARBOR = np.array([[.68,.70,.30,.42,.44,.58],
                   [.70,.74,.20,.52,.52,.52],
                   [.68,.72,.28,.44,.46,.58]])

def compare():
    p = priority(HARBOR)
    survey, old, new = shares(p)
    protected = fit(old, new, p[2])
    budgets = np.vstack((survey, old, new, protected, [.49,.17,.34]))
    outcomes = eq(budgets[:,1], budgets[:,2])
    return budgets, outcomes

if __name__ == '__main__':
    print('Harbor | Fictional illustration. All spending shares and outcomes are percentages.')
    print('Plan         Subsidies    Joint      Aid   Growth       Hi       Lo')
    budgets, outcomes = compare()
    for plan, row in zip(('Survey','Old','New','Fit','Gain'),np.column_stack((100*budgets,outcomes))):
        print(f'{plan:<13}'+''.join(f'{x:9.4f}' for x in row))
    print('Growth is expected log technology growth per model time unit.')
    print('Hi and Lo measure the shares still in transition in the two worker groups.')
    print('Compare New with Fit. Can the same growth rate leave fewer workers in transition?')
