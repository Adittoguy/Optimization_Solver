import math
from .base_method import BaseOptimizationMethod
from ._common import validate, interval, objective, finish, OptimizationResult, EvaluationError

class Secant(BaseOptimizationMethod):
    """Bracket a negative-to-positive derivative crossing."""
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   solve
    # //  Description     :   Find a stationary minimum using a derivative sign bracket.
    # //  Input           :   expression, lower, upper, tolerance, max_iterations
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def solve(self, *, expression, lower, upper, tolerance=0.01, max_iterations=1000):
        """Find a stationary minimum using a derivative sign bracket."""
        validate(max_iterations,tolerance); interval(lower,upper)
        p,e,s,f=objective(expression); d=p.derivative(e,s[0]); key=s[0].name
        a,b=lower,upper; ga=p.evaluate(d,{key:a}); gb=p.evaluate(d,{key:b}); r=OptimizationResult('secant')
        if ga>0 or gb<0 or ga==gb: raise ValueError('Require a negative-to-positive derivative bracket.')
        if ga==0 or gb==0: return finish(r,f,(a if ga==0 else b,),True,'Stationary endpoint.',(a,b))
        for i in range(max_iterations):
            x=a+(b-a)*(-ga/(gb-ga)); g=p.evaluate(d,{key:x})
            r.iterations.append(dict(iteration=i+1,lower=a,upper=b,x=x,fx=f(x),g_lower=ga,g_upper=gb,derivative=g))
            if abs(g)<=tolerance: return finish(r,f,(x,),True,'Derivative tolerance reached.',(a,b))
            if not a<x<b: break
            if g<0: a,ga=x,g
            else: b,gb=x,g
        return finish(r,f,(x,),False,'Iteration or resolution limit.',(a,b))
