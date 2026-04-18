import json

data = [
    (1, "MCQ", "GA", "B", 1),
    (2, "MCQ", "GA", "C", 1),
    (3, "MCQ", "GA", "C", 1),
    (4, "MCQ", "GA", "D", 1),
    (5, "MCQ", "GA", "C", 1),
    (6, "MCQ", "GA", "B", 2),
    (7, "MCQ", "GA", "D", 2),
    (8, "MCQ", "GA", "A", 2),
    (9, "MCQ", "GA", "A", 2),
    (10, "MCQ", "GA", "C", 2),
    (11, "MCQ", "CS-1", "B", 1),
    (12, "MCQ", "CS-1", "A", 1),
    (13, "MCQ", "CS-1", "A", 1),
    (14, "MCQ", "CS-1", "B", 1),
    (15, "MCQ", "CS-1", "D", 1),
    (16, "MCQ", "CS-1", "B", 1),
    (17, "MCQ", "CS-1", "A", 1),
    (18, "MCQ", "CS-1", "D", 1),
    (19, "MSQ", "CS-1", "A;C;D", 1),
    (20, "MSQ", "CS-1", "B;D", 1),
    (21, "MSQ", "CS-1", "A;C", 1),
    (22, "MSQ", "CS-1", "B;C", 1),
    (23, "MSQ", "CS-1", "B;C", 1),
    (24, "MSQ", "CS-1", "C", 1),
    (25, "MSQ", "CS-1", "A;B;C", 1),
    (26, "MSQ", "CS-1", "B;D", 1),
    (27, "MSQ", "CS-1", "C", 1),
    (28, "MSQ", "CS-1", "C", 1),
    (29, "MSQ", "CS-1", "A;C", 1),
    (30, "MSQ", "CS-1", "C;D", 1),
    (31, "MSQ", "CS-1", "A;B;C", 1),
    (32, "NAT", "CS-1", "3 to 3", 1),
    (33, "NAT", "CS-1", "11 to 11", 1),
    (34, "NAT", "CS-1", "9 to 9", 1),
    (35, "NAT", "CS-1", "6 to 6", 1),
    (36, "MCQ", "CS-1", "C", 2),
    (37, "MCQ", "CS-1", "B", 2),
    (38, "MCQ", "CS-1", "A", 2),
    (39, "MCQ", "CS-1", "B", 2),
    (40, "MCQ", "CS-1", "D", 2),
    (41, "MCQ", "CS-1", "A", 2),
    (42, "MCQ", "CS-1", "D", 2),
    (43, "MCQ", "CS-1", "B", 2),
    (44, "MCQ", "CS-1", "B", 2),
    (45, "MCQ", "CS-1", "B", 2),
    (46, "MSQ", "CS-1", "A;C;D", 2),
    (47, "MSQ", "CS-1", "A", 2),
    (48, "MSQ", "CS-1", "B;D", 2),
    (49, "MSQ", "CS-1", "A;D", 2),
    (50, "MSQ", "CS-1", "B;D", 2),
    (51, "MSQ", "CS-1", "C", 2),
    (52, "MSQ", "CS-1", "B;D", 2),
    (53, "MSQ", "CS-1", "A;B;D", 2),
    (54, "MSQ", "CS-1", "B;C", 2),
    (55, "MSQ", "CS-1", "B;C", 2),
    (56, "MSQ", "CS-1", "A;B;C", 2),
    (57, "NAT", "CS-1", "34 to 34", 2),
    (58, "NAT", "CS-1", "4.24 to 4.26", 2),
    (59, "NAT", "CS-1", "77.3 to 77.3", 2),
    (60, "NAT", "CS-1", "95 to 95", 2),
    (61, "NAT", "CS-1", "65536 to 65536", 2),
    (62, "NAT", "CS-1", "7 to 7", 2),
    (63, "NAT", "CS-1", "4 to 4", 2),
    (64, "NAT", "CS-1", "9.5 to 9.5", 2),
    (65, "NAT", "CS-1", "6 to 6", 2)
]

start_qid = 22848211137

answer_key = {}
for item in data:
    q_no, q_type, sec, key, marks = item
    qid = str(start_qid + (q_no - 1))
    answer_key[qid] = {
        "question_number": q_no,
        "question_type": q_type,
        "section": sec,
        "answer_key": key,
        "marks": marks
    }

with open("shift1_key.json", "w") as f:
    json.dump(answer_key, f, indent=4)
print("Shift 1 key generated!")
