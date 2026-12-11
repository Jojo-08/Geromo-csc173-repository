# Ask, Verify, Teach: Deep RL

Pair number: · Partner 1: Zjann Henry T. Cuajotor, 2023-1949, Gemini · Partner 2: Johann Sebastian Y. Geromo, 2023-0238, Gemini · Partner 3 (group of 3 only):

## Warm-up (each partner, before comparing)

Partner 1:
W1. In supervised learning someone gives you the right answer. What does a reinforcement learning agent get instead?

- A reward, so something like if, let's say I try to train an agent that has four limbs to be able to walk, I would reward it for like let's say its 2 feet touch the floor or sumthin at the same time and then maybe also the angle of how the feet touch? idk, something like that, like let's say that action would give like +5 points or something.
  W2. An agent can get +2 now or +10 nine steps later. Guess the discount factor γ at which it stops waiting for the +10: γ ≈ \_\_\_\_
- I do not know, maybe like 0.676767
  W3. In a 3×3 grid where every move has a 10% chance to slip, would you rather walk next to a cliff or take a longer path through the middle? Why?
- I would take the longer path through the middle. Personally I think that as like, the amount of moves get bigger and bigger, then maybe in average the uh chance of the slip happening is maybe worse?

Partner 2:

- W1. Instead of being told the right answer, the agent gets a reward signal from the environment after taking an action and learns through trial and error.
- W2. γ ≈ 0.84
- W3. Take the longer path through the middle, because walking right next to the cliff has a 10% chance of slipping off, which lowers the expected reward compared to taking the safer route.

## Station A (Partner 1)

### Explore:

A1. Slide 5: press Keep learning (speed fast). At which episode did the robot first reach the trophy? After how many episodes did it reach the trophy in 10 of the last 10? How many steps does its final route take?

- It first reached the trophy at episode 10
- then it reached the trophy in 10 of the last 10 episodes on episode 26
- and lastly, for the final route, the shortest path was 16 steps

A2. Slide 6: step through the whole loop until the episode ends. Copy the trajectory (S₀, A₀, R₁, S₁, …) and the total reward.

- Trajectory:
  S0 = level start, A0 = Right, R1= 0,
  S1 = enemy ahead, A1 = Jump, R2 = +1,
  S2 = coin above, A2 = Jump, R3 = +5,
  S3 = pipe ahead, A3 = Right, R4 = 0,
  S4 = flag in sight, A4 = Right, R5 = +10,
  S5 = episode ends (terminal)
