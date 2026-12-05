"""Interactive chapter-one laboratories; numerical models are independent of Streamlit."""
import math
import itertools
import numpy as np
import plotly.graph_objects as go

class LearningModels:
    """Pure mathematical models for the textbook examples."""
    # // Function Name : box
    # // Description   : Return volume and analytic optimal cut.
    # // Input         : w,b,x
    # // Output        : Computed mathematical result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def box(w,b,x):
        """Return volume and analytic optimal cut."""
        return x*(w-2*x)*(b-2*x), (w+b-math.sqrt(w*w-w*b+b*b))/6

    # // Function Name : beam
    # // Description   : Return cost and inequality residuals from equations 1.31–1.33.
    # // Input         : b,h,a
    # // Output        : Computed mathematical result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def beam(b,h,a):
        """Return cost and inequality residuals from equations 1.31–1.33."""
        return 29.4*a+0.6*b*h, b/h-4, 180+7.375*a*a/h-a*b

    # // Function Name : tours
    # // Description   : Count cycles with a fixed starting city.
    # // Input         : n, symmetric=True
    # // Output        : Computed mathematical result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def tours(n, symmetric=True):
        """Count cycles with a fixed starting city."""
        return math.factorial(n-1)//(2 if symmetric and n>2 else 1)

    # // Function Name : route
    # // Description   : Compute Euclidean length of a closed tour.
    # // Input         : points, order
    # // Output        : Computed mathematical result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def route(points, order):
        """Compute Euclidean length of a closed tour."""
        p=np.asarray(points)[list(order)+[order[0]]]
        return float(np.linalg.norm(np.diff(p,axis=0),axis=1).sum())

