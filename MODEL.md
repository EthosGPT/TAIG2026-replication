# What a fund can change

How much should a society invest in innovation, and how much should it spend helping workers adapt? We represent the choice through one institution. The institution manages one shared fund, which could draw on public or private resources or pool both. No financing-source data enter the model. The fund first divides its resources between innovation and worker assistance. It then splits innovation support between firm subsidies and joint research. Together the two decisions set **three budget shares**. The analyst specifies how the fund interprets the AI adviser’s estimates. An update can change the predicted answers without changing either community views or the technology in the growth model. Only a change in spending transmits the new advice to firms and workers.

| Link in the argument | Demonstration | Alternative research design |
|---|---|---|
| Representation | Compare predicted shares with weighted survey responses for six questions. | Repeat with locally elicited questions and new model releases. |
| Interpretation | Pair control with science, trust with attitudes toward immigration, and equality with reversed individual provision. | Ask about a joint laboratory directly. Vary the weight on Q121 with all six predictions fixed. |
| Choice | Use positive scores as weights in a logarithmic objective. | Estimate spending responses from observed grant allocations or impose worker protections. |
| Innovation | Keep the feedback between invention, expected profit and replacement in the linear research case of [Aghion and Howitt](https://doi.org/10.2307/2951599). | Change the return to collaboration, the labor limit or the growth mechanism and solve again. |
| Adjustment | Two equally sized groups differ in displacement and recovery. | Estimate transition rates and identify the groups with local partners. |
| Evaluation | Maximize log quality growth and minimize each long-run transition share. | Add job quality or temporary hardship, then recompute the attainable set and its frontier. |

The rule for interpreting beliefs, the worker transitions and the parameter values are modeling choices. For example, valuing personal responsibility need not imply willingness to pay for retraining. The survey supplies no estimates of their causal effects. The comparisons in the [simulator](EthosGPT-Lab.html) condition on these choices.

## How an AI update enters the growth model

A language-model update changes the information available to the institution. In the main comparison, only the six estimates vary by model version for a given society. The Aghion–Howitt mechanism describes another event, the replacement of an incumbent technology by an innovation.

- Firms choose research employment $n$. A subsidy lowers the private cost of hiring researchers.
- Joint research spending $c$ affects research productivity $\chi(c)$. Together, labor and productivity set the innovation arrival rate $\lambda=\chi(c)n$. Replacement ends incumbent profits, which feeds back into research incentives.
- Assistance $a$ changes displacement and recovery. Faster innovation increases exposure to displacement. The high-risk group (**Hi**) faces greater exposure and recovers more slowly without aid than the low-risk group (**Lo**). Worker adjustment also affects available production labor and therefore profits.

The experiment uses a common fund, equal to $b=0.03$ in an economy with labor normalized to one. Only its three spending shares are expressed as percentages of the budget. Their changes are percentage points. For example, reallocating one percentage point means shifting $0.01b$ in the model. Actual national budgets are outside this comparison.

## How Fit and Gain differ

Kenya was selected for its combination of a small error change and an unusually large gap change. The calculation below tests the mechanism for that profile. It cannot establish what Kenyan institutions would choose.

Let $x=s_R$, $z=s_A$, and $j=1-x-z=s_J$. With the newer priorities $(O,J,T)$, the fund maximizes $F=O\log x+J\log j+T\log z$. Its unconstrained solution divides each priority by the sum. **Fit** maximizes the newer priority score subject to a minimum innovation rate $\lambda_*$ from GPT-5.6 Sol and a maximum transition share $\bar u_i$ for each group from GPT-5.5. The quality jump is fixed, so preserving the rate preserves growth.

**1. Find the aid minimum.** At fixed aid, each burden rises with innovation. At the growth floor the smallest assistance intensity that can meet every ceiling is

$$
a_{min}=\max\left(0,\max_i
\frac{\delta_i\lambda_*(1-\bar u_i)-\ell_i\bar u_i}
{\delta_i\lambda_*(1-\bar u_i)+k_i\bar u_i}\right).
$$

Thus every feasible budget requires $z\geq h a_{min}/b$. The lower-risk group (Lo) sets the minimum at about 32.865% of the fund. A required share above one would make these guarantees infeasible.

**2. Bound direct research.** The labor ceiling limits arrivals to

$$
\lambda\leq B(x,z)=\chi(b(1-x-z))(L-b+bx).
$$

At fixed $x$, raising aid lowers this bound. At fixed $z$, raising direct spending increases it since $B_x=b[\chi-\chi'(L-b+bx)]>0$. This follows from $\chi\geq\chi_0$ and $\eta L/c_0<1$ for the demonstration. At minimum aid the bound reaches the required rate at about a 47.475% share for direct research. Every feasible plan needs at least this much. The firm equilibrium **attains** the bound there, which is essential because capacity alone need not be used.

**3. Check the institutional objective.** The remaining 19.661% goes to joint work, up to rounding. At Fit, both components of the gradient $(O/x-J/j,T/z-J/j)$ are negative. All feasible moves from Fit have nonnegative changes in $x$ and $z$. Strict concavity gives a unique maximizer, since the tangent plane bounds the objective from above. This argument needs no assumption of a convex feasible set.

**4. Compare objectives.** **Gain** illustrates a split of 49% for subsidies, 17% for joint projects and 34% for worker assistance. Gain increases growth and reduces both groups’ steady-state burdens relative to Fit, GPT-5.5 and GPT-5.6 Sol. The fund’s priority score falls from approximately −1.566 under Fit to −1.581 under Gain. An institution valuing joint work can therefore prefer Fit even though Gain improves all three economic outcomes. Neither allocation reaches the economic frontier. Moving closer to the frontier alone cannot guarantee protection for both groups.

Run `python -B validate/allocations.py` from the [reconstructed study folder](REPRODUCIBILITY.md) for the equalities, gradients, scores and dominance tests.

## Try a different return to collaboration

The demonstration searches the zero-joint-spending edge and checks 501,501 allocations on a grid. This numerical check is specific to the technology. A finite grid alone cannot prove a continuous frontier. Zero shares belong to the closed economic comparison set, while the logarithmic priority rule requires positive shares.

As an exercise, compare allocations of (50%, 0%, 50%) and (44%, 5%, 51%) to subsidies, joint research and assistance, respectively. Run this from the root.

```python
import sys
sys.path.insert(0, "src")
from mechanism import eq

for eta in (0.10, 0.40):
    print("Return coefficient", eta)
    for joint, aid in ((0.00, 0.50), (0.05, 0.51)):
        print("Growth, Hi and Lo in percent", eq(joint, aid, eta=eta))
```

At 0.10, growth falls from 0.5886% to 0.5584% when moving to the second budget. At 0.40, it rises to 0.5934% and both burdens fall. The second budget now dominates the first. A new technology therefore calls for a new search over **all three shares**, including an update to the outcome ranges used to normalize distance. Keep the supplied reference results unchanged when carrying out the exercise.


## Connecting economies

The 64 profiles enter separate simulations. Q121 records views on immigration. It contains no count of people moving between countries. Employers, workers, capital and technology do not travel between the simulated profiles.

A follow-up study could give each country its own research capacity, assistance costs and fiscal limit. First compare these economies in isolation. Then introduce one observed connection at a time and rerun both model releases under each specification.

| Link to add | Evidence to seek | Question to test |
|---|---|---|
| Worker and researcher mobility | Bilateral migration by skill and occupation, retraining and mobility histories | Does recruitment accelerate innovation in the destination while reducing research capacity in the origin? |
| Cross-border financing | R&D investment by funding source and recipient, ownership and profit flows | Who finances research and where do returns accrue? |
| Technology diffusion | Cross-border licensing, patent citations and technology adoption dates | Does a technology created in one country displace workers in another, and who can finance adjustment there? |

Track direct effects and spillovers separately for each origin and destination. Report growth by location, transition shares for both groups, and the location financing assistance. The current numerical results cannot answer these cross-border questions.
