"""Chapter 5 interactive learning workspace."""
from math import comb
from io import BytesIO
from ..lp_advanced import LPAdvanced
from ..number_formatter import format_value
from ..ui_components import display_frame
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from ..linear_programming import LinearProgram, SimplexSolver
from ..lp_integration import LPIntegration

EXAMPLES={
 'Product mix (§5.1, corrected)':('max',[20,50],[[2,4],[-.2,.8],[1,0]],[240,0,100],['<=']*3),
 'Simplex example 1':('max',[4,1],[[2,1],[7,1]],[20,49],['<=']*2),
 'Basic solutions (≥ variant)':('max',[4,1],[[2,1],[7,1]],[20,49],['>=','<=']),
 'Gears and bushes (§5.2.4)':('max',[40,50],[[1,2],[4,3]],[40,120],['<=']*2),
 'Exercise 1.2':('max',[10,15,10,15],[[1,1,0,0],[0,0,1,1],[1,1,-1,-1],[-1,-1,1,1]],[200,250,5,5],['<=']*4),
 'Exercise 1.3':('max',[40,30],[[1,1],[2,1]],[12,16],['<=']*2),
 'Exercise 1.4':('max',[3,5,4],[[2,3,0],[0,2,5],[3,2,4]],[8,10,15],['<=']*3),
 'Exercise 1.5 (total cost)':('min',[250,200],[[3,1.5],[2.5,11.25],[2,3]],[18,45,24],['>=']*3),
 'Exercises 1.6–1.7':('max',[30,40],[[20,30],[15,30]],[3900,3300],['<=']*2),
}

