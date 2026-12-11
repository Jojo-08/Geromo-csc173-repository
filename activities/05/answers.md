# Ask, Verify, Teach: Deep RL

Pair number:  · Partner 1: (name, student ID, AI tool) · Partner 2: (Johann Sebastian Y. Geromo, 2023-0238, Gemini) · Partner 3 (group of 3 only):

## Warm-up (each partner, before comparing)

### Partner 1
- **W1.** 
- **W2.** γ ≈ 
- **W3.** 

### Partner 2
- **W1.** Instead of being told the right answer, a reinforcement learning agent receives a **scalar reward signal** from the environment after taking an action and learns through trial-and-error feedback.
- **W2.** γ ≈ 0.84
- **W3.** Take the **longer path through the middle**, because walking right next to the cliff carries a 10% risk of slipping off which lowers expected return compared to the safer detour

## Station A (Partner 1)

### Explore
- **A1.** 
- **A2.** 
- **A3.** 

### Verify
- **Prompt 1:** 
- **Prompt 2:** 
- **Prompt 3 (own):** 

### Summary (3 bullets)
- 
- 
- 

### Quiz question for Partner 2 (answer at the bottom of this file)
- 

## Station B (Partner 2)

### Explore
- **B1.** Deterministic (`π(s₅) = Right`, 100 samples): **Right = 100, Up = 0, Left = 0, Down = 0** (100% Right). Stochastic (`π(Right|s₅) = 0.70, π(Up|s₅) = 0.30`): **Run 1** (100 samples) → **Right = 65 (65%), Up = 35 (35%)**; **Run 2** (100 samples after Reset counts) → **Right = 71 (71%), Up = 29 (29%)** (Left = 0, Down = 0 in both runs).
- **B2.** At `π(Right|s₅) = 0.50`, both the **Right** and **Up** arrows have equal thickness and opacity, each labeled `0.50`. At `π(Right|s₅) = 1.00`, the **Up** arrow disappears completely leaving only one thick, fully opaque **Right** arrow labeled `1.00` (identical to the deterministic policy).
- **B3.** Cell right next to the trophy: **`−1`**. Cell where the agent starts (next to the robot): **`−7`**. A value of **`−8`** means it takes **8 steps** from that cell to reach the trophy along the optimal path (since each step costs `−1`).

### Verify
- **Prompt 1:** ✅ Verified against Slides 12–13. `Vπ(s) = Eπ[Gₜ | Sₜ = s]` scores a state under policy `π`, while `Qπ(s, a) = Eπ[Gₜ | Sₜ = s, Aₜ = a]` scores taking action `a` in state `s` first and then following `π`. With `Q`, the agent picks actions directly (`argmax_a Q(s, a)`) without knowing `P(s'|s, a)`, whereas with only `V(s')` it needs the transition model `P(s'|s, a)` and reward model `R(s, a)` to know which next states each action leads to.
- **Prompt 2:** ✅ Verified against B1 counts (`65` and `71` Right out of 100) and Slide 11. The AI correctly stated **about 70** (expected value `100 × 0.7 = 70`), not *exact* 70, because each sample is an independent random draw (Binomial(100, 0.7), SD ≈ 4.6), matching the variation seen across our two stochastic runs.
- **Prompt 3 (own):** ✅ Verified against Slides 5 and 13. The Slide 5 robot is **model-free** (tabular Q-learning with ε-greedy exploration, learning directly from `(s, a, r, s')` trial-and-error tuples with no internal map). Per Slide 13, to become **model-based** it would need an internal **transition model** `P(s'|s, a)` and **reward model** `R(s, a)` (or `R(s, a, s')`) to predict outcomes and plan ahead.

### Summary (3 bullets)
- A **policy (`π`)** defines how an agent chooses actions: a deterministic policy always picks one action per state (`π(s) = a`), while a stochastic policy outputs a probability distribution (`π(a|s)`) that the agent samples from.
- **Value functions** predict expected future return: `Vπ(s)` evaluates a state, whereas `Qπ(s, a)` evaluates a state–action pair, allowing the agent to choose actions directly (`argmax Q`) without knowing environment transitions.
- **Model-based** agents use internal transition (`P(s'|s, a)`) and reward (`R(s, a)`) models to predict and plan, while **model-free** agents learn policies or value functions directly from `(s, a, r, s')` trial-and-error experience.

### Quiz question for Partner 1 (answer at the bottom of this file)
- On Slides 12–13, if an agent only knows the state values `V(s)` and not `Q(s, a)`, what two internal models does it need in order to choose the best action in an environment?

## Station C (Partner 1)

### Explore
- **C1.** 
- **C2.** 
- **C3.** 

### Verify
- **Prompt 1:** 
- **Prompt 2:** 
- **Prompt 3 (own):** 

### Summary (3 bullets)
- 
- 
- 

### Quiz question for Partner 2 (answer at the bottom of this file)
- 

## Station D (Partner 2)

