# Browser test: ask the book a question

## User story
As a reader, I want to ask a question about the book and see the passage behind the answer,
so that I can check the answer myself.

## Before starting
- The app is running at http://127.0.0.1:8000 and the status shows "Ready"
- Signed in as: no sign-in in this app

## Steps
1. Go to http://127.0.0.1:8000
2. Take a screenshot of the starting page
3. Click the suggestion "How does Dorothy get to Oz?"
4. **Verify** an answer appears that mentions a cyclone
5. Open the retrieved chapter passage and **verify** it names a chapter
6. Type "How do I install PostgreSQL?" and press Enter
7. **Verify** the companion says it couldn't find enough evidence in the book
8. Press Tab repeatedly and **verify** every button and link can be reached, with visible focus
9. Take a screenshot

## Success criteria
- A grounded answer with a chapter source, and a polite refusal for an unrelated question
- No errors in the browser console
- The page can be used with the keyboard alone