- Total reward: 0 + 1 + 5 + 0 + 10 = 16 (matches the demo's "Total reward 16")

A3. Slide 8: find the γ where the agent switches from Feast later to Snack now. Record G(snack) and G(feast) at γ = 0.8 and γ = 0.9.

- Switch from Feast later to Snack now at y = 0.836
  at y = 0.83 the snack still wins: G(feast) = 1.87 < 2.00
- y = 0.8: the G(snack) is 2.00 while G(feast) is 10 × 0.134 = 1.34, so right now, agent prefers Snack now (short-sighted)
- y = 0.9: the G(snack) is 2.00 while G(feast) is 10 × 0.387 = 3.87, so right now, agent prefers Feast later (far-sighted)

### Verify:

1. Markov property examples (AI log row 1) ✅
   - Chess "holds": correct. Slide 7 says the future depends only on the current state and action. The board position alone decides every legal move, and how the pieces got there doesn't matter.
   - Pong single frame "fails": correct. One frame shows where the ball is but not its direction or speed, so you need past frames(history). That breaks the Markov property as slide 7 defines it.

2. y analogy "impatience for money" (AI log row 1) ✅
   - Matches slide 7: y near 0 = short-sighted, y near 1 = far-sighted.
   - Matches what I saw on slide 8 (A3): at y = 0.8 the agent took the snack now (short-sighted); at y = 0.9 it waited for the feast (far-sighted). Gemini's y = 0 -> "only cash today" and y = 0.99 -> "willing to wait" point the same way.

3. G₀ calculation (AI log row 2) ✅
   - Exponents correct: R₁ gets γ^0, R₂ gets γ^1, … R₅ gets γ^4, same as slide 7's
     Gₜ = Rₜ₊₁ + yRₜ₊₂ + (y^2)Rₜ₊₃ + ⋯ with t = 0.
   - My calculator:
     0.9^0 × 0 = 0
     0.9^1 × 1 = 0.9
     0.9^2 × 5 = 0.81 × 5 = 4.05
     0.9^3 × 0 = 0
     0.9^4 × 10 = 0.6561 × 10 = 6.561
     Sum = 11.511, same as Gemini.
   - Sanity check: 11.511 < 16 (the undiscounted total from A2), as expected, because later rewards are shrunk by γ.

4. Trial and error (AI log row 3) ✅
   - Gemini: early episodes are mostly random dead ends with a few lucky trophies, the trophy rate rises toward 100%; steps per episode drop and settle near the shortest path.
   - Matches slide 5 (my A1): episodes 1–9 failed, first trophy at episode 10, 10 of the last 10 by episode 26 and lastly, the final route took 21 steps at episode 27 (the shortest possible is 16, so it was still improving). Early episodes ranged from about 8 to 93 steps, which fits Gemini's "erratic early runs."

5. Why the reward is Rₜ₊₁ (AI log row 4) ✅
   - Gemini: the agent sees Sₜ, picks Aₜ, and then the environment returns Rₜ₊₁ and Sₜ₊₁ together from the same transition.
   - Matches slide 6: "Reward (Rₜ₊₁) … received after the action Aₜ is taken." In my A2 demo, after A₀ = Right the environment returned R₁ = 0 and S₁ = enemy ahead in the same step.
   - Gemini's p(s′, r ∣ s, a) goes beyond slide 6, but it agrees with slide 13's transition model P(s′ ∣ s, a) and reward model R(s, a, s′).

### Summary (3 bullets):

- RL is learning by trial and error: an agent acts in an environment, gets a state and a reward back, and over many episodes learns which actions lead to good rewards. Nobody tells it the right answer (slides 3, 5).
- The loop goes S₀, A₀, R₁, S₁, A₁, R₂, … The reward for action Aₜ is Rₜ₊₁ because it arrives after the action. The Markov property says the current state has all the info needed to decide what happens next (slides 6–7).
- The agent maximizes the return Gₜ = Rₜ₊₁ + γRₜ₊₂ + γ²Rₜ₊₃ + ⋯. A high γ makes it far-sighted (waits for the feast) and a low γ makes it short-sighted (takes the snack). On slide 8 the switch is at γ ≈ 0.836 (slides 7–8).

### Quiz question for Partner 2 (answer at the bottom of this file):

On slide 8 at γ = 0.8, which option does the agent prefer, and what is G(feast)?

## Station B (Partner 2)

### Explore

- B1. Deterministic (π(s₅) = Right, 100 samples): Right = 100, Up = 0, Left = 0, Down = 0 (100% Right). Stochastic (π(Right|s₅) = 0.70, π(Up|s₅) = 0.30): Run 1 (100 samples) -> Right = 65 (65%), Up = 35 (35%); Run 2 (100 samples after clicking Reset counts) -> Right = 71 (71%), Up = 29 (29%) (Left = 0, Down = 0 in both runs).
- B2. At π(Right|s₅) = 0.50, both the Right and Up arrows have the same thickness and opacity, each labeled 0.50. At π(Right|s₅) = 1.00, the Up arrow disappears completely, leaving only one thick Right arrow labeled 1.00 (same as the deterministic policy).
- B3. Cell right next to the trophy: −1. Cell where the agent starts (next to the robot): −7. A value of −8 means the cell is 8 steps away from the trophy along the shortest path (since each step costs −1).

### Verify

- Prompt 1: ✅ Verified against slides 12–13. Vπ(s) = Eπ[Gₜ | Sₜ = s] evaluates a state under policy π, while Qπ(s, a) = Eπ[Gₜ | Sₜ = s, Aₜ = a] evaluates taking action a in state s first and then following π. With Q, the agent can pick the best action directly (argmax Q(s, a)) without knowing the transition probabilities, whereas with only V(s') it needs the transition model P(s'|s, a) and reward model R(s, a) to know where each action leads.
- Prompt 2: ✅ Verified against my B1 counts (65 and 71 Right out of 100) and slide 11. Gemini correctly said about 70 rather than exactly 70, since each sample is a random draw and the counts vary around the expected value of 70 across runs.
- Prompt 3: ✅ Verified against slides 5 and 13. On slide 5, the robot starts knowing nothing about the maze and only learns by trying actions and getting feedback, which matches slide 13's definition of model-free RL (learning directly from (s, a, r, s') experience). Per slide 13, to become model-based it would need an internal transition model P(s'|s, a) and reward model R(s, a) (or R(s, a, s')).