class UnitFiveLab:
    """Expose standard form, simplex history and scenario comparison."""
    # // Function Name : render
    # // Description   : See function docstring.
    # // Input         : See signature.
    # // Output        : See return value.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def render(self,st):
        """Render the three learning workspaces with explicit coefficient input."""
        st.title('Linear Programming Methods')
        st.caption('A. J. Kulkarni, Optimization Methods and Algorithms (2025), Chapter 5')
        workspace=st.radio('Workspace',['Numerical Solver','Learn the Methods','Examples & Exercises'],key='u5_workspace',horizontal=True)
        if workspace=='Learn the Methods':
            st.markdown('**Formulation (§5.1):** Identify nonnegative decision variables, constraints, objective, mathematical model, then solve. **Standard form (§5.2):** Normalize negative right-hand sides, add slack for ≤ and subtract surplus for ≥. **Simplex:** Select the most negative objective-row coefficient, use the minimum nonnegative ratio among positive pivot-column entries, then pivot. **Sensitivity:** Compare the optimum before and after resource or profit changes.')
            st.latex(r'Ax=b,\quad x\geq0')
            st.markdown('**Basic solutions (§5.2.2):** Set nonbasic variables to zero and solve the remaining equations. A basic solution is feasible only if all variables are nonnegative. Singular bases do not determine a unique point.')
            st.latex(r'\binom{n}{m}=\frac{n!}{m!(n-m)!}')
            st.caption('This counts candidate bases for m independent equations, not necessarily distinct feasible vertices. For 10 variables and 5 equations the count is 252.')
            st.markdown('**Pivot (§5.2.3):** Divide the pivot row by the pivot element, then eliminate the entering column from all other rows, including the objective row. Stop when no improving reduced cost remains.')
            st.markdown('**Sensitivity (§5.2.4):** Compare resource and profit changes separately. For gears and bushes, labour 40 → 50 gives profit 1360 → 1520; changing profits to 60 and 80 retains (24, 8).')
        if workspace=='Examples & Exercises':
            st.write('Exercise 1.1: 20 standard-form variables and 5 independent equations give 15,504 candidate bases, not necessarily distinct feasible corners.')
        example=st.selectbox('Example',list(EXAMPLES),key='u5_example')
        if example not in EXAMPLES: return
        goal,c,A,b,senses=EXAMPLES[example]
        if example.startswith('Product'): st.info('The 80% sales condition gives −0.2x₁ + 0.8x₂ ≤ 0. The printed RHS 10 is inconsistent with the stated condition.')
        if example.startswith('Exercise 1.5'): st.info('Minimize total mixture cost; cost per bag is a different objective and is ambiguous in the question.')
        mode=st.radio('Input mode',['Natural language','Structured input'],index=1,key='u5_mode',horizontal=True)
        try:
            if mode=='Natural language':
                objective='+'.join(f'({v})*x{i+1}' for i,v in enumerate(c))
                constraints='\n'.join('+'.join(f'({v})*x{i+1}' for i,v in enumerate(a))+s+str(rhs) for a,s,rhs in zip(A,senses,b))
                question=st.text_area('Question',value=('Maximize ' if goal=='max' else 'Minimize ')+objective+'\nSubject to\n'+constraints,key='u5_question_'+example)
                st.caption('Use explicit equations, one constraint per line. All decision variables are nonnegative. General word problems are not supported.')
                model=LPIntegration.from_question(question)
                goal=model.goal; c=model.c; ctext=','.join(map(str,c))
            else:
                goal=st.radio('Goal',['max','min'],index=['max','min'].index(goal),key='u5_goal_'+example)
                ctext=st.text_input('Objective coefficients (comma separated)',','.join(map(str,c)),key='u5_c_'+example)
                rows=st.text_area('Constraints: coefficients ; relation ; RHS (one per line)','\n'.join(','.join(map(str,a))+' ; '+s+' ; '+str(v) for a,s,v in zip(A,senses,b)),key='u5_rows_'+example)
                c=[float(v) for v in ctext.split(',')]; parts=[r.split(';') for r in rows.splitlines() if r.strip()]
                if any(len(r)!=3 for r in parts): raise ValueError('Each constraint must have exactly three fields')
                model=LinearProgram(c,[[float(v) for v in r[0].split(',')] for r in parts],[float(r[2]) for r in parts],[r[1].strip() for r in parts],goal)
            solver=SimplexSolver(); result=solver.solve(model); A,b,names,_=model.standard()
        except (ValueError,IndexError,ArithmeticError) as exc:
            st.error(str(exc)); return
        tabs=st.tabs(['Analysis','Iterations','Graphs','Sensitivity','Downloads'])
        with tabs[0]:
            st.write('All decision and standard-form variables are nonnegative.')
            st.dataframe(pd.DataFrame(np.column_stack((A,b)),columns=names+['RHS']))
            st.write('Status: '+result['status'])
            st.table(pd.DataFrame([{'Method':'Simplex','Applicability':'Recommended — linear model with nonnegative variables'}, {'Method':'Graphical optimization','Applicability':'Applicable — two decision variables' if len(c)==2 else 'Not applicable — requires two decision variables'}, {'Method':'Basic solution enumeration','Applicability':'Applicable within enumeration limit' if comb(A.shape[1],A.shape[0])<=5000 else 'Conditional — enumeration limit exceeded'}]))
            if result['point'] is not None:
                st.table(pd.DataFrame([{'Variable':name,'Value':format_value(value)} for name,value in zip(names,result['point'])]))
                st.metric('Objective value',format_value(result['objective']))
            with st.expander('Basic solutions'):
                try: st.dataframe(display_frame(pd.DataFrame(model.basic_solutions())))
                except ValueError as exc: st.info(str(exc))
        with tabs[1]:
            if any(r['phase']=='I' for r in result['history']): st.info('Phase I uses artificial variables to find a feasible initial basis (supplemental initialization, not a separate method from the chapter).')
            if goal=='min': st.caption('Tableau maximizes the negative of the original objective.')
            for i,r in enumerate(result['history']):
                with st.expander(f"Tableau {i+1} — Phase {r['phase']}",expanded=i==0):
                    st.dataframe(display_frame(pd.DataFrame(r['tableau'],index=r['basis']+['Objective'],columns=r['names']+['RHS'])))
                    if 'pivot' in r:
                        st.table([{'Parameter':'Entering variable','Value':r['entering']},{'Parameter':'Leaving variable','Value':r['leaving']},{'Parameter':'Pivot element','Value':format_value(r['pivot'])}])
                        st.caption('Minimum ratio test')
                        st.table([{'Basic variable':name,'Ratio':format_value(value)} for name,value in r['ratios'].items()])
        with tabs[2]:
            fig=go.Figure(); hist=[r for r in result['history'] if r['phase']=='II']; fig.add_scatter(x=list(range(len(hist))),y=[float(r['tableau'][-1,-1])*(1 if goal=='max' else -1) for r in hist],mode='lines+markers',name='Objective'); fig.update_layout(xaxis_title='Phase II tableau',yaxis_title='Original objective'); st.plotly_chart(fig,key='u5_history')
            if len(c)==2:
                st.subheader('Graphical workspace')
                try:
                    self.render_geometry(st, model, result)
                except (ValueError, ArithmeticError) as exc:
                    st.info(f'Graphical workspace unavailable: {exc}')
            if len(c)==3 and result['point'] is not None:
                try:
                    points=np.array([[r[f'x{i+1}'] for i in range(3)] for r in model.basic_solutions() if r['status']=='feasible'])
                    if len(points):
                        fig3=go.Figure(go.Scatter3d(x=points[:,0],y=points[:,1],z=points[:,2],mode='markers',name='Feasible basic solutions'))
                        q=result['point']; fig3.add_scatter3d(x=[q[0]],y=[q[1]],z=[q[2]],mode='markers',name='Optimal solution',marker={'size':8})
                        fig3.update_layout(scene={'xaxis_title':'x1','yaxis_title':'x2','zaxis_title':'x3'})
                        try:
                            vertices,faces=LPAdvanced.solid(model)
                            fig3.add_mesh3d(x=vertices[:,0],y=vertices[:,1],z=vertices[:,2],i=faces[:,0],j=faces[:,1],k=faces[:,2],opacity=.25,name='Feasible solid')
                            upper=np.maximum(vertices.max(axis=0)*1.15,1e-6)
                            for idx,poly in LPAdvanced.constraint_planes(model,upper):
                                count=len(poly)
                                fig3.add_mesh3d(x=poly[:,0],y=poly[:,1],z=poly[:,2],i=[0]*(count-2),j=list(range(1,count-1)),k=list(range(2,count)),opacity=.12,name=f'Constraint {idx+1}',showlegend=True,visible='legendonly')
                            st.caption('Select constraint planes in the legend. Planes are clipped to the display box; only the solid represents the feasible volume.')
                        except (ValueError,ArithmeticError) as exc:
                            st.caption(str(exc))
                        st.plotly_chart(fig3,key='u5_vertices3d')
                except ValueError as exc: st.info(str(exc))
        resources=[]; profits=[]; records=[]; scenario_rows=[]
        with tabs[3]:
            try:
                resources,profits=LPAdvanced.basis_sensitivity(model,result)
                st.subheader('Marginal values and basis ranges')
                st.caption('One coefficient or RHS changes at a time; ranges refer to the selected optimal basis. At degenerate boundaries marginal values may not be unique.')
                st.dataframe(display_frame(pd.DataFrame(resources)))
                st.dataframe(display_frame(pd.DataFrame(profits)))
            except (ValueError,np.linalg.LinAlgError) as exc:
                st.info(str(exc))
            if example.startswith('Gears') or example.startswith('Exercises 1.6'):
                scenarios=[('Labour increase',model.c,[50,120]),('Material increase',model.c,[40,150]),('Profit change',[60,80],model.b)] if example.startswith('Gears') else [('Exercise 1.6',model.c,[4200,3300]),('Exercise 1.7',[50,55],model.b)]
                # Presets apply only to the original reference model.
                g0,c0,a0,b0,s0=EXAMPLES[example]
                if goal==g0 and np.array_equal(model.c,c0) and np.array_equal(model.A,a0) and np.array_equal(model.b,b0) and model.senses==tuple(s0):
                    records=[]
                    for label,cc,bb in scenarios:
                        old,new=solver.sensitivity(model,cc,bb)
                        records.append({'Scenario':label,'Status':new['status'],'Point':format_value(tuple(new['point'])),'Objective':new['objective'],'Change':new['objective']-old['objective']})
                    st.dataframe(pd.DataFrame(records))
                    if example.startswith('Gears'): st.caption('Material 120 → 150 gives (36, 2), profit 1540 and marginal value 6/kg. The printed page 114 point (36, 3) violates both constraints.')
            newc=st.text_input('Changed objective coefficients',ctext,key='u5_newc_'+example); newb=st.text_input('Changed resources',','.join(map(str,model.b)),key='u5_newb_'+example)
            scenario_key=(goal,tuple(model.c),tuple(map(tuple,model.A)),tuple(model.b),model.senses,newc,newb)
            if st.button('Compare scenarios',key='u5_compare'):
                st.session_state['u5_scenario_key']=scenario_key
            if st.session_state.get('u5_scenario_key')==scenario_key:
                try:
                    old,new=solver.sensitivity(model,[float(v) for v in newc.split(',')],[float(v) for v in newb.split(',')]); scenario_rows=[{'Scenario':label,'Status':r['status'],'Objective':r['objective'],**({f'x{i+1}':float(v) for i,v in enumerate(r['point'])} if r['point'] is not None else {})} for label,r in [('Original',old),('Changed',new)]]; st.dataframe(display_frame(pd.DataFrame(scenario_rows)))
                    if old['objective'] is not None and new['objective'] is not None:
                        change=new['objective']-old['objective']; st.metric('Objective change',change)
                        delta=np.array([float(v) for v in newb.split(',')])-model.b
                        if np.count_nonzero(delta)==1 and np.array_equal(np.array([float(v) for v in newc.split(',')]),model.c):
                            st.metric('Average objective change per resource unit',float(change/delta[np.flatnonzero(delta)[0]]))
                            st.caption('Finite-change shadow price in the chapter’s sense; a marginal shadow price only while the same optimal basis remains valid.')
                except ValueError as exc: st.error(str(exc))
        with tabs[4]:
            frames=[pd.DataFrame(r['tableau'],index=r['basis']+['Objective'],columns=r['names']+['RHS']).assign(phase=r['phase'],tableau=i+1) for i,r in enumerate(result['history'])]; st.download_button('Download tableau CSV',pd.concat(frames).to_csv() if frames else '',file_name='simplex.csv',key='u5_download')

            workbook=BytesIO()
            try:
                with pd.ExcelWriter(workbook,engine='openpyxl') as writer:
                    pd.DataFrame(np.column_stack((A,b)),columns=names+['RHS']).to_excel(writer,sheet_name='Standard form',index=False)
                    pd.DataFrame([{'Status':result['status'],'Objective':result['objective'],'Point':format_value(None if result['point'] is None else tuple(result['point']))}]).to_excel(writer,sheet_name='Solution',index=False)
                    for i,frame in enumerate(frames):
                        frame.to_excel(writer,sheet_name=f'Tableau {i+1}')
                    pd.DataFrame(resources).to_excel(writer,sheet_name='Resource ranges',index=False)
                    pd.DataFrame(profits).to_excel(writer,sheet_name='Coefficient ranges',index=False)
                    if records:
                        pd.DataFrame(records).to_excel(writer,sheet_name='Reference scenarios',index=False)
                    if scenario_rows:
                        pd.DataFrame(scenario_rows).to_excel(writer,sheet_name='Custom scenario',index=False)
                    if len(c)==2:
                        comparison,agree=LPIntegration.compare(model,result)
                        pd.DataFrame(comparison).assign(Agreement=agree).to_excel(writer,sheet_name='Method comparison',index=False)
                st.download_button('Download Excel solution',workbook.getvalue(),file_name='linear_programming.xlsx',key='u5_excel')
            except ImportError:
                st.info('Install openpyxl to enable Excel exports.')

    # // Function Name : render_geometry
    # // Description   : Reuse the Unit 4 graphical workspace for two-variable LPs.
    # // Input         : self, st, model, result
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def render_geometry(self, st, model, result):
        """Render the original LP constraints and compare independent solver results."""
        from ..constrained import ConstrainedProblem, GraphicalSolver
        from .graph_workspace import GraphWorkspace
        obj = '+'.join(f'({v})*x{i+1}' for i,v in enumerate(model.c))
        cons = '\n'.join('+'.join(f'({v})*x{i+1}' for i,v in enumerate(a))+s+str(rhs)
                          for a,s,rhs in zip(model.A,model.senses,model.b))+'\nx1,x2>=0'
        problem = ConstrainedProblem.parse(model.goal, obj, cons)
        graphical = GraphicalSolver().solve(problem)
        st.caption('Graphical optimization independently checks the Simplex result.')
        GraphWorkspace().render(st, problem, graphical, key='u5_geo')
        rows,agree=LPIntegration.compare(model,result,graphical)
        st.dataframe(pd.DataFrame(rows))
        if not agree:
            st.warning('The methods did not establish matching results. Review the model and numerical tolerances.')
        else:
            st.caption('Both methods agree on status and, where optimal, objective value. Alternate optimal points may differ.')