### Explore
- **D1.** Greedy policy (`argmax_a Q(s, a)`): **`s₁ → Left` (0.5), `s₂ → Right` (0.8), `s₃ → tie (either)` (0.0 vs 0.0), `s₄ → Left` (1.0)**. The tie is in state **`s₃`**.
- **D2.** Grid side `100` (`100 × 100` = 10,000 states × 4 actions): **`40,000` Q-values** (`156.3 KB` as 32-bit floats). Screen pixels `84 × 84` (7,056 grayscale pixels, 256 levels): **`256^7056 ≈ 10^16,992` possible states** (more than the `~10^80` atoms in the observable universe).
- **D3.** The **Value Network ("critic")** outputs a **single number** (`V(s) ≈ 7.3`), and the **Policy Network ("actor")** outputs a **probability for each action** (`π(a|s)`: Left 0.1, Right 0.7, Jump 0.2).
- **D4.** Highlighting *Actor-Critic* lights up **PPO**, **DDPG**, and **SAC**.

### Verify
- **Prompt 1:** ✅ Verified against Slides 26–27. (1) Value-based methods like DQN output a Q-value per action and pick `argmax_a Q(s, a)`, restricting them to **discrete action spaces** (Slide 26 *Key Disadvantage*). (2) **Experience replay** and **target networks** stabilize DNN Q-learning and enable off-policy sample reuse (Slide 27 *Core Contribution*). (3) **REINFORCE** updates from full episodic returns (`Gₜ`), causing **very high variance** and unstable training (Slides 26–27).
- **Prompt 2:** ✅ Verified against Slide 23. `84 × 84 = 7,056` pixels, giving `256^7056` images; `log₁₀(256^7056) = 7,056 × log₁₀(256) ≈ 7,056 × 2.40824 ≈ 16,992.54`, so `≈ 3.48 × 10^16,992` (matching the Slide 23 interactive demo output `≈ 10^16,992`; the speaker notes approximate it as `10^16,991`).
- **Prompt 3 (own):** ✅ Verified against Slides 26–27. **DDPG** or **SAC** (both Actor-Critic) match Slide 27's *Use Case* column: **DDPG** explicitly lists *"Continuous Control Tasks like operating a robotic arm"* and **SAC** is listed as *"State-of-the-art for continuous robotics and locomotion tasks"*.

### Summary (3 bullets)
- **Q-tables fail at scale** because high-dimensional inputs like an 84×84 pixel screen have `≈ 10^16,992` possible states, so Deep RL replaces tables with **Deep Neural Networks** that generalize across similar states.
- A DRL agent can pair a **Policy Network ("actor")** that outputs action probabilities `π(a|s)` (updated via Policy Gradient) with a **Value Network ("critic")** that outputs a scalar value `V(s)` (updated via Temporal Difference) to guide the actor.
- Deep RL algorithms group into **Value-Based** (DQN — discrete actions, off-policy), **Policy-Based** (REINFORCE — continuous actions, high variance), and **Actor-Critic** (PPO, DDPG, SAC — low variance and continuous control).

### Quiz question for Partner 1 (answer at the bottom of this file)
- On Slides 26–27, why is DQN restricted to discrete action spaces, and which Actor-Critic algorithm on Slide 27 explicitly lists operating a robotic arm in its Use Case column?

## Teach-backs

- **Station A (Partner 1 teaches Partner 2):**
  - Claim checked: 
  - Slide: 
  - Mark & initials: 
  - Quiz answer & right/wrong: 
- **Station B (Partner 2 teaches Partner 1):**
  - Claim checked: 
  - Slide: 
  - Mark & initials: 
  - Quiz answer & right/wrong: 
- **Station C (Partner 1 teaches Partner 2):**
  - Claim checked: 
  - Slide: 
  - Mark & initials: 
  - Quiz answer & right/wrong: 
- **Station D (Partner 2 teaches Partner 1):**
  - Claim checked: 
  - Slide: 
  - Mark & initials: 
  - Quiz answer & right/wrong: 

## Catch the AI

- **Prompt:** 
- **What the AI said:** 
- **Why it's wrong (slide and numbers):** 

## Exit ticket (each partner alone, no AI)

### Partner 1
- **E1.** 
- **E2.** 
- **E3.** 
- **E4.** 

### Partner 2
- **E1.** The four elements in the agent–environment loop (Slide 6) are **State (`Sₜ`)**, **Action (`Aₜ`)**, **Reward (`Rₜ₊₁`)**, and **Next State (`Sₜ₊₁`) / Transition Probabilities** (exchanged between the Agent and Environment). The agent's **only learning signal** is the **Reward (`Rₜ₊₁`)**.
- **E2.** **Less.** `10 × 0.9³ = 10 × 0.729 = 7.29`, which is less than `8` (`7.29 < 8`).
- **E3.** Because with a 10% chance of slipping, walking next to the cliff (`s₆`) risks falling off for a `−10` terminal penalty, giving the shorter path a lower expected return than the longer, safer detour through the middle.
- **E4.** An 84×84 grayscale Atari screen has `256^7056 ≈ 10^16,992` possible pixel states far too many to store in a table or visit repeatedly so it is replaced by a **Deep Neural Network (DNN)** that approximates the value/policy function and generalizes across similar states.

## Quiz answers

- **Station A:** 
- **Station B:** The **transition model `P(s'|s, a)`** and the **reward model `R(s, a)`** (or `R(s, a, s')`), because `V(s)` alone does not tell the agent which next states and rewards each action leads to (Slide 13).
- **Station C:** 
- **Station D:** DQN learns `Q(s, a)` and takes `argmax_a Q(s, a)` over all actions, which only works for a finite discrete set of actions (Slide 26). **DDPG** explicitly lists *"Continuous Control Tasks like operating a robotic arm"* in Slide 27's Use Case column (and **SAC** is also listed for continuous robotics).
