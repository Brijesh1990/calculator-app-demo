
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

# ---------------- CSS ----------------
st.markdown("""
<style>

/* ---------------- GLOBAL ---------------- */

#MainMenu, footer, header {
    visibility: hidden;
}

.stApp {
    background: #000000;
    color: white;
}

[data-testid="stAppViewContainer"] {
    background: #000000;
}

[data-testid="stMainBlockContainer"] {
    padding: 12px 16px 25px !important;
    max-width: 100% !important;
}

/* ---------------- CALCULATOR ---------------- */

.st-key-calculator {
    width: 100%;
    max-width: 460px;
    margin: 0 auto;
    padding: 0 8px;
}

/* ---------------- NAVIGATION ---------------- */

.top-navigation {
    display: flex;
    justify-content: space-between;
    align-items: center;
    height: 65px;
    color: #cccccc;
    font-size: 27px;
    padding: 0 8px;
}

/* ---------------- DISPLAY ---------------- */

.display-area {
    width: 100%;
    height: clamp(230px, 42vh, 410px);
    display: flex;
    align-items: flex-end;
    justify-content: flex-end;
    padding: 15px 12px 35px;
    box-sizing: border-box;
    overflow: hidden;
}

.display-number {
    color: #ffffff;
    font-size: clamp(42px, 8vw, 65px);
    font-weight: 300;
    line-height: 1.2;
    text-align: right;
    overflow-wrap: anywhere;
    max-width: 100%;
}

/* ---------------- KEYPAD ---------------- */

.st-key-calculator [data-testid="stHorizontalBlock"] {
    display: flex;
    gap: clamp(9px, 2.5vw, 15px) !important;
    align-items: center;
    margin-bottom: clamp(9px, 2vw, 14px);
}

.st-key-calculator [data-testid="column"] {
    min-width: 0 !important;
}

.st-key-calculator [data-testid="stButton"] {
    width: 100%;
}

.st-key-calculator [data-testid="stButton"] button {
    width: 100%;
    aspect-ratio: 1 / 1;
    height: auto;
    min-height: 0;
    padding: 0;
    border-radius: 50%;
    border: none;
    background: #1c1c1e;
    color: #ffffff;
    font-size: clamp(25px, 5vw, 39px);
    font-weight: 400;
    box-shadow: none;
    transition: background 0.15s ease;
}

.st-key-calculator [data-testid="stButton"] button:hover {
    background: #363638;
    color: white;
    border: none;
}

.st-key-calculator [data-testid="stButton"] button:active {
    background: #555555;
}

/* ---------------- EQUALS BUTTON ---------------- */

.st-key-calculator [data-testid="stButton"]
button[kind="primary"] {
    background: #188477;
    color: white;
}

.st-key-calculator [data-testid="stButton"]
button[kind="primary"]:hover {
    background: #229b8b;
}

/* ==================================================
   SMALL MOBILE: 0px - 479px
================================================== */

@media screen and (max-width: 479px) {

    [data-testid="stMainBlockContainer"] {
        padding: 5px 8px 15px !important;
    }

    .st-key-calculator {
        max-width: 100%;
        padding: 0 3px;
    }

    .top-navigation {
        height: 55px;
        font-size: 23px;
    }

    .display-area {
        height: 36vh;
        min-height: 180px;
        max-height: 340px;
        padding-bottom: 25px;
    }

    .display-number {
        font-size: clamp(38px, 10vw, 55px);
    }

    .st-key-calculator [data-testid="stHorizontalBlock"] {
        gap: 9px !important;
        margin-bottom: 9px;
    }

    .st-key-calculator [data-testid="stButton"] button {
        font-size: clamp(24px, 7vw, 35px);
    }
}

/* ==================================================
   MEDIUM MOBILE & TABLET: 480px - 767px
================================================== */

@media screen and (min-width: 480px)
and (max-width: 767px) {

    [data-testid="stMainBlockContainer"] {
        padding: 12px 20px 25px !important;
        max-width: 100% !important;
    }

    .st-key-calculator {
        width: 100%;
        max-width: 430px;
        margin: 0 auto;
        padding: 0 8px;
    }

    .top-navigation {
        height: 65px;
        font-size: 25px;
    }

    .display-area {
        height: 35vh;
        min-height: 230px;
        max-height: 330px;
        padding: 15px 12px 30px;
    }

    .display-number {
        font-size: clamp(45px, 8vw, 58px);
    }

    .st-key-calculator [data-testid="stHorizontalBlock"] {
        gap: 12px !important;
        margin-bottom: 12px;
    }

    .st-key-calculator [data-testid="stButton"] button {
        width: 100%;
        aspect-ratio: 1 / 1;
        min-height: 0;
        border-radius: 50%;
        font-size: clamp(28px, 5.5vw, 36px);
    }
}

/* ==================================================
   TABLET & SMALL DESKTOP: 768px - 899px
================================================== */

@media screen and (min-width: 768px)
and (max-width: 899px) {

    .st-key-calculator {
        max-width: 460px;
    }

    .display-area {
        height: 350px;
    }
}

/* ==================================================
   DESKTOP: 900px AND ABOVE
================================================== */

@media screen and (min-width: 900px) {

    .st-key-calculator {
        max-width: 460px;
        margin: 0 auto;
    }

    .display-area {
        height: 350px;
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

                if op in (ast.Pow,) and abs(b) > 100:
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

    # Top icons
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

        cols = st.columns(4, gap="small")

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