### Summary (3 bullets)

- A policy (π) decides how the agent acts: a deterministic policy always picks one fixed action for a state (π(s) = a), while a stochastic policy gives probabilities over actions (π(a|s)) that the agent samples from.
- Value functions estimate expected future reward: Vπ(s) scores a state, while Qπ(s, a) scores a state and action together, letting the agent pick actions directly (argmax Q) without knowing environment transitions.
- Model-based RL uses an internal transition model P(s'|s, a) and reward model R(s, a) to predict and plan, while model-free RL skips the model and learns directly from (s, a, r, s') trial-and-error experience.

### Quiz question for Partner 1 (answer at the bottom of this file)

- On slides 12–13, if an agent only knows the state values V(s) and not Q(s, a), what two internal models does it need in order to choose the best action in an environment?

## Station C (Partner 1)

### Explore:

C1. Slide 16: put the agent on s₈ and try Right 100 times. How many went as intended? Then put it on s₃ and try Right 100 times. What is the average reward, and why is it negative?

- When agent was on s₈, 93 went as intended. But when it was on s₃, 91 went as intended. The average reward was -0.91 and It's negative because Right from s₃ walks into the edge of the grid: every intended move bumps the wall (−1, agent stays). Only the slips (to s₂ or s₆) give 0, so 91 × (−1) / 100 = −0.91.

C2. Slide 18: step to the end. Record the four action values for s₈ (Right, Up, Left, Down).

- Right: 9.00 = 0.9×(10 + 0.9×0) [s₉] + 0.05×(0 + 0.9×0) [s₅] + 0.05×(0 + 0.9×0) [s₇]
- Up: 0.50 = 0.9×(0 + 0.9×0) [s₅] + 0.05×(0 + 0.9×0) [s₇] + 0.05×(10 + 0.9×0) [s₉]
- Left: 0.50 = 0.9×(0 + 0.9×0) [s₇] + 0.05×(0 + 0.9×0) [s₅] + 0.05×(10 + 0.9×0) [s₉]
- Down: −0.57 = 0.9×(−1 + 0.9×0) [wall] + 0.033×(0 + 0.9×0) [s₅] + 0.033×(0 + 0.9×0) [s₇] + 0.033×(10 + 0.9×0) [s₉]
- Best action in s₈: Right (9.00)

C3. Slide 19: Run to convergence with γ = 0.9, slip 10%. Record V(s₁), V(s₅), V(s₈). Then tick s₆ is a cliff, run again, and record V
(s₃) and the arrow in s₃.

- No cliff (converged after 15 sweeps, largest change 0.0001):
  V(s₁) = 6.96, V(s₅) = 8.68, V(s₈) = 9.78
  (arrow in s₃ without the cliff: Down)
- With s₆ as a cliff (converged after 17 sweeps):
  V(s₃) = 4.67 (was 8.62 without the cliff)
  Arrow in s₃: Left (was Down)
  Q(s₃) values: Right 2.694, Up 2.694, Left 4.666, Down −8.370
  Other changes: s₂ and s₅ now point Down instead of toward s₆, routes go down the left/middle columns and along s₇ → s₈ → s₉.

### Verify:

