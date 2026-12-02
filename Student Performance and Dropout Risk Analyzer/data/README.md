# Dataset setup

The supplied Kaggle CSV is stored here as `student_dataset.csv`. The inspected
schema has `dropout` as its binary outcome and unique `person_id` as its student
identifier. These are the project's defaults. For another CSV, set
`STUDENT_DATASET`, `TARGET_COLUMN`, and `STUDENT_ID_COLUMN` to the verified path
and actual column names. The source CSV does not contain a separate codebook;
verify the 0/1 outcome meanings against the Kaggle documentation.

`student_dataset_selected.csv` is the prepared 22-column copy requested for
student-facing use. The original file retains the target for model training.
The visible binary flags use `Yes`/`No` values rather than `0`/`1`.

Dataset: [Student Academic Performance and Dropout Risk](https://www.kaggle.com/datasets/mohankrishnathalla/student-academic-performance-and-dropout-risk)

