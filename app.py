"""Local Streamlit interface for the numerical optimization solver."""
from pathlib import Path
from tempfile import TemporaryDirectory
import matplotlib
matplotlib.use('Agg')
from optimization_solver.engine import OptimizationEngine
from optimization_solver.analyzer import OptimizationAnalyzer
from optimization_solver.reporting import IterationReporter

EXAMPLES = {
    'Automatic selection': 'Minimize f(x) = x**2 + 54/x over [2,5] with tolerance 0.01',
    'Fixed Interval Bracketing': 'Minimize f(x) = 2 - 4*x + exp(x) over [0,2.7] using fixed interval with delta 0.5',
    'Variable Interval Bracketing': 'Minimize f(x) = 2 - 4*x + exp(x) over [0,2.7] using variable interval with delta 0.5',
    'Golden Section Search': 'Minimize f(x) = 2 - 4*x + exp(x) over [0.5,2.61] using Golden Section Search with tolerance 0.001',
    'Interval Halving': 'Minimize f(x) = (x-3)**2 over [0,5] using Interval Halving with tolerance 0.001',
    'Newton-Raphson': 'Minimize f(x) = x**2 + 54/x using Newton-Raphson with initial guess 1 and tolerance 0.01',
    'Bisection': 'Minimize f(x) = x**2 + 54/x over [2,5] using Bisection with tolerance 0.01',
    'Secant': 'Minimize f(x) = x**2 + 54/x over [2,5] using Secant with tolerance 0.01',
    'Univariate Search': 'Minimize f(x,y) = (x-2)**2 + (y+1)**2 using Univariate Search with initial point (0,0) alpha=0.5 delta=0.1 tolerance=0.01',
    'Hooke-Jeeves': 'Minimize f(x,y) = (x-2)**2 + (y+1)**2 using Hooke-Jeeves with initial point (0,0) alpha=0.5 delta=0.1 tolerance=0.01',
    'Maximization': 'Maximize f(t) = 3 + 14*t - 5*t**2 over [0,5] using Golden Section Search with tolerance 0.001',
}

# //////////////////////////////////////////////////////////////
# // Function Name : execute
# // Description   : Solve and collect downloadable files in memory.
# // Input         : question, precision, graphs
# // Output        : Engine result, file bytes, warnings
# // Author        : Aditya Bhaskar Sanap
# // Date          : 01/12/2026
# //////////////////////////////////////////////////////////////
def execute(question, precision=6, graphs=True):
    """Run the backend and collect exports before removing temporary files."""
    engine = OptimizationEngine()
    run = engine.solve(question)
    with TemporaryDirectory() as folder:
        paths, warnings = engine.export(run, Path(folder)/'result', graphs=graphs, precision=precision)
        files = {p.name: p.read_bytes() for p in paths}
    return run, files, warnings