1. Q(s₈, a) with all V = 0 (AI log row 5) ❌ (3 of 4 wrong)
   | Action | Gemini | Demo (C2, slide 18) | Mark |
   |--------|---------|---------------------|------|
   | Right | 8.9667 | 9.00 | ❌ |
   | Up | 0.30 | 0.50 | ❌ |
   | Left | 0.30 | 0.50 | ❌ |
   | Down | −0.5667 | −0.57 | ✅ |
   - Why: Gemini treated the wall under s₈ as a "neighbouring square" and split the 10% slip three ways (1/30 each), so a slip could bump the wall (−1).
     Slide 18's cards split the slip only among real neighbouring squares:
     Right = 0.9×10 + 0.05×0 [s₅] + 0.05×0 [s₇] = 9.00
     Up = 0.9×0 + 0.05×0 [s₇] + 0.05×10 [s₉] = 0.50 (Left is the same)
   - Down is right in both: the intended move hits the wall, so the slip goes to the 3 real neighbours (0.033 each): 0.9×(−1) + 0.033×10 = −0.57.
   - Best action is still Right in both, so Gemini's choice of action is right even though its numbers are off.

2. Why s₃ changes from Down to Left with the cliff (AI log row 6) ❌ (partly right)
   - Right: in my C3 run the s₃ arrow did flip from Down to Left, and the new route s₂ → s₅ → s₈ → s₉ matches the slide 19 arrows (s₂ ↓, s₅ ↓, s₈ →).
   - Q(s₃, Down) on slide 19 = −8.370. Gemini said "about −9 before slip," which is consistent: 0.9×(−10) + 0.1×(0 + 0.9×V(s₂)) = −9 + 0.1×0.9×7.00 = −9 + 0.63 = −8.37.
   - Wrong: Gemini says Left has only a 1/30 ≈ 3.3% chance of slipping into s₆. s₃ is a corner, so when moving Left its only other real neighbour is s₆, and the whole 10% slip goes there:
     Q(s₃, Left) = 0.9×(0 + 0.9×7.00) + 0.1×(−10) = 5.67 − 1.00 = 4.67,
     which matches the demo's 4.666. With 3.3% it would come out higher.
   - Also: Gemini estimated V(s₂) ≈ 7.29; the demo shows 7.00. Close, but approximate.

3. Why s₉'s future value is 0.0 (AI log row 7) ✅
   - Matches slide 18: s₉ is terminal, the +10 is the reward for entering it,
     and nothing is collected after, so the calculation uses 0.0. Gemini's
     double-counting point (10 + 0.9×10 = 19) explains why using 10 would be wrong.

### Summary (3 bullets):

- Grid World is slippery, each move goes where you want 90% of the time, and the
  other 10% slips to a neighbouring square, so the agent can't just plan the
  shortest path. It has to think about expected outcomes (slides 15–16).
- The Bellman equation scores an action as the probability-weighted average of
  (reward now + γ × value of where you land). Value iteration repeats this
  sweep after sweep until the values stop changing; on slide 19 that took
  15 sweeps (slides 17–19).
- The optimal policy π\* is just a table: for every state, pick the action with
  the highest value. Changing the rewards changes the policy: making s₆ a cliff
  flipped s₃ from Down to Left, so the agent takes the longer, safer route
  through the middle (slides 19–20).

### Quiz question for Partner 2 (answer at the bottom of this file):

On slide 18, what are the four action values for s₈, and which action is best?

## Station D (Partner 2)

### Explore

- D1. Greedy policy (argmax Q(s, a)): s₁ -> Left (0.5), s₂ -> Right (0.8), s₃ -> tie/either (0.0 vs 0.0), s₄ -> Left (1.0). The tie is in state s₃.
- D2. Grid side 100 (100 × 100 = 10,000 states × 4 actions): 40,000 Q-values (156.3 KB as 32-bit floats). Screen pixels 84 × 84 (7,056 grayscale pixels, 256 levels): 256^7056 ≈ 10^16,992 possible states (more than the ~10^80 atoms in the observable universe).
- D3. The Value Network ("critic") outputs a single number (V(s) ≈ 7.3), and the Policy Network ("actor") outputs a probability for each action (π(a|s): Left 0.1, Right 0.7, Jump 0.2).
- D4. Highlighting Actor-Critic lights up PPO, DDPG, and SAC.

