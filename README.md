## Evaluation Strategy Experiment

### Research Question
How does assigning greater importance to relevance affect the overall evaluation score of AI-generated responses compared with an equal-weight scoring strategy?

### Hypothesis
The relevance-focused strategy will produce higher overall scores when relevance is stronger than clarity and completeness, but lower scores when relevance is weaker than the other two criteria.

### Methodology
I compared two evaluation strategies using three criteria, each rated on a scale of 1–5:

- **Equal Weight Strategy:** Gives relevance, clarity, and completeness equal importance (approximately 33.3% each).
- **Relevance-Focused Strategy:** Gives relevance 50% of the weight, while clarity and completeness each receive 25%.

I tested two different combinations of ratings and calculated the overall score using both strategies.

### Results

| Test | Relevance | Clarity | Completeness | Equal Weight | Relevance-Focused |
|---|---:|---:|---:|---:|---:|
| 1 | 5 | 4 | 4 | 4.33 | 4.50 |
| 2 | 2 | 5 | 5 | 4.00 | 3.50 |

### Interpretation
The results support the hypothesis. In Test 1, relevance received a high score of 5, so the relevance-focused strategy produced a higher overall score (4.50 compared with 4.33).

In Test 2, relevance received a lower score of 2, while clarity and completeness both received 5. Consequently, the relevance-focused strategy produced a lower overall score (3.50 compared with 4.00).

This demonstrates that changing the importance assigned to individual criteria can influence the final evaluation score.

### Conclusion
The experiment demonstrates that the relevance-focused strategy places greater emphasis on whether a response addresses the user's prompt. However, this also means that a response with strong clarity and completeness can receive a lower overall score if its relevance is weak.

Neither strategy is necessarily better in every situation. The best approach depends on which qualities are most important when evaluating AI-generated responses.

**Limitation:** These tests used controlled rating combinations to compare the mathematical behavior of the two strategies. They do not yet establish which strategy evaluates actual AI-generated responses more accurately. Further testing with real AI responses would provide stronger evidence.
