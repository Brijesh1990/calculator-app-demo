
import streamlit as st
import ast
import math
import re

st.set_page_config(
    page_title="Calculator",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- SESSION STATE ----------------

if "expression" not in st.session_state:
    st.session_state.expression = "0"

if "history" not in st.session_state:
    st.session_state.history = []


# ---------------- RESPONSIVE CSS ----------------

st.markdown("""
<style>

/* GLOBAL RESET */

* {
    box-sizing: border-box;
}

html, body, .stApp {
    background: #000000 !important;
    color: #ffffff !important;
    margin: 0;
    padding: 0;
}

#MainMenu, footer, header {
    visibility: hidden;
}

[data-testid="stAppViewContainer"] {
    background: #000000 !important;
}

[data-testid="stMainBlockContainer"] {
    width: 100% !important;
    max-width: 100% !important;
    padding: 12px 12px 20px !important;
}

/* CALCULATOR WRAPPER */

.st-key-calculator {
    width: 100% !important;
    max-width: 460px !important;
    margin: 0 auto !important;
    padding: 0 !important;
}

/* TOP NAVIGATION */

.top-navigation {
    width: 100%;
    height: 55px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    color: #cccccc;
    font-size: 26px;
    padding: 0 8px;
}

/* DISPLAY */

.display-area {
    width: 100%;
    height: clamp(190px, 35vh, 350px);
    display: flex;
    justify-content: flex-end;
    align-items: flex-end;
    overflow: hidden;
    padding: 15px 8px 28px;
}

.display-number {
    color: #ffffff;
    width: 100%;
    font-size: clamp(35px, 8vw, 62px);
    font-weight: 300;
    line-height: 1.15;
    text-align: right;
    overflow-wrap: anywhere;
    word-break: break-word;
}

/* KEYPAD GRID */

.st-key-calculator [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-wrap: nowrap !important;
    width: 100% !important;
    gap: clamp(6px, 2vw, 13px) !important;
    align-items: stretch !important;
    margin-bottom: clamp(7px, 1.8vw, 12px) !important;
}

/* EQUAL COLUMN WIDTH */

.st-key-calculator [data-testid="column"] {
    flex: 1 1 0 !important;
    width: 0 !important;
    min-width: 0 !important;
    padding: 0 !important;
}

/* BUTTON WRAPPER */

.st-key-calculator [data-testid="stButton"] {
    width: 100% !important;
    margin: 0 !important;
    padding: 0 !important;
}

/* CIRCULAR BUTTONS */

.st-key-calculator [data-testid="stButton"] button {
    display: flex !important;
    justify-content: center !important;
    align-items: center !important;

    width: 100% !important;
    height: auto !important;
    aspect-ratio: 1 / 1 !important;
    min-height: 0 !important;

    padding: 0 !important;
    margin: 0 !important;

    border: none !important;
    border-radius: 50% !important;

    background: #1c1c1e !important;
    color: #ffffff !important;

    font-size: clamp(23px, 5vw, 39px) !important;
    font-weight: 400 !important;

    box-shadow: none !important;
    transition: background 0.15s ease;
}

/* HOVER */

.st-key-calculator [data-testid="stButton"] button:hover {
    background: #343437 !important;
    color: #ffffff !important;
}

/* CLEAR BUTTON */

.st-key-calculator [data-testid="stButton"] button[kind="secondary"] {
    background: #1c1c1e !important;
}

/* EQUAL BUTTON */

.st-key-calculator [data-testid="stButton"] button[kind="primary"] {
    background: #188477 !important;
    color: #ffffff !important;
}

.st-key-calculator [data-testid="stButton"] button[kind="primary"]:hover {
    background: #219789 !important;
}

/* HISTORY */

[data-testid="stExpander"] {
    background: #111111;
    border: 1px solid #292929;
    border-radius: 10px;
    color: white;
    margin-top: 15px;
}


/* ==========================================
   EXTRA SMALL PHONES: 320px - 374px
========================================== */

@media screen and (max-width: 374px) {

    [data-testid="stMainBlockContainer"] {
        padding: 5px 8px 12px !important;
    }

    .st-key-calculator {
        width: 100% !important;
        max-width: 100% !important;
    }

    .top-navigation {
        height: 45px;
        font-size: 22px;
    }

    .display-area {
        height: 28vh;
        min-height: 145px;
        max-height: 230px;
        padding: 10px 5px 20px;
    }

    .display-number {
        font-size: clamp(34px, 10vw, 42px);
    }

    .st-key-calculator [data-testid="stHorizontalBlock"] {
        gap: 7px !important;
        margin-bottom: 7px !important;
    }

    .st-key-calculator [data-testid="stButton"] button {
        font-size: clamp(22px, 7vw, 27px) !important;
    }
}


/* ==========================================
   STANDARD PHONES: 375px - 479px
========================================== */

@media screen and (min-width: 375px) and (max-width: 479px) {

    [data-testid="stMainBlockContainer"] {
        padding: 8px 10px 15px !important;
    }

    .st-key-calculator {
        max-width: 100% !important;
    }

    .top-navigation {
        height: 50px;
        font-size: 24px;
    }

    .display-area {
        height: 31vh;
        min-height: 175px;
        max-height: 260px;
        padding: 12px 6px 22px;
    }

    .display-number {
        font-size: clamp(38px, 9vw, 48px);
    }

    .st-key-calculator [data-testid="stHorizontalBlock"] {
        gap: 8px !important;
        margin-bottom: 8px !important;
    }

    .st-key-calculator [data-testid="stButton"] button {
        font-size: clamp(25px, 7vw, 32px) !important;
    }
}


/* ==========================================
   LARGE PHONES: 480px - 599px
========================================== */

@media screen and (min-width: 480px) and (max-width: 599px) {

    [data-testid="stMainBlockContainer"] {
        padding: 10px 15px 18px !important;
    }

    .st-key-calculator {
        max-width: 430px !important;
    }

    .top-navigation {
        height: 58px;
        font-size: 25px;
    }

    .display-area {
        height: 33vh;
        min-height: 200px;
        max-height: 290px;
    }

    .display-number {
        font-size: clamp(44px, 8vw, 55px);
    }

    .st-key-calculator [data-testid="stHorizontalBlock"] {
        gap: 10px !important;
        margin-bottom: 10px !important;
    }

    .st-key-calculator [data-testid="stButton"] button {
        font-size: clamp(28px, 6vw, 36px) !important;
    }
}


/* ==========================================
   TABLETS: 600px - 767px
========================================== */

@media screen and (min-width: 600px) and (max-width: 767px) {

    [data-testid="stMainBlockContainer"] {
        padding: 15px 20px 20px !important;
    }

    .st-key-calculator {
        max-width: 430px !important;
    }

    .top-navigation {
        height: 65px;
        font-size: 27px;
    }

    .display-area {
        height: 35vh;
        min-height: 230px;
        max-height: 330px;
    }

    .display-number {
        font-size: 55px;
    }

    .st-key-calculator [data-testid="stHorizontalBlock"] {
        gap: 12px !important;
        margin-bottom: 12px !important;
    }

    .st-key-calculator [data-testid="stButton"] button {
        font-size: 35px !important;
    }
}


/* ==========================================
   TABLETS: 768px - 899px
========================================== */

@media screen and (min-width: 768px) and (max-width: 899px) {

    .st-key-calculator {
        max-width: 450px !important;
    }

    .display-area {
        height: 350px;
    }
}


/* ==========================================
   DESKTOP: 900px+
========================================== */

@media screen and (min-width: 900px) {

    [data-testid="stMainBlockContainer"] {
        padding-top: 20px !important;
    }

    .st-key-calculator {
        max-width: 460px !important;
    }

    .display-area {
        height: 350px;
    }
}


/* ==========================================
   SHORT SCREEN HEIGHTS
========================================== */

@media screen and (max-height: 650px) {

    .display-area {
        height: 23vh;
        min-height: 110px;
        max-height: 180px;
    }

    .top-navigation {
        height: 42px;
    }

    .st-key-calculator [data-testid="stHorizontalBlock"] {
        margin-bottom: 6px !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ---------------- SAFE CALCULATOR ----------------

def safe_eval(expression):

    expression = expression.replace("×", "*")
    expression = expression.replace("÷", "/")
    expression = expression.replace("−", "-")

    expression = re.sub(
        r'(\d+(?:\.\d+)?)%',
        r'(\1/100)',
        expression
    )

    tree = ast.parse(expression, mode="eval")

    operators = {
        ast.Add: lambda a, b: a + b,
        ast.Sub: lambda a, b: a - b,
        ast.Mult: lambda a, b: a * b,
        ast.Div: lambda a, b: a / b,
        ast.Pow: lambda a, b: a ** b,
        ast.Mod: lambda a, b: a % b,
    }

    unary = {
        ast.UAdd: lambda a: a,
        ast.USub: lambda a: -a,
    }

    def calculate(node):

        if isinstance(node, ast.Expression):
            return calculate(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value

        if isinstance(node, ast.BinOp):

            op = type(node.op)

            if op in operators:

                a = calculate(node.left)
                b = calculate(node.right)

                if op == ast.Pow and abs(b) > 100:
                    raise ValueError()

                result = operators[op](a, b)

                if isinstance(result, complex):
                    raise ValueError()

                if not math.isfinite(result):
                    raise ValueError()

                return result

        if isinstance(node, ast.UnaryOp):

            op = type(node.op)

            if op in unary:
                return unary[op](calculate(node.operand))

        raise ValueError("Invalid expression")

    return calculate(tree)


# ---------------- BUTTON ACTION ----------------

def handle_button(value):

    current = st.session_state.expression

    if value == "C":
        st.session_state.expression = "0"
        return

    if value == "⌫":
        current = current[:-1]
        st.session_state.expression = current or "0"
        return

    if value == "=":

        try:

            result = safe_eval(current)

            st.session_state.history.append(
                f"{current} = {result}"
            )

            if isinstance(result, float):
                result = round(result, 10)

            st.session_state.expression = str(result)

        except Exception:
            st.session_state.expression = "Error"

        return

    if current == "Error":
        current = "0"

    if current == "0":

        if value in "0123456789":
            current = value
        else:
            current += value

    else:
        current += value

    st.session_state.expression = current


# ---------------- CALCULATOR UI ----------------

with st.container(key="calculator"):

    st.markdown("""
    <div class="top-navigation">
        <span>◷</span>
        <span>▱ &nbsp;&nbsp; ☑</span>
    </div>
    """, unsafe_allow_html=True)

    # Display
    st.markdown(
        f"""
        <div class="display-area">
            <div class="display-number">
                {st.session_state.expression}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Keypad
    buttons = [
        ["C", "⌫", "%", "÷"],
        ["7", "8", "9", "×"],
        ["4", "5", "6", "−"],
        ["1", "2", "3", "+"],
        ["(", "0", ".", "="]
    ]

    for r, row in enumerate(buttons):

        cols = st.columns(4, gap=None)

        for c, value in enumerate(row):

            with cols[c]:

                st.button(
                    value,
                    key=f"key_{r}_{c}",
                    type="primary" if value == "=" else "secondary",
                    use_container_width=True,
                    on_click=handle_button,
                    args=(value,)
                )


# ---------------- HISTORY ----------------

with st.expander("Calculation History"):

    if st.session_state.history:

        for item in reversed(st.session_state.history[-10:]):
            st.write(item)

        if st.button("Clear History"):
            st.session_state.history = []
            st.rerun()

    else:
        st.caption("No calculations yet.")
