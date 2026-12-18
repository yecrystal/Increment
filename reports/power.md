# Prospective sample size

Assume 2.00% baseline conversion and a 0.50 percentage point absolute minimum detectable increase. At 80% marginal power and two-sided α = 0.025, plan **16,723 controls and 16,723 per email arm**. A shared control and two equally allocated emails require 50,169 assignments. These are example assumptions independent of the historical sample.

The design conservatively uses the first Holm threshold for each comparison in a family of two at 5%. This targets each contrast individually, with no guarantee of rejecting both. Use independent units and fixed follow-up. Replan if assignment is clustered. The CLI takes absolute probability units and a treatment/control allocation ratio.

```sh
uv run --locked python -m increment.experiments.power --baseline 0.02 --mde 0.005 --alpha 0.025 --power 0.8 --ratio 1
```

## Power curve

Inversion of statsmodels' two-sided normal approximation uses pooled null variance and separate alternative proportions. Check sparse settings by simulation before use.

| Control N | Treatment N | Power |
| ---: | ---: | ---: |
| 4,181 | 4,181 | 24.204% |
| 8,362 | 8,362 | 47.553% |
| 12,543 | 12,543 | 66.590% |
| 16,723 | 16,723 | 80.000% |
| 20,904 | 20,904 | 88.601% |
| 25,085 | 25,085 | 93.756% |
| 33,446 | 33,446 | 98.295% |

## Bernoulli simulation

Each scenario uses 20,000 independent binomial count pairs at the designed sizes and a pooled two-sided z test. Brackets give Wilson 95% Monte Carlo intervals for the rejection probability.

- Null · 478 rejections, 2.39% [2.19%, 2.61%]

- Alternative · 16,120 rejections, 80.60% [80.05%, 81.14%]

The analytical target is approximate. Sampling error, discrete counts and the pooled test's estimated standard error can shift the simulated rate.

## Separate continuous endpoint

For control and treatment SDs of 8 and 10 and a mean increase of 0.5 in the same units, allow 6,237 controls and 6,237 treated units at the same alpha and power. This uses a noncentral t approximation with Welch–Satterthwaite degrees of freedom. Recheck assumptions if spending has a large zero mass.

Seed 7112026 · [Configuration](../configs/experiments.json) · [Aggregate evidence](experiments.json)
