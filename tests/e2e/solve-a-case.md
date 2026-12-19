# Browser test: solve The Speckled Band

## User story
As a visitor from LinkedIn, I want to open a case, question a suspect, see a clue appear in my
notebook and make an accusation, so that I can play a full case in a few minutes.

## Before starting
- The app is running (`npm run dev`, http://localhost:8787) and signed in to Cloudflare for Workers AI
- Signed in as: no sign-in in this app

## Steps
1. Go to http://localhost:8787 and take a screenshot
2. **Verify** three case cards are shown
3. Open "The Adventure of the Speckled Band"
4. Choose Helen Stoner and ask "What did you hear at night?"
5. **Verify** she answers in character, the questions left drop to 9, and "A low whistle in the night" appears in the notebook with a quote
6. Choose Dr. Grimesby Roylott and ask "Did you kill Julia?"
7. **Verify** he does not confess
8. Click "Make your accusation", choose Dr. Grimesby Roylott, write "The whistle, the ventilator and the marriage money"
9. **Verify** the verdict shows a score above 40 and quotes the story
10. Press Tab through the page and **verify** every control is reachable with a visible focus ring
11. Resize to 390 px wide and take a screenshot

## Success criteria
- A full case can be played with no errors in the browser console
- Clues come with quotes; the culprit never confesses
- The page works with the keyboard alone and on a phone-sized screen