class VisualLabs:
    """Render bounded, responsive learning experiments."""
    # // Function Name : plot
    # // Description   : Display a labeled Plotly figure.
    # // Input         : self,st,fig,key,x='x',y='f(x)'
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def plot(self,st,fig,key,x='x',y='f(x)'):
        """Display a labeled Plotly figure."""
        fig.update_layout(height=460, xaxis_title=x, yaxis_title=y,
                          margin=dict(l=35,r=25,t=35,b=65),
                          legend=dict(orientation='h',y=-0.23),
                          hovermode='closest', colorway=['#2563eb','#d97706','#059669','#9333ea'])
        st.plotly_chart(fig,width='stretch',key='u1_chart_'+key)

    # // Function Name : curve
    # // Description   : Plot a function and selected point.
    # // Input         : self,st,x,y,p,q,key
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def curve(self,st,x,y,p,q,key):
        """Plot a function and selected point."""
        fig=go.Figure(go.Scatter(x=x,y=y,name='Function'))
        fig.add_scatter(x=[p],y=[q],mode='markers',name='Selected point',marker=dict(size=12))
        self.plot(st,fig,key)

    # // Function Name : box
    # // Description   : Explore Problem 1.1 using sheet dimensions and cut length.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def box(self,st):
        """Explore Problem 1.1 using sheet dimensions and cut length."""
        st.markdown('**Problem 1.1 — Sheet metal box**')
        st.write('Cut equal squares from each corner and fold the remaining sides upward. The cut becomes the height, while both base dimensions shrink by twice the cut; this creates a volume trade-off.')
        st.latex(r'V=x(w-2x)(b-2x)')
        w=st.slider('Width',2.,12.,7.,key='u1_bw'); b=st.slider('Breadth',2.,12.,5.,key='u1_bb')
        fraction=st.slider('Cut as fraction of maximum',0.,1.,.4,key='u1_bcut')
        x=fraction*min(w,b)/2; v,opt=LearningModels.box(w,b,x)
        z=np.linspace(0,min(w,b)/2,301)
        fig=go.Figure(go.Scatter(x=z,y=z*(w-2*z)*(b-2*z),name='Volume'))
        fig.add_scatter(x=[x],y=[v],mode='markers',name='Selected',marker=dict(color='#d97706',size=12)); fig.add_scatter(x=[opt],y=[LearningModels.box(w,b,opt)[0]],mode='markers',name='Global maximum',marker=dict(color='#059669',size=13,symbol='diamond'))
        st.caption('The curve rises as height increases, then falls as the base shrinks. The green diamond marks the largest volume; the selected point shows your current design.')
        self.plot(st,fig,'box','Cut','Volume')
        st.metric('Volume',f'{v:.4g}'); st.write(f'Optimal cut: {opt:.4g}. Larger cuts eventually reduce the base area.')
        st.write(f'Base dimensions: {w-2*x:.3f} × {b-2*x:.3f}; height: {x:.3f}. Volume efficiency: {100*v/LearningModels.box(w,b,opt)[0]:.1f}%.')
        net=go.Figure()
        net.add_shape(type='rect',x0=0,y0=0,x1=w,y1=b,fillcolor='rgba(37,99,235,.18)',line_color='#2563eb')
        for cx,cy in [(0,0),(w-x,0),(0,b-x),(w-x,b-x)]:
            net.add_shape(type='rect',x0=cx,y0=cy,x1=cx+x,y1=cy+x,fillcolor='rgba(220,38,38,.55)',line_color='#dc2626')
        for xx in [x,w-x]: net.add_shape(type='line',x0=xx,x1=xx,y0=x,y1=b-x,line_dash='dash')
        for yy in [x,b-x]: net.add_shape(type='line',x0=x,x1=w-x,y0=yy,y1=yy,line_dash='dash')
        net.update_xaxes(range=[-.5,w+.5]); net.update_yaxes(range=[-.5,b+.5],scaleanchor='x')
        st.caption('Red squares are removed; dashed lines indicate folds.')
        self.plot(st,net,'box_net','Sheet width','Sheet breadth')
        if 0<x<min(w,b)/2:
            l=w-2*x; d=b-2*x
            fig=go.Figure(go.Mesh3d(x=[0,l,l,0,0,l,l,0],y=[0,0,d,d,0,0,d,d],z=[0,0,0,0,x,x,x,x],i=[0,0,0,0,1,1,2,2,3,3],j=[1,2,1,5,2,6,3,7,0,4],k=[2,3,5,4,6,5,7,6,4,7],opacity=.6))
            fig.update_layout(scene=dict(aspectmode='data'),height=350)
            st.plotly_chart(fig,width='stretch',key='u1_box3d')
        else: st.info('Endpoint: degenerate box, not a physical design.')

    # // Function Name : aquarium
    # // Description   : Evaluate aquarium dimensions and volume feasibility.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def aquarium(self,st):
        """Evaluate aquarium dimensions and volume feasibility."""
        st.markdown('**Problem 1.2 — Aquarium**'); st.latex(r'C=wb+2bh+2wh,\quad wbh\geq300')
        st.write('Minimize glass area as a proxy for cost, assuming uniform cost per unit area and an open top. The base contributes wb and the four walls contribute 2bh + 2wh; volume must reach 300 cm³.')
        st.caption('Textbook discrepancy: prose limits height to 10 cm; Eq. 1.11 uses 100 cm. Select the interpretation.')
        cap=st.radio('Height limit (cm)',[10,100],key='u1_acap')
        w=st.slider('Width (cm)',40.,60.,40.,key='u1_aw'); b=st.slider('Breadth (cm)',20.,45.,20.,key='u1_ab'); h=st.slider('Height (cm)',0.,float(cap),.5,key='u1_ah'+str(cap))
        st.metric('Glass area (cm²)',f'{w*b+2*b*h+2*w*h:.4g}'); st.write(f'Volume: {w*b*h:.4g} cm³ — '+('feasible' if w*b*h>=300 else 'infeasible'))
        z=np.linspace(0,cap,301); fig=go.Figure(go.Scatter(x=z,y=w*b+2*z*(w+b),name='Area')); fig.add_vline(x=300/(w*b),line_dash='dash'); fig.add_scatter(x=[h],y=[w*b+2*h*(w+b)],mode='markers',name='Selected')
        self.plot(st,fig,'aquarium','Height','Glass area')
        st.caption('Dashed line marks minimum feasible height at the chosen width and breadth.')
        st.write(f'At these base dimensions, minimum feasible height is {300/(w*b):.4g} cm. Any additional height increases glass area.')
        tank=go.Figure(go.Mesh3d(x=[0,w,w,0,0,w,w,0],y=[0,0,b,b,0,0,b,b],z=[0,0,0,0,h,h,h,h],i=[0,0,0,0,1,1,2,2,3,3],j=[1,2,1,5,2,6,3,7,0,4],k=[2,3,5,4,6,5,7,6,4,7],color='#2563eb',opacity=.35))
        tank.update_layout(scene=dict(aspectmode='data',xaxis_title='Width (cm)',yaxis_title='Breadth (cm)',zaxis_title='Height (cm)'),height=380)
        st.plotly_chart(tank,width='stretch',key='u1_chart_aquarium3d')

    # // Function Name : region
    # // Description   : Explore exact linear feasible polygons for production examples.
    # // Input         : self,st,tv=False
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def region(self,st,tv=False):
        """Explore exact linear feasible polygons for production examples."""
        st.write('Each decision variable represents a production quantity. Resource limits form straight boundaries; the shaded overlap contains feasible continuous decisions, while actual product counts must be integers.')
        if tv:
            a,c,r,s,p,q=1,1,200,648000,525,675; d,e=2700,3600
        else:
            a,c,r,s,p,q=1,2,500,1500,5,7; d,e=3.5,5
        st.caption('The objective coefficients are sales per product; each constraint coefficient is resource use per product. The best continuous linear objective occurs at a feasible vertex in these bounded examples.')
        st.latex(fr'\max {p}x+{q}y,\quad {a}x+{c}y\leq {r},\quad {d}x+{e}y\leq {s}')
        xmax=min(r/a,s/d); ymax=min(r/c,s/e)
        cross=np.linalg.solve([[a,c],[d,e]],[r,s]); vertices=[(0,0),(xmax,0)]
        if min(cross)>=0: vertices.append(tuple(cross))
        vertices.extend([(0,ymax),(0,0)])
        x=st.slider('Product 1 quantity',0,int(r),0,key='u1_rx'+str(tv)); y=st.slider('Product 2 quantity',0,int(r),0,key='u1_ry'+str(tv))
        z=np.linspace(0,r,301); fig=go.Figure(); vx,vy=zip(*vertices); fig.add_scatter(x=vx,y=vy,fill='toself',fillcolor='rgba(5,150,105,.18)',line=dict(color='#059669'),name='Continuous feasible region'); fig.add_scatter(x=z,y=(r-a*z)/c,name='Constraint 1'); fig.add_scatter(x=z,y=(s-d*z)/e,name='Constraint 2'); fig.add_scatter(x=[x],y=[y],mode='markers',name='Selected production',marker=dict(size=12,color='#059669' if a*x+c*y<=r and d*x+e*y<=s else '#dc2626')); best=max(vertices,key=lambda v:p*v[0]+q*v[1]); fig.add_scatter(x=[best[0]],y=[best[1]],mode='markers',name='Continuous optimum',marker=dict(color='#059669',size=14,symbol='diamond')); fig.update_yaxes(range=[0,r]); self.plot(st,fig,'region'+str(tv),'Product 1','Product 2')
        residuals=[a*x+c*y-r,d*x+e*y-s]; st.write('Constraint states: '+', '.join('active' if abs(v)<1e-9 else 'inactive' if v<0 else 'violated' for v in residuals)); st.metric('Sales',p*x+q*y); st.write(f'Resource usage: {a*x+c*y:g} / {r:g}; {d*x+e*y:g} / {s:g}.'); st.write('Feasible production' if max(residuals)<=0 else 'Infeasible production — at least one resource limit is exceeded.')
        best=max(vertices,key=lambda v:p*v[0]+q*v[1]); st.write(f'Continuous optimum: ({best[0]:.4g}, {best[1]:.4g}). Actual product counts are integers.')
        best_i=max(((i,int(min((r-a*i)/c,(s-d*i)/e))) for i in range(int(xmax)+1)),key=lambda v:p*v[0]+q*v[1]); st.write(f'Integer optimum: {best_i}; sales {p*best_i[0]+q*best_i[1]:g}.')

    # // Function Name : extrema
    # // Description   : Plot textbook exercises and exact stationary points.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def extrema(self,st):
        """Plot textbook exercises and exact stationary points."""
        st.write('Unimodal functions have one optimum in the relevant search sense; multimodal functions have multiple local optima. For bounded problems, compare stationary points and endpoints to identify global extrema.')
        kind=st.radio('Function',['Quadratic (1.11)','Cubic (1.12)','Projectile (1.4)'],key='u1_ext')
        if kind.startswith('Quadratic'): f=lambda x:3*x*x+7*x+2; g=lambda x:6*x+7; h=lambda x:6; lo,hi=-4.,4.; roots=[-7/6]; formula='3x^2+7x+2'
        elif kind.startswith('Cubic'): f=lambda x:x**3-9*x+5; g=lambda x:3*x*x-9; h=lambda x:6*x; lo,hi=-3.,3.; roots=[-math.sqrt(3),math.sqrt(3)]; formula='x^3-9x+5'
        else: f=lambda x:3+14*x-5*x*x; g=lambda x:14-10*x; h=lambda x:-10; lo,hi=0.,(14+math.sqrt(256))/10; roots=[1.4]; formula='3+14x-5x^2'
        st.latex('f(x)='+formula); p=st.slider('Selected point',lo,hi,0.,key='u1_extp'+kind); z=np.linspace(lo,hi,301); fig=go.Figure(go.Scatter(x=z,y=f(z),name='Objective')); candidates=[lo,hi]+roots; mn=min(candidates,key=f); mx=max(candidates,key=f); fig.add_scatter(x=roots,y=[f(r) for r in roots],mode='markers',name='Stationary points'); fig.add_scatter(x=[mn],y=[f(mn)],mode='markers',name='Global minimum',marker=dict(color='#059669',size=13,symbol='diamond')); fig.add_scatter(x=[mx],y=[f(mx)],mode='markers',name='Global maximum',marker=dict(color='#9333ea',size=13,symbol='diamond')); fig.add_scatter(x=[lo,hi],y=[f(lo),f(hi)],mode='markers',name='Endpoints'); fig.add_scatter(x=[p],y=[f(p)],mode='markers',name='Selected'); self.plot(st,fig,'extrema'); st.write(f"f(x)={f(p):.4g}, f′(x)={g(p):.4g}, f″(x)={h(p):.4g}")
        st.caption('The first derivative measures slope and the second measures curvature. At an interior stationary point, positive curvature implies a strict local minimum, negative curvature a strict local maximum; zero curvature is inconclusive.')
        candidates=[lo,hi]+roots; mn=min(candidates,key=f); mx=max(candidates,key=f); st.write(f'On displayed interval: minimum ({mn:.4g}, {f(mn):.4g}); maximum ({mx:.4g}, {f(mx):.4g}).'); st.write('Increasing at selected point.' if g(p)>1e-9 else 'Decreasing at selected point.' if g(p)<-1e-9 else 'Stationary at selected point.'); st.caption('Quadratic and projectile are unimodal; cubic has a local minimum and maximum. Endpoints must also be checked for bounded global optima. The quadratic maximum shown is only for the illustrative interval; on the real line it has no maximum.')

    # // Function Name : convexity
    # // Description   : Compare chord inequality and show textbook convex feasible set.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def convexity(self,st):
        """Compare chord inequality and show textbook convex feasible set."""
        st.latex(r'f((1-t)a+tb)\leq(1-t)f(a)+tf(b),\quad 0\leq t\leq1')
        st.write('A convex function lies on or below every chord over a convex domain. A concave function reverses the inequality; the sine example can violate both conditions across its domain.')
        kind=st.radio('Function',['Convex quadratic','Concave quadratic','Non-convex sine'],key='u1_cv'); f={'Convex quadratic':lambda x:x*x,'Concave quadratic':lambda x:-x*x,'Non-convex sine':np.sin}[kind]
        a,b=st.slider('Chord endpoints',-4.,4.,(-2.,2.),key='u1_chord'); t=st.slider('Interpolation weight',0.,1.,.5,key='u1_t'); p=(1-t)*a+t*b; chord=(1-t)*f(a)+t*f(b); z=np.linspace(-4,4,301); fig=go.Figure(go.Scatter(x=z,y=f(z),name='Function')); fig.add_scatter(x=[a,b],y=[f(a),f(b)],name='Chord'); fig.add_scatter(x=[p,p],y=[f(p),chord],mode='markers',name='Function / chord'); self.plot(st,fig,'chord'); st.write(f'Function value {f(p):.4g}; chord value {chord:.4g}. '+('Convex inequality holds at this sample.' if f(p)<=chord+1e-9 else 'Convex inequality fails at this sample.')); st.caption('One successful chord does not prove convexity. Convex sets contain every segment joining their points. Strict convexity implies at most one minimizer.')
        st.markdown('**Convex set experiment**')
        st.write('A set is convex if every segment joining two of its points stays inside the set. Rotate the second point to see why a hole in the ring creates a counterexample.')
        shape=st.radio('Set',['Filled disk','Annulus (ring)'],key='u1_set_kind')
        angle=st.slider('Second point angle (degrees)',0,360,180,key='u1_set_angle')
        theta=np.linspace(0,2*np.pi,361); end=np.array([np.cos(np.deg2rad(angle)),np.sin(np.deg2rad(angle))]); start=np.array([1.,0.]); segment=np.linspace(start,end,301); radius=np.linalg.norm(segment,axis=1)
        fig=go.Figure(go.Scatter(x=np.cos(theta),y=np.sin(theta),fill='toself',fillcolor='rgba(5,150,105,.2)' if shape=='Filled disk' else 'rgba(0,0,0,0)',name='Outer boundary'))
        if shape.startswith('Annulus'): fig.add_scatter(x=.5*np.cos(theta),y=.5*np.sin(theta),name='Excluded interior',line=dict(color='#dc2626',dash='dash'))
        fig.add_scatter(x=segment[:,0],y=segment[:,1],mode='lines',name='Connecting segment',line=dict(color='#dc2626' if shape.startswith('Annulus') and radius.min()<.5-1e-9 else '#059669',width=4)); fig.update_yaxes(scaleanchor='x'); self.plot(st,fig,'convex_set','x','y')
        st.write('Segment enters excluded interior.' if shape.startswith('Annulus') and radius.min()<.5-1e-9 else 'This segment remains in the set.'); st.caption('A disk is convex; a ring is not. One successful segment does not prove convexity.')
        st.latex(r'\min x_1+x_2,\quad x_1x_2\geq1,\quad x_1,x_2\geq0'); z=np.linspace(.2,5,301); fig=go.Figure(go.Scatter(x=z,y=1/z,name='Boundary')); fig.add_scatter(x=z,y=np.full_like(z,5),fill='tonexty',name='Feasible within plot'); fig.add_scatter(x=[1],y=[1],mode='markers',name='Optimum'); self.plot(st,fig,'hyperbola','x₁','x₂'); st.write('Minimum is 2 at (1,1). The feasible set is convex, although the product itself is not a convex function. Linear constraints alone do not establish convexity of an unspecified objective.')
        st.write('Intersecting linear half-planes produces a convex feasible region. The shaded polygon illustrates the permitted decisions, but an objective is needed to identify an optimum.')
        z=np.linspace(50,min((3000-5*50)/12,(4000-14*50)/10),301); upper=np.minimum((3000-12*z)/5,(4000-10*z)/14); mask=upper>=50-1e-9; fig=go.Figure(go.Scatter(x=z[mask],y=np.full(mask.sum(),50),name='Lower bound')); fig.add_scatter(x=z[mask],y=upper[mask],fill='tonexty',name='Feasible set'); self.plot(st,fig,'linearconvex','x₁','x₂')

    # // Function Name : pareto
    # // Description   : Show an illustrative Pareto trade-off, not crash simulation data.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def pareto(self,st):
        """Show an illustrative Pareto trade-off, not crash simulation data."""
        st.write('A Pareto solution cannot improve one objective without worsening another. The textbook crash box minimizes inverse energy absorption and peak collision force, with four plate thicknesses in [1,3], force ≤174 kN and mass ≤4.2 kg.')
        st.write('The front contains non-dominated decisions: improving one objective requires sacrificing another. Points above the front are worse in at least one objective without being better in the other at the same horizontal coordinate.')
        st.caption('Illustrative mathematical surrogate only; the textbook does not supply crash response equations.')
        t=st.slider('Trade-off decision',0.,1.,.5,key='u1_pareto'); z=np.linspace(0,1,101); fig=go.Figure(go.Scatter(x=z,y=(1-z)**2,name='Non-dominated front')); fig.add_scatter(x=z,y=(1-z)**2+.2,mode='markers',name='Dominated alternatives'); fig.add_scatter(x=[t],y=[(1-t)**2],mode='markers',name='Selected'); self.plot(st,fig,'pareto','Objective 1 (min)','Objective 2 (min)'); st.write(f'Objectives: {t:.3g}, {(1-t)**2:.3g}. The alternative at the same first objective and second objective {(1-t)**2+.2:.3g} is dominated by the selected point. Both are minimized. The book uses more than three objectives as a many-objective convention.')

    # // Function Name : variables
    # // Description   : Compare variable domains and textbook structural formulations.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def variables(self,st):
        """Compare variable domains and textbook structural formulations."""
        kind=st.radio('Variable type',['Continuous','Discrete','Mixed'],key='u1_var')
        if kind=='Continuous':
            st.write('A continuous cut may take any real value within its physical bounds. The slider samples this interval for display; it does not make the mathematical variable discrete.')
            self.box(st); return
        if kind=='Discrete':
            st.write('The truss member area must be selected from a catalogue of allowed sizes. Each plotted marker is one permitted choice; intermediate areas are not available even if they would reduce weight.')
            areas=[1.62,1.80,1.99,2.13,2.38,2.62,2.63,2.88,2.93,3.09,3.13,3.38,3.47,3.55,3.63,3.84,3.87,3.88,4.18,4.22,4.49,4.59,4.80,4.97,5.12,5.74,7.22,7.97,11.50,13.50,13.90,14.20,15.50,16.00,16.90,18.80,19.90,22.00,22.90,26.50,30.00,33.50]; a=st.select_slider('Allowed truss area',options=areas,key='u1_area'); l=st.slider('Illustrative member length',1.,500.,100.,key='u1_len'); st.latex(r'W=\sum_i\rho A_i l_i'); fig=go.Figure(go.Scatter(x=areas,y=np.array(areas)*.1*l,mode='markers',name='Allowed discrete values')); fig.add_scatter(x=[a],y=[a*.1*l],mode='markers',name='Selected',marker=dict(size=14,color='#d97706')); self.plot(st,fig,'discrete','Area','Illustrative weight'); st.caption('One-member weight illustration using textbook density value; full ten-bar stress/displacement analysis is not implemented. Limits: ±25 ksi and ±2 in.'); return
        st.write('The beam combines integer width with continuous depth and reinforcement area. The cost formula adds reinforcement and concrete costs; both residuals must be nonpositive for feasibility.')
        b=st.slider('Integer width',28,40,34,key='u1_mb'); h=st.slider('Continuous depth',5.,10.,9.,key='u1_mh'); a=st.slider('Continuous area',.2,15.,8.,key='u1_ma'); cost,g1,g2=LearningModels.beam(b,h,a); st.latex(r'f=29.4A+0.6bh,\quad g_1=b/h-4,\quad g_2=180+7.375A^2/h-Ab'); st.metric('Cost',f'{cost:.4g}'); st.write(f'g₁={g1:.4g}, g₂={g2:.4g}: '+('feasible' if max(g1,g2)<=0 else 'infeasible')); z=np.linspace(.2,15,301); fig=go.Figure();
        for width in range(28,41):
            valid=(width/h<=4)&(180+7.375*z*z/h-z*width<=0); fig.add_scatter(x=z,y=np.where(valid,29.4*z+.6*width*h,np.nan),name=f'b={width}')
        st.caption('Each colored curve is a different allowed width at the selected depth. Missing portions fail at least one constraint, so only visible portions are feasible in this slice.')
        self.plot(st,fig,'mixed','Area','Feasible cost'); st.caption('Each curve corresponds to an integer width. Educational model only, not structural design verification.')

    # // Function Name : tsp
    # // Description   : Explore closed tours with bounded exhaustive enumeration.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def tsp(self,st):
        """Explore closed tours with bounded exhaustive enumeration."""
        st.write('A TSP tour starts at home, visits each other city exactly once and returns home. The objective is minimum total distance; reversing a tour counts as the same route only in the symmetric case.')
        n=st.slider('Cities for route experiment',3,8,5,key='u1_n'); count=st.number_input('Cities for combinatorial count',2,100,50,key='u1_count'); symmetric=st.checkbox('Reverse tours equivalent',True,key='u1_sym'); st.metric('Possible tours',f'{LearningModels.tours(count,symmetric):,}'); st.caption('Fixed home city: (n−1)! directed tours; divide by two for symmetric tours with n≥3. Route experiment below uses symmetric Euclidean distances.')
        points=np.random.default_rng(42).uniform(0,10,(n,2)); order=tuple(range(n)); best=min(((0,)+p for p in itertools.permutations(range(1,n))),key=lambda p:LearningModels.route(points,p)); choice=st.radio('Route',['Initial','Shortest'],key='u1_route'); route=best if choice=='Shortest' else order; p=points[list(route)+[0]]; fig=go.Figure(go.Scatter(x=p[:,0],y=p[:,1],mode='lines+markers+text',text=[str(i+1) for i in list(route)+[0]],textposition='top center')); self.plot(st,fig,'tsp','Coordinate x','Coordinate y'); initial_length=LearningModels.route(points,order); best_length=LearningModels.route(points,best); st.metric('Tour distance',f'{LearningModels.route(points,route):.4g}'); st.write(f'Initial: {initial_length:.3f}; shortest: {best_length:.3f}; reduction: {100*(initial_length-best_length)/initial_length:.1f}%.'); st.caption('Each city visited once, then return home. Degree constraints require subtour elimination to guarantee one tour. Graph colouring and knapsack are other combinatorial examples.')
