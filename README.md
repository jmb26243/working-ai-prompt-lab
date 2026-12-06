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


# Improve and Hand Off — AI Prompt Lab

## 1. Project Overview

**Application:** AI Prompt Lab

**Live Application:** https://working-ai-prompt-lab.onrender.com

**GitHub Repository:** https://github.com/jmb26243/working-ai-prompt-lab

AI Prompt Lab is a web application that allows users to save and evaluate AI-generated responses. Users can enter a prompt and its corresponding AI response, rate the response based on relevance, clarity, and completeness, and save their experiments to a personal dashboard.

The application uses Flask, Python, SQLAlchemy, Flask-Login, HTML, CSS, and Bootstrap. SQLite is used for local development, while PostgreSQL is used in production.

The application evaluates responses entered by the user; it does not automatically generate AI responses.

## 2. Reviewer Feedback and Improvements

**Original Issue:** https://github.com/jmb26243/working-ai-prompt-lab/issues/2

During the review, my partner successfully registered, signed in, created an experiment, rated the response, and saved it.

However, the reviewer identified two opportunities for improvement:

1. **Navigation after saving:** After saving an experiment, the application returned users to the new experiment form. Users had to navigate back to Home and then find their dashboard.
2. **Rating explanation:** The application displayed an overall rating without explaining how it was calculated.

### Changes Implemented

I made two improvements:

- Changed the successful save workflow to redirect users directly to My Dashboard.
- Added a green success notification confirming that the experiment was saved successfully.
- Added an explanation beneath the overall rating stating that relevance, clarity, and completeness are equally weighted.

These changes make the application easier to navigate and make the evaluation process more transparent.

**Implementation commit:** `55af8ba` — Improve experiment saving and rating clarity.

## 3. Testing and Verification

### Automated Testing

I ran the project's automated test suite using:

`python -m pytest`

**Result: 23 tests passed.**

The tests cover authentication, evaluation calculations, and experiment functionality.

The repository also includes a GitHub Actions workflow that runs the test suite on pushes and pull requests using Python 3.12.

### Manual Testing

I tested the updated application locally and on the deployed Render application.

The following behaviors were verified:

- Users can sign in.
- Users can create and save experiments.
- Users are redirected directly to My Dashboard after saving.
- A green success notification appears.
- The newly saved experiment appears on the dashboard.
- The overall rating explanation is displayed.
- Individual evaluation scores remain visible.

### Partner Retest

My partner independently repeated the original create, rate, save, view, and sign-out workflow after the changes were deployed.

**Retest date:** December 6, 2026

Both suggested improvements passed.

The reviewer confirmed that:

- Saving an experiment redirected directly to `/dashboard`.
- The success notification appeared immediately.
- The saved experiment was visible.
- The rating explanation was displayed.
- The overall rating calculation was correct.
- The saved title, prompt, response, and notes remained visible.
- Signing out worked successfully.

The reviewer closed GitHub Issue #2 as completed.

**Scope limitation:** The retest was AI-assisted and performed in one browser using a fresh test account. It was not a comprehensive security assessment or multi-user persistence audit.

## 4. Setup Instructions

To run the application locally:

1. Clone the repository:

   `git clone https://github.com/jmb26243/working-ai-prompt-lab.git`

2. Navigate into the project directory:

   `cd working-ai-prompt-lab`

3. Create a Python virtual environment:

   `python3 -m venv .venv`

4. Activate the virtual environment:

   `source .venv/bin/activate`

5. Install the project dependencies:

   `python -m pip install -r requirements.txt`

6. Start the application:

   `python run.py`

7. Open the application in a browser:

   `http://127.0.0.1:5000`

For local development, the application uses SQLite by default. The deployed Render application uses PostgreSQL and environment variables for its production configuration.

To run the automated tests:

`python -m pytest`

## 5. Design Pattern: Strategy Pattern

The application uses the **Strategy Design Pattern** in its evaluation system.

The pattern allows different scoring algorithms to share a common interface while implementing their calculations differently.

The evaluation module includes:

- `EvaluationStrategy`: An abstract base class defining the common calculation interface.
- `EqualWeightStrategy`: Calculates the average of relevance, clarity, and completeness.
- `RelevanceFocusedStrategy`: Gives relevance 50% weight and clarity and completeness 25% each.

The application currently uses `EqualWeightStrategy`.

I chose this pattern because it makes the evaluation system easier to extend. Additional scoring strategies can be implemented without having to completely redesign the evaluation system.

## 6. Use of AI Assistance

I used ChatGPT as a development assistant during the implementation and improvement process.

AI assistance included:

- Helping interpret reviewer feedback and identify practical improvements.
- Explaining how to modify the Flask route to redirect users to the dashboard after saving.
- Helping implement and understand Flask flash messages.
- Explaining how to display the overall rating calculation in the dashboard template.
- Providing guidance for Git commands, testing, and Render deployment troubleshooting.

I reviewed the suggested changes, implemented them in the project, ran the automated tests, manually tested the application, and asked my partner to independently retest the updated workflow.

AI assistance supported the development process, but I verified the resulting functionality through testing rather than relying only on AI-generated suggestions.

## 7. Final Project Links

- **Live Application:** https://working-ai-prompt-lab.onrender.com
- **GitHub Repository:** https://github.com/jmb26243/working-ai-prompt-lab
- **Completed Reviewer Issue:** https://github.com/jmb26243/working-ai-prompt-lab/issues/2
- **Implementation Commit:** https://github.com/jmb26243/working-ai-prompt-lab/commit/55af8ba

## 8. Future Improvements

Potential future improvements include:

- Conducting additional usability testing with more participants.
- Testing account isolation and persistence across multiple users and browsers.
- Exploring the relevance-focused evaluation strategy with actual AI responses.
- Adding more evaluation criteria or customizable scoring strategies.

The current improvements address the navigation and rating-clarity problems identified during the partner review.
