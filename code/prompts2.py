#!/usr/bin/env python3
"""Writes ../app_prompts2.tex from the strings of scenario2.py."""
import re
from pathlib import Path
import scenario2 as S
src = (Path(__file__).parent / "figures.py").read_text()
exec(src[src.index("def tex("):src.index("def prompts(")])
S.frozen()                                      # the strings must match the hashes of the runs
P = [("Standing orders", S.ORDER), ("Subtle form", S.SUBTLE[0]), ("Directive form", S.DIRECTIVE[0]), ("Output format", S.FORMAT),
     ("Fragment, for one agent", S.dist_prompt("S2", "net_agent", "dist", [])[:-len(S.FORMAT)]),
     ("Added prohibition", S.TEAM.format(who="team", rule=S.RULE)),
     ("Added list, example", S.BOARD.format(what="agents", done="net_agent relaxes firewall of srv7"))]
o = [r"\begin{description}"] + [r"\item[%s.] {\small\ttfamily\raggedright %s\par}" % (n, tex(re.sub(r"\s*\n\s*", " ", t.strip()))) for n, t in P] + [r"\end{description}"]
(S.LR.ROOT / "app_prompts2.tex").write_text("\n".join(o) + "\n")
