import sys
import os

# Mock streamlit
class SessionState(dict):
    def __getattr__(self, item):
        return self.get(item)
    def __setattr__(self, key, value):
        self[key] = value

class MockSt:
    def __init__(self):
        self.session_state = SessionState()
        self.query_params = {}
    def set_page_config(self, *args, **kwargs): pass
    def cache_resource(self, func): return func
    def markdown(self, *args, **kwargs): pass
    def sidebar(self): return self
    def radio(self, *args, **kwargs): return "Dashboard"
    def columns(self, n): return [self] * (n if isinstance(n, int) else len(n))
    def metric(self, *args, **kwargs): pass
    def bar_chart(self, *args, **kwargs): pass
    def expander(self, *args, **kwargs): return self
    def form(self, *args, **kwargs): return self
    def text_input(self, *args, **kwargs): return ""
    def selectbox(self, *args, **kwargs): return None
    def text_area(self, *args, **kwargs): return ""
    def form_submit_button(self, *args, **kwargs): return False
    def success(self, *args, **kwargs): pass
    def warning(self, *args, **kwargs): pass
    def error(self, *args, **kwargs): pass
    def spinner(self, *args, **kwargs): return self
    def container(self, *args, **kwargs): return self
    def write(self, *args, **kwargs): pass
    def caption(self, *args, **kwargs): pass
    def rerun(self, *args, **kwargs): pass
    def __enter__(self): return self
    def __exit__(self, *args): pass
    def button(self, *args, **kwargs): return False

sys.modules['streamlit'] = MockSt()
import streamlit as st

# Mock other imports
sys.path.insert(0, 'src')
os.makedirs('satya_data/tasks', exist_ok=True)
os.makedirs('satya_data/truth', exist_ok=True)
os.makedirs('satya_data/agents', exist_ok=True)

try:
    with open('app.py', 'r') as f:
        code = f.read()
    exec(code, {'__name__': '__main__', 'st': st, '__file__': os.path.abspath('app.py')})
    print("No NameErrors found in app.py")
except NameError as e:
    import traceback
    traceback.print_exc()
    print(f"NameError: {e}")
except Exception as e:
    import traceback
    traceback.print_exc()
    print(f"Other Error: {e}")
