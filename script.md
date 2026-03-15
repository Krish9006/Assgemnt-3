# WorkElate AI-Native Office Intern Project - Interview Guide & Walkthrough Script

Hi WorkElate team! Thank you for this assignment. My name is [Your Name], and this is my walkthrough for the AI-Native Office Intern project. Instead of using heavy libraries like Redux or Zustand, I built everything native to React to ensure performance on big dense grids. Let me walk you through all three tasks.

## ⚙️ Task 1 Demo: Sort & Filter
(Action: Enter 10 in A1, 30 in A2, 20 in A3. Enter `=A1+A2+A3` in B1. Click Sort icon on column A header.)

For Task 1, you asked to build Sorting and Filtering without breaking formulas. This was the biggest architectural challenge. Modifying the underlying 2D data-array in my core engine would break cell references. So, I implemented it strictly on the View-Layer. I used a `visibleRowIndices` proxy array in `App.jsx`. When I sort ascending or descending, the internal data graph stays identical, I just re-order how React maps the rows to the screen. Because of this, as you can see, B1 is still 60. The dependency graph inside `core.js` is completely unharmed.

## ✂️ Task 2 Demo: Copy Paste
(Action: Copy a 3x3 block from Excel. Select C1 and paste via Ctrl+V. Press Ctrl+Z to undo.)

Moving to Task 2, formatting multi-cell paste. I hooked directly into the DOM’s native `copy` and `paste` events. When I paste from Excel, the plain text is basically separated by tabs and newlines. My custom `pasteCells` method in the engine parses this into a matrix, safely maps it onto my Grid cells without hanging the browser, and bundles the entire paste into a SINGLE undo snapshot. So if the user accidentally pastes a huge block of data, pressing `Ctrl+Z` reverses the entire block instantly.

## 💾 Task 3 Demo: LocalStorage & Reload
(Action: Refresh the browser. Show `useEffect` code.)

Finally, Task 3 - Persistence. Running `JSON.stringify` on every single cell keystroke causes huge performance lag. To fix this, I set up a 500 millisecond debouncing interval inside a `useEffect` hook. The engine state converts to JSON gracefully without memory leaks. And when the app mounts, it uses an `importState()` function that not only restores the data but automatically rebuilds the entire internal dependency graph for formulas, effectively starting up the spreadsheet precisely where I left off.

## 🏁 End
Thank you again. I loved building this custom engine architecture. You can review my code structure and read the README file on my GitHub for more detailed technical choices. I really look forward to hearing from you!
