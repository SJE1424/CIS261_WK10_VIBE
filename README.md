# CIS261 Week 10 VIBE

Run the student gradebook with:

```text
python VIBE.py
```

Add students by entering a name, ID, and three test scores from 0 to 100. The
gradebook calculates each student's average and letter grade, displays class
statistics, and supports searching by name. Add multiple students before
exiting with the Escape key.

Records are loaded from and saved to `student_grades.txt` beside the program.
Each row uses the format `name|id|test1|test2|test3|average|grade`; scores and
averages are stored to two decimal places.

Grades use these average thresholds: A (90-100), B (80-89), C (70-79), D
(60-69), and F (below 60).

Console sections and status messages are separated with clear headings and
divider lines.