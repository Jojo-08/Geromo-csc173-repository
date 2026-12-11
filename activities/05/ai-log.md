# AI logs

## Partner 1 (tool: …)
| # | Station | Prompt | Answer in 1–2 lines | ✅ / ❌ / ❓ |
|---|---|---|---|---|
| 1 | A | | | |
| 2 | A | | | |
| 3 | A | | | |
| 4 | C | | | |
| 5 | C | | | |
| 6 | C | | | |
| 7 | Catch the AI | | | |

## Partner 2 (tool: Gemini)
| # | Station | Prompt | Answer in 1–2 lines | ✅ / ❌ / ❓ |
|---|---|---|---|---|
| 1 | B | Slide 12 text on V and Q: explain `Vπ(s)` vs `Qπ(s, a)` with a small grid example, and why `Q` can choose actions without transition probabilities while `V` alone cannot. | `Vπ(s)` scores a state while `Qπ(s, a)` scores a state–action pair; `Q` picks actions via `argmax_a Q(s, a)` without knowing transitions, whereas `V` needs `P(s'\|s, a)` and `R(s, a)`. | ✅ |
| 2 | B | If `π(Right\|s₅) = 0.7` and `π(Up\|s₅) = 0.3`, and the agent samples 100 actions, how many will be Right? | Expected ~70 Right (`Binomial(100, 0.7)`, SD ≈ 4.6), not exact 70; matches B1 stochastic runs (65 and 71). | ✅ |
| 3 | B | Is the Slide 5 robot model-based or model-free, and what would it need to become model-based (Slide 13)? | Model-free (tabular Q-learning from `(s, a, r, s')` tuples); needs transition model `P(s'\|s, a)` and reward model `R(s, a)` to be model-based. | ✅ |
| 4 | D | Slide 26–27 tables: explain (<80 words each) (1) why DQN is restricted to discrete actions, (2) what experience replay & target networks do, (3) why REINFORCE has high variance. | DQN uses `argmax Q` over discrete actions; replay & target networks stabilize off-policy DNN Q-learning; REINFORCE updates from full noisy episode returns `Gₜ`. | ✅ |
| 5 | D | How many different 84×84 grayscale images are there if each pixel has 256 levels? Give the answer as a power of 10 and show how you got it. | `256^7056`; `7056 × log₁₀(256) ≈ 16,992.54` → `≈ 3.48 × 10^16,992` (matches Slide 23 demo `≈ 10^16,992`). | ✅ |
| 6 | D | Which algorithm from Slide 27 would you choose to teach a robot arm to reach for a cup, and why? | DDPG (or SAC), both Actor-Critic for continuous control; Slide 27 explicitly lists operating a robotic arm under DDPG. | ✅ |
| 7 | Catch the AI | | | |
