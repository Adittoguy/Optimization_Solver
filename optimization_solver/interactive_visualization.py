"""Interactive views of recorded solver history; no optimization is performed here."""
import numpy as np
import sympy as sp
import plotly.graph_objects as go
from .visualization import OptimizationVisualizer

class InteractiveVisualizer(OptimizationVisualizer):
    """Render actual recorded iterations in Plotly, using the original objective."""

    # //////////////////////////////////////////////////////////////
    # // Function Name : __init__
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def __init__(self, run):
        """Initialize from an engine result."""
        super().__init__(run.analysis.expression, run.result)
        self.run = run


    # //////////////////////////////////////////////////////////////
    # // Function Name : bounds
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def bounds(self, values):
        """Return a padded finite plotting range."""
        a,b = min(values),max(values)
        pad = max((b-a)*0.15, 0.1)
        return a-pad,b+pad


    # //////////////////////////////////////////////////////////////
    # // Function Name : figure
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def figure(self, step, surface=False):
        """Show recorded history through a selected row, with current samples highlighted."""
        rows=self.result.iterations
        if not 1 <= step <= len(rows):
            raise ValueError('Invalid history row')
        row=rows[step-1]
        fig=go.Figure()
        if len(self.variables)==1:
            keys=('x','x1','x2','mid')
            pts=[float(r[k]) for r in rows for k in keys if k in r]
            endpoints=[float(r[k]) for r in rows for k in ('lower','upper') if k in r]
            final=list(self.result.solution or ())
            if not pts: raise ValueError('No recorded scalar points')
            x=self._axis(self.bounds(pts+endpoints+final),500)
            derivative=self.result.method.lower().replace('–','-')
            is_derivative=any(k in row for k in ('first_derivative','derivative'))
            expr=sp.diff(self.expression,self.variables[0]) if is_derivative else self.expression
            fig.add_trace(go.Scatter(x=x,y=self._values(expr,x),name="f′(x)" if is_derivative else 'f(x)',connectgaps=False))
            past=np.array([float(r[k]) for r in rows[:step] for k in keys if k in r])
            current=np.array([float(row[k]) for k in keys if k in row])
            fig.add_trace(go.Scatter(x=past,y=self._values(expr,past),mode='markers',name='Recorded samples'))
            fig.add_trace(go.Scatter(x=current,y=self._values(expr,current),mode='markers',marker=dict(size=13,color='orange'),name='Current samples'))
            if 'lower' in row and 'upper' in row:
                fig.add_vrect(x0=row['lower'],x1=row['upper'],fillcolor='royalblue',opacity=.12,line_width=0)
            if is_derivative:
                fig.add_hline(y=0,line_dash='dash')
                if 'second_derivative' in row and step<len(rows):
                    a=float(row['x']); b=float(rows[step]['x']); g=float(self._values(expr,np.array([a]))[0]); slope=float(self._values(sp.diff(expr,self.variables[0]),np.array([a]))[0])
                    fig.add_trace(go.Scatter(x=[a,b],y=[g,g+slope*(b-a)],name='Newton tangent'))
                elif 'g_lower' in row and 'g_upper' in row and 'secant' in derivative:
                    ends=np.array([row['lower'],row['upper']]); fig.add_trace(go.Scatter(x=ends,y=self._values(expr,ends),name='Secant line'))
            if step==len(rows) and final:
                fig.add_trace(go.Scatter(x=final,y=self._values(expr,np.array(final)),mode='markers',marker=dict(symbol='star',size=15),name='Returned point'))
            fig.update_layout(xaxis_title=str(self.variables[0]),yaxis_title="f′(x)" if is_derivative else 'f(x)')
        elif len(self.variables)==2:
            points=[tuple(r[k]) for r in rows for k in ('previous','point') if r.get(k) is not None]
            if not points: raise ValueError('No recorded path')
            a,b=np.array(points).T
            x=self._axis(self.bounds(a),80); y=self._axis(self.bounds(b),80)
            xx,yy=np.meshgrid(x,y); z=self._values(self.expression,xx,yy)
            past=np.array([tuple(r[k]) for r in rows[:step] for k in ('previous','point') if r.get(k) is not None]); u,v=past.T
            if surface:
                fig.add_trace(go.Surface(x=x,y=y,z=z,opacity=.75,name='Objective'))
                fig.add_trace(go.Scatter3d(x=u,y=v,z=self._values(self.expression,u,v),mode='lines+markers',name='Recorded path'))
                fig.update_layout(scene=dict(xaxis_title=str(self.variables[0]),yaxis_title=str(self.variables[1]),zaxis_title='f(x,y)'))
            else:
                fig.add_trace(go.Contour(x=x,y=y,z=z,name='Objective'))
                fig.add_trace(go.Scatter(x=u,y=v,mode='lines+markers',name='Recorded path'))
                fig.update_layout(xaxis_title=str(self.variables[0]),yaxis_title=str(self.variables[1]))
        else: raise ValueError('Interactive plots support one or two variables')
        fig.update_layout(title=f'{self.result.method} — history row {step}/{len(rows)}',hovermode='closest',height=550)
        return fig


    # //////////////////////////////////////////////////////////////
    # // Function Name : convergence_figure
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def convergence_figure(self):
        """Plot best sample per recorded row in the original objective orientation."""
        pairs=[]
        for i,r in enumerate(self.result.iterations,1):
            vals=[r[k] for k in ('fx','f1','f2','fm','f_mid') if r.get(k) is not None]
            if vals: pairs.append((i,(max if self.run.analysis.goal=='maximize' else min)(vals)))
        if not pairs: raise ValueError('No recorded objective values')
        return go.Figure(go.Scatter(x=[p[0] for p in pairs],y=[p[1] for p in pairs],mode='lines+markers')).update_layout(title='Best recorded sample per row',xaxis_title='History row',yaxis_title='Original objective')
