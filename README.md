# WorkElate AI-Native Office Intern Project

This repository contains my submission for the WorkElate AI-Native Office Intern assignment. I have built a mini-spreadsheet web application that implements all three assigned tasks using native React state management and core JavaScript engine logic, without relying on heavy external state managers like Redux or Zustand.

## Live Demo
*A 3-5 minute Loom video walkthrough explaining my approach and architecture:* (INSERT YOUR LOOM LINK HERE)

## Key Technical Decisions & Architecture

### 1. View-Layer Sorting & Filtering (Task 1)
**Decision:** Implementing sorting without breaking formula references was the core challenge. Modifying the underlying 2D array matrix directly would immediately shatter any cell formulas (e.g., `=A1+A2`) when rows swapped positions.
*   **Implementation:** I completely separated the internal data store (`core.js`) from the UI render layer (`App.jsx`). The `cells` Map remains totally static. Instead, I introduced a `visibleRowIndices` array generated via a `useMemo` hook. This array acts as a proxy:
    *   Normally it is `[0, 1, 2, 3...]`.
    *   When sorted, the UI renders the rows in the sorted order (e.g., `[3, 0, 1, 2...]`), visually updating the table while leaving the core engine references perfectly intact.
*   **Formulas safety:** This guarantees that cell dependencies never break, regardless of how heavily a user sorts or filters the columns.

### 2. Native Multi-Cell Clipboard Integration (Task 2)
**Decision:** Providing a robust Excel/Google Sheets copy-paste experience required handling universal `\t` (tab) and `\n` (newline) data matrices, while tying it securely to the undo/redo stack.
*   **Implementation:** I hooked directly into the DOM's `copy` and `paste` events. When pasting:
    *   The copied text is converted into a structured 2D array.
    *   A custom `pasteCells()` method within the core engine intelligently calculates the boundary limits. If the user pastes a large matrix near the edge of the grid, the engine dynamically expands the global columns/rows to fit all incoming data.
    *   The entire paste action is recorded as a single snapshot in the `undoStack`, allowing users to hit 'Ctrl+Z' to revert a massive data paste instantly.
*   **Copying Computed Values:** Only the final computed values are sent to the clipboard, preventing raw formulas from leaking out unpredictably.

### 3. Engine Debounced LocalStorage (Task 3)
**Decision:** Saving on every keystroke in a dense grid is a massive performance bottleneck due to `JSON.stringify()`. Memory leaks and lag had to be prevented.
*   **Implementation:** State persistence is handled using a 500ms debounce loop inside a `useEffect` hook.
*   **State Hydration:** When the App mounts, a synchronous read occurs to construct the engine's initial state via `importState()`. It rebuilds the inner Dependency Graph on boot, restoring live reactive formulas securely without bloating the browser's storage quota by dropping historical undo traces.

## Running the App locally
```bash
npm install
npm run dev
```

Thank you for this excellent challenge, it effectively pushed my limits on architectural decision-making and performance tuning.
