import re
src = open("letters.py").read(); d = {}; exec("L = {" + src.split("L = {", 1)[1].split("out = {}")[0], d); L = {k: d["L"][k] for k in "AB"}
no = "not approved"
L["prize"] = [("Τ", [13], "sure"), ("Ο", [14], "sure"), ("Υ", [15], "sure"), ("Τ", [17], "sure"), ("Ο", [16], "sure"), ("Υ", [18], "sure"), ("Α", [19], "uncertain"), ("Ν", [20], "sure"), ("Θ", [21], "sure"), ("Ρ", [22], "sure"), ("Ω", [24], "sure"), ("Π", [23], "uncertain"),
 ("Δ", [25], "uncertain"), ("Ι", [30], "sure"), ("Α", [28], "uncertain"), ("Θ", [27], "uncertain"), ("Ε", [31, 35], "sure"), ("Σ", [32], "sure"), ("Ι", [33], "sure"), ("Σ", [34], "uncertain")] + [("line 1", [i], no) for i in range(1, 13)] + [("line 3, outside the approved word", [i], no) for i in (26, 29, 36, 37, 38, 39)]
L["abf2"] = [("two bars", [1, 5]), ("O", [2]), ("N", [3]), ("T", [4]), ("N and O, joined", [6]), ("L", [7]), ("A", [8]), ("O", [9]), ("hook", [10]), ("hook or G", [11]), ("P", [12]), ("Y", [13]), ("M", [14]), ("I", [15])]