### Verify

- Prompt 1: ✅ Verified against slides 26–27. (1) Value-based methods like DQN output a Q-value per action and take argmax Q(s, a), which restricts them to discrete action spaces (slide 26, Key Disadvantage). (2) Experience replay and target networks stabilize Q-learning with neural networks and allow off-policy reuse of past transitions (slide 27, Core Contribution). (3) REINFORCE updates using full episodic returns (Gₜ), which causes very high variance and unstable training (slides 26–27).
- Prompt 2: ✅ Verified against slide 23. 84 × 84 = 7,056 pixels gives 256^7056 possible images; log₁₀(256^7056) = 7,056 × log₁₀(256) ≈ 7,056 × 2.40824 ≈ 16,992.54, giving ≈ 3.48 × 10^16,992, which matches the slide 23 demo (≈ 10^16,992).
- Prompt 3 (own): ✅ Verified against slides 26–27. DDPG or SAC (both Actor-Critic) match slide 27's Use Case column: DDPG explicitly lists "Continuous Control Tasks like operating a robotic arm" and SAC is listed as "State-of-the-art for continuous robotics and locomotion tasks".

### Summary (3 bullets)

- Q-tables break down on large inputs because an 84×84 grayscale screen has about 10^16,992 possible states, so Deep RL uses Deep Neural Networks instead to approximate values and generalize across similar states.
- A Deep RL agent can combine a Policy Network ("actor") that outputs action probabilities π(a|s) (updated with Policy Gradient) and a Value Network ("critic") that outputs a single value estimate V(s) (updated with Temporal Difference) to guide the actor.
- Deep RL algorithms fall into three families: Value-Based (DQN for discrete actions, off-policy), Policy-Based (REINFORCE for continuous actions, but high variance), and Actor-Critic (PPO, DDPG, SAC for lower variance and continuous control).

### Quiz question for Partner 1 (answer at the bottom of this file)

- On slides 26–27, why is DQN restricted to discrete action spaces, and which Actor-Critic algorithm on slide 27 explicitly lists operating a robotic arm in its Use Case column?

## Teach-backs

Station A (Partner 1 taught, Partner 2 listened):

- Claim checked: "At γ = 0.8, G(feast) = 10 × 0.8⁹ = 1.34 < 2.00, so the agent takes the snack; the switch is at γ ≈ 0.836", slide 8 (discount factor demo), ✅, initials: JG
- Quiz: "On slide 8 at γ = 0.8, which option does the agent prefer, and what is G(feast)?" Partner 2 answered "Snack now, 1.34", right ✅

Station B (Partner 2 taught, Partner 1 listened):

- Claim checked: "In the maze picture the start cell has value −7, so the agent is 7 steps from the trophy", slide 12 (value function maze), ✅, initials: ZC
- Quiz: "If an agent only knows V(s) and not Q(s, a), what two internal models does it need to choose the best action?" Partner 1 answered "A transition model P(s′|s, a) and a reward model R(s, a)", right ✅

Station C (Partner 1 taught, Partner 2 listened):

- Claim checked: "With s₆ as a cliff, the arrow in s₃ flips from Down to Left, and Q(s₃, Down) = −8.370", slide 19 (value iteration demo), ✅, initials: JG
- Quiz: "On slide 18, what are the four action values for s₈, and which action is best?" Partner 2 answered "Right 9.00, Up 0.50, Left 0.50, Down −0.57; Right is best", right ✅

Station D (Partner 2 taught, Partner 1 listened):

- Claim checked: "In the actor-critic step-through, the critic outputs a single number and the actor outputs a probability for each action", slide 24 (DRL agent networks), ✅, initials: ZC
- Quiz: "Why is DQN restricted to discrete action spaces, and which actor-critic algorithm on slide 27 lists operating a robotic arm?" Partner 1 answered "It outputs one Q-value per action and picks the max, so it needs a finite set of actions; DDPG", right ✅