# //////////////////////////////////////////////////////////////
# // Function Name : main
# // Description   : Render input, analysis, results and downloads.
# // Input         : None
# // Output        : None
# // Author        : Aditya Bhaskar Sanap
# // Date          : 01/12/2026
# //////////////////////////////////////////////////////////////
def main():
    """Render the local Streamlit application with session-scoped results."""
    import streamlit as st
    st.set_page_config(page_title='Intelligent Optimization Solver', layout='wide')
    st.title('Intelligent Optimization Solver')
    st.caption('Numerical methods • M.Tech AIOM • Aditya Bhaskar Sanap')
    example = st.sidebar.selectbox('Example library', list(EXAMPLES))
    if 'question' not in st.session_state or st.sidebar.button('Load example'):
        st.session_state.question = EXAMPLES[example]
    precision = st.sidebar.slider('Display precision', 0, 12, 6)
    graphs = st.sidebar.checkbox('Generate graphs', True)
    mode = st.radio('Input mode', ['Natural language', 'Structured input'], horizontal=True)
    if mode == 'Natural language':
        question = st.text_area('Optimization question', key='question', height=130)
    else:
        goal = st.selectbox('Goal', ['Minimize','Maximize'])
        expr = st.text_input('Objective expression', 'x**2 + 54/x')
        method = st.selectbox('Method', list(EXAMPLES)[:-1])
        direct = method in ('Univariate Search','Hooke-Jeeves')
        bracket = method in ('Fixed Interval Bracketing','Variable Interval Bracketing')
        initial = direct or method == 'Newton-Raphson'
        if method == 'Automatic selection':
            initial = st.radio('Starting information',['Interval','Initial point']) == 'Initial point'
        if initial:
            start = st.text_input('Initial point (scalar or tuple)', '(0,0)' if direct else '1')
            params = ' with initial point '+start
        else:
            lo = st.number_input('Lower bound', value=2.0)
            hi = st.number_input('Upper bound', value=5.0)
            params = f' over [{lo},{hi}]'
        if not bracket:
            tol = st.number_input('Tolerance', min_value=1e-12, value=0.01, format='%.12g')
            params += f' tolerance {tol}'
        if direct or (initial and method == 'Automatic selection'):
            alpha = st.number_input('Alpha', min_value=1e-12, value=0.5)
            delta = st.number_input('Delta', min_value=1e-12, value=0.1)
            params += f' alpha={alpha} delta={delta}'
        elif bracket:
            delta = st.number_input('Delta', min_value=1e-12, value=0.5)
            params += f' delta={delta}'
        limit = st.number_input('Maximum iterations', min_value=1, max_value=100000, value=1000)
        params += f' maximum iterations {limit}'
        question = f'{goal} {expr}{params}' + ('' if method=='Automatic selection' else ' using '+method)
        st.code(question, language=None)
    if st.button('Solve optimization problem', type='primary'):
        st.session_state.pop('completed', None)
        try:
            analysis = OptimizationAnalyzer().analyze(question)
            if not analysis.ready or analysis.constraints:
                st.error('Request incomplete or unsupported: '+ '; '.join(analysis.missing + analysis.constraints))
            else:
                with st.spinner('Solving and generating reports…'):
                    st.session_state.completed = (question, precision, execute(question, precision, graphs))
        except Exception as exc:
            st.error(f'{type(exc).__name__}: {exc}')
    if 'completed' not in st.session_state:
        return
    solved_question, digits, (run, files, warnings) = st.session_state.completed
    a,r = run.analysis,run.result
    st.caption('Result for: '+solved_question)
    cols = st.columns(3)
    cols[0].metric('Sampled / estimated point', str(tuple(round(x,digits) for x in r.solution)) if r.solution is not None else 'Unavailable')
    cols[1].metric('Objective value', f'{r.objective_value:.{digits}g}' if r.objective_value is not None else 'Unavailable')
    cols[2].metric('History rows', len(r.iterations))
    (st.success if r.converged else st.warning)(r.message)
    if r.bracket is not None: st.write('Final bracket:', r.bracket)
    st.caption('Convergence does not guarantee global optimality.')
    analysis_tab, iterations_tab, graphs_tab, exports_tab = st.tabs(['Analysis','Iterations','Graphs','Downloads'])
    with analysis_tab:
        st.write('Method:', a.method, '—', a.reason)
        st.write('Goal:', a.goal, '| Variables:', ', '.join(a.variables))
        st.code(a.expression)
        st.json(a.parameters)
        for name, value in a.derivatives.items(): st.write(name+' derivative:', value)
        for warning in a.warnings: st.warning(warning)
    with iterations_tab:
        frame = IterationReporter(r, digits).table()
        for col in frame.select_dtypes(include='object').columns:
            frame[col] = frame[col].map(str)
        st.dataframe(frame, use_container_width=True, column_config={c: st.column_config.NumberColumn(format=f'%.{digits}f') for c in frame.select_dtypes(include='float').columns})
    with graphs_tab:
        if r.iterations:
            try:
                from optimization_solver.interactive_visualization import InteractiveVisualizer
                visual = InteractiveVisualizer(run)
                step = st.slider('History row', 1, len(r.iterations), 1) if len(r.iterations)>1 else 1
                surface = st.checkbox('3D surface') if len(a.variables)==2 else False
                st.plotly_chart(visual.figure(step, surface), use_container_width=True)
                st.write('Recorded row:', r.iterations[step-1])
                st.plotly_chart(visual.convergence_figure(), use_container_width=True)
            except (ValueError, ImportError) as exc:
                st.info(f'Interactive view unavailable: {exc}')
        for warning in warnings: st.warning(warning)
        for name, data in files.items():
            if name.endswith('.png'): st.image(data, caption=name)
        if not any(n.endswith('.png') for n in files): st.info('No graphs generated for this run.')
    with exports_tab:
        for name,data in files.items():
            st.download_button('Download '+name, data, file_name=name, key='download_'+name)

if __name__ == '__main__':
    main()
