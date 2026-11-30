# Synthetic note (this is an example, not a real paper)

We measured the cooling of a stirred vessel at a constant ambient temperature and
fitted the first-order model

    dT/dt = -k (T - T_amb)

to the two runs below. The least-squares fit gives

**k = 0.0427 min^-1** (Table 1), with the half-time **t_1/2 = 16.2 min**.

Table 1 — fitted rate constant

| run | k (min^-1) |
|---|---|
| A | 0.0427 |
| B | 0.0426 |

The fit was performed by explicit Euler integration with a **time step of
0.05 min**; the step is not stated in the table but is the value in the
reference implementation.
