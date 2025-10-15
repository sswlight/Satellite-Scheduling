import sys
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(str(Path(__file__).parent.parent))

from tools.const import OPTIMIZE_COEFFICIENT,OPTIMIZE_MAX_CHOSEN

import gurobipy as gp
from gurobipy import GRB

def optimize(targets,satellites,final_events):
    ans=[]
    try:
        model = gp.Model()
        vars=[]
        for _ in final_events:
            vars.append(model.addVar(vtype=GRB.BINARY))
        for i,target in enumerate(targets):
            expr = gp.LinExpr()
            indexes = [x for x,event in enumerate(final_events) if (event.target == target)]
            for index in indexes:
                expr += OPTIMIZE_COEFFICIENT*vars[index]
            model.addLConstr(expr,GRB.LESS_EQUAL, OPTIMIZE_MAX_CHOSEN)

        for satellite in satellites:
            event = [(i,x) for i,x in enumerate(final_events) if x.satellite == satellite]
            event.sort(key=lambda x: x[1].start_time)
            for index,now in event:
                parts = [(index,now)]
                parts.extend([(i,x) for i,x in event if (max(x.start_time,now.start_time)<min(x.end_time,now.end_time) and x.target!=now.target)])
                if len(parts) > 0: 
                    expr = gp.LinExpr()
                    for i,x in parts:
                        expr += OPTIMIZE_COEFFICIENT*vars[i]
                    model.addLConstr(expr,GRB.LESS_EQUAL,OPTIMIZE_MAX_CHOSEN)
        
        maxn = gp.LinExpr()
        for i,event in enumerate(final_events):
            maxn += event.value*vars[i]
        
        model.setObjective(maxn,GRB.MAXIMIZE)

        model.optimize()

        final_vars=model.getAttr("X", vars)
        # print(final_vars[0])
        ans=[x for i,x in enumerate(final_events) if (final_vars[i]!=0)]
        
    except gp.GurobiError as e:
        print(f"Error code {e.errno}: {e}")

    except AttributeError:
        print("Encountered an attribute error")
    
    return ans