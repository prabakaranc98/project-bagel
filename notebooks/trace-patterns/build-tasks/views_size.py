import sys
root = sys.argv[1]; sys.path.insert(0, root + "/src")
from brainharness.brain.semantic import load_model, view_statements
st = view_statements(load_model(root + "/brains/dabstep/semantic_model.yaml"))
text = "".join(s + ";\n" for s in st)
print("views.sql chars", len(text), "lines", text.count("\n"))
for s in st:
    print(s.split("\n")[0][:60], len(s), "payment_context CTE inside:", "with payment_context as" in s, "| fee_candidates inlined:", ") as fee_candidates" in s)
