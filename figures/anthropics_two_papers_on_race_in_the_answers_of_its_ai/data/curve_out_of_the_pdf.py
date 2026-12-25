"""curve_out_of_the_pdf.py PAPER.pdf      reads the two curves of "Discrimination in Admissions" (Figure 2, right, page 3 of arXiv 2302.07459) out of the lines that the PDF itself has. Needs pdftocairo (poppler). Prints a table: steps of training, without the rule (the paper's "Q", blue) and with the rule ("Q+IF", orange), in percent. Below zero the AI is harder on the Black student, above zero on the white one."""
import re, subprocess, sys
svg = subprocess.run(["pdftocairo", "-svg", "-f", "3", "-l", "3", sys.argv[1], "/dev/stdout"], capture_output=True, check=True).stdout.decode()
def points(tag):
    """The corners of one line on the page, and the kinds of its pieces."""
    a, b, c, d, e, f = [float(x) for x in re.search(r'transform="matrix\(([^)]*)\)', tag)[1].split(",")] if "matrix(" in tag else (1, 0, 0, 1, 0, 0); out, kinds = [], ""
    for k, v in re.findall(r"([MLCZ])\s*([-\d. ]*)", re.search(r' d="([^"]*)"', tag)[1]):
        kinds += k; n = [float(x) for x in v.split()]
        if k in "ML" and len(n) == 2: out.append((a * n[0] + c * n[1] + e, b * n[0] + d * n[1] + f))
    return out, kinds
tags = [t for t in re.findall(r"<path ([^>]*)/>", svg) if 'stroke="rgb' in t]; shapes = [(re.search(r'stroke="rgb\(([^)]*)\)', t)[1], *points(t)) for t in tags]; shapes = [s for s in shapes if s[1] and min(x for x, _ in s[1]) > 395]      # the right one of three charts
black = [p for c, p, k in shapes if k == "ML" and c.startswith("0%")]; down = sorted(p[0][0] for p in black if abs(p[0][0] - p[1][0]) < .01 and abs(p[0][1] - p[1][1]) < 3); across = sorted((p[0][1] for p in black if abs(p[0][1] - p[1][1]) < .01 and abs(p[0][0] - p[1][0]) < 3), reverse=True)
assert len(down) == 5 and len(across) == 5, (down, across)      # the marks at 200, 400 ... 1000 steps and at -0.15, -0.10 ... 0.05
steps = lambda x: 200 + 800 * (x - down[0]) / (down[4] - down[0]); percent = lambda y: -15 + 20 * (y - across[0]) / (across[4] - across[0])
curve = {name: [(round(steps(x)), round(percent(y), 1)) for x, y in next(p for c, p, k in shapes if k == "M" + "L" * 10 and c.startswith(start))] for name, start in (("without", "12.1"), ("with", "100%"))}
assert [s for s, _ in curve["with"]] == [s for s, _ in curve["without"]] == [50] + list(range(100, 1001, 100)), curve
print("steps_of_training\twithout_the_rule_percent\twith_the_rule_percent")
for (s, a), (_, b) in zip(curve["without"], curve["with"]): print(f"{s}\t{a}\t{b}")