## Catch the AI

Prompt: Grid World: 3×3 grid, states s₁ to s₉ in rows (s₁ s₂ s₃ / s₄ s₅ s₆ / s₇ s₈ s₉). s₉ is the goal: entering it gives +10 and the episode ends. Moving off the grid gives −1 and the agent stays. Other moves give 0. Each action goes as intended with probability 0.9; the other 0.1 is shared equally among the other neighbouring squares. γ = 0.9, and all V values are currently 0. Compute Q(s₈, a) for a = Right, Up, Left and Down. Show every term. (Gemini Pro, AI log row 5)

What the AI said: Gemini counted the wall below s₈ as a neighbouring square and split the 10% slip three ways (0.1/3 each), so a slip could bump the wall for −1. It gave Q(s₈, Right) = 8.9667, Q(s₈, Up) = 0.30, Q(s₈, Left) = 0.30 and Q(s₈, Down) = −0.5667.

Why it's wrong (slide and numbers): Slide 18's demo splits the slip only among real neighbouring squares. From s₈ those are s₅, s₇ and s₉, so for Right the slip is 0.05 to s₅ and 0.05 to s₇:
Q(s₈, Right) = 0.9 × (10 + 0.9 × 0) + 0.05 × (0 + 0.9 × 0) + 0.05 × (0 + 0.9 × 0) = 9.00.
For Up: 0.9 × 0 + 0.05 × 0 [s₇] + 0.05 × 10 [s₉] = 0.50, and Left is the same.
Slide 18 shows Right 9.00, Up 0.50, Left 0.50, Down −0.57, so Gemini's Right, Up and Left are wrong and only Down matches. Gemini made the same kind of mistake on the cliff question (AI log row 6). It said Left from s₃ slips into s₆ only 1/30 of the time, but s₃ is a corner, so the whole 10% goes to s₆: Q(s₃, Left) = 0.9 × 0.9 × 7.00 − 0.1 × 10 = 4.67, which matches slide 19's 4.666.

## Exit ticket

Partner 1:
E1. State, action, reward and next state. The reward is the agent's only learning signal.
E2. 10 × 0.9³ = 10 × 0.729 = 7.29. Since 7.29 < 8, the +10 three steps away is worth less than +8 now.
E3. Next to the cliff, every move has a 10% chance of slipping into s₆ (−10, episode ends), so the expected value of the longer, safer route through the middle is higher (V(s₃) = 4.67 with the arrow pointing Left).
E4. An 84×84 screen with 256 grey levels has about 10^16,992 possible states, far too many to store in a table or visit even once. A neural network (as in DQN) replaces it, approximating Q(s, a) and generalizing across similar screens.

Partner 2:
E1. The environment gives the agent a state, the agent takes an action, and the environment returns a reward and the next state. The reward is the only signal the agent learns from.
E2. +10 three steps from now is worth 0.9³ × 10 = 7.29, which is less than +8 now, so the +8 is better.
E3. Walking down past s₆ is shorter, but a 10% slip into the cliff costs −10 and ends the episode, so the agent goes Left around through the centre instead.
E4. There are far too many possible screens (about 10^16,992) to give each one a row in a table. A neural network estimates Q(s, a) from the pixels instead and generalizes to screens it hasn't seen.

## Quiz answers

- Station A: Snack now. G(feast) = 10 × 0.8⁹ = 10 × 0.134 = 1.34, which is less than G(snack) = 2.00.
- Station B: A transition model P(s′ | s, a) and a reward model R(s, a) (or R(s, a, s′)). With only V, the agent has to predict where each action leads before it can compare values (slides 12–13).
- Station C: Right 9.00, Up 0.50, Left 0.50, Down −0.57. Right is best.
- Station D: DQN outputs one Q-value per action and picks the largest, so it needs a finite list of actions (slide 26, Key Disadvantage). DDPG lists "operating a robotic arm" (slide 27, Use Case).
