import ast
import math
import re
import streamlit as st


st.set_page_config(
    page_title="Nova | Scientific calculator",
    page_icon=":material/functions:",
    layout="centered",
)


def evaluate_expression(expression: str, angle_mode: str, answer: float | None) -> float:
    """Evaluate a math expression using only the calculator's supported operations."""
    if not expression.strip():
        raise ValueError("Enter an expression to calculate.")
    if len(expression) > 240:
        raise ValueError("Expressions are limited to 240 characters.")

    normalized = (
        expression.replace("×", "*")
        .replace("÷", "/")
        .replace("−", "-")
        .replace("π", "pi")
    )
    tree = ast.parse(normalized, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > 100:
        raise ValueError("That expression is too complex.")

    def trig(function, value: float) -> float:
        angle = math.radians(value) if angle_mode == "DEG" else value
        return function(angle)

    def inverse_trig(function, value: float) -> float:
        result = function(value)
        return math.degrees(result) if angle_mode == "DEG" else result

    def visit(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name):
            constants = {"pi": math.pi, "e": math.e}
            if node.id in constants:
                return constants[node.id]
            if node.id == "ans" and answer is not None:
                return answer
            raise ValueError(f"Unknown value: {node.id}")
        if isinstance(node, ast.UnaryOp) and isinstance(
            node.op, (ast.UAdd, ast.USub)
        ):
            value = visit(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp):
            left, right = visit(node.left), visit(node.right)
            operations = {
                ast.Add: lambda: left + right,
                ast.Sub: lambda: left - right,
                ast.Mult: lambda: left * right,
                ast.Div: lambda: left / right,
                ast.Pow: lambda: math.pow(left, right),
            }
            operation = operations.get(type(node.op))
            if operation is None:
                raise ValueError("That operator is not supported.")
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("The exponent is too large.")
            return operation()
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.keywords:
                raise ValueError("Named function arguments are not supported.")
            values = [visit(argument) for argument in node.args]
            functions = {
                "sin": lambda x: trig(math.sin, x),
                "cos": lambda x: trig(math.cos, x),
                "tan": lambda x: trig(math.tan, x),
                "asin": lambda x: inverse_trig(math.asin, x),
                "acos": lambda x: inverse_trig(math.acos, x),
                "atan": lambda x: inverse_trig(math.atan, x),
                "sqrt": math.sqrt,
                "ln": math.log,
                "log10": math.log10,
                "exp": math.exp,
                "abs": abs,
                "inv": lambda x: 1 / x,
                "fact": factorial,
                "log": math.log,
            }
            function = functions.get(node.func.id)
            if function is None:
                raise ValueError(f"Unknown function: {node.func.id}")
            if node.func.id == "log" and len(values) == 2:
                return math.log(values[0], values[1])
            if len(values) != 1:
                raise ValueError(f"{node.func.id} expects one value.")
            return function(values[0])
        raise ValueError("Check the expression and try again.")

    def factorial(value: float) -> float:
        if not value.is_integer() or value < 0 or value > 170:
            raise ValueError("Factorial needs a whole number from 0 to 170.")
        return float(math.factorial(int(value)))

    result = visit(tree)
    if not math.isfinite(result):
        raise ValueError("The result is outside the calculator's numeric range.")
    return result


def format_result(value: float) -> str:
    if value == 0:
        return "0"
    return f"{value:.12g}"


def clear_error() -> None:
    st.session_state.error = ""


def handle_key(label: str) -> None:
    expression = st.session_state.expression
    st.session_state.error = ""

    if label == "AC":
        st.session_state.expression = ""
        return
    if label == "DEL":
        st.session_state.expression = expression[:-1]
        return
    if label == "=":
        try:
            result = evaluate_expression(
                expression,
                st.session_state.angle_mode,
                st.session_state.get("answer"),
            )
        except (ArithmeticError, SyntaxError, ValueError) as error:
            st.session_state.error = str(error)
            return
        st.session_state.answer = result
        st.session_state.result = format_result(result)
        st.session_state.history.insert(
            0, (expression, st.session_state.result)
        )
        st.session_state.history = st.session_state.history[:6]
        return
    if label == "±":
        if expression and not expression.endswith(("×", "÷", "+", "−", "**", "(")):
            expression = f"−({expression})"
        else:
            expression += "−"
        st.session_state.expression = expression
        return

    tokens = {
        "sin": "sin(",
        "cos": "cos(",
        "tan": "tan(",
        "ln": "ln(",
        "log": "log10(",
        "√": "sqrt(",
        "x²": "**2",
        "xʸ": "**",
        "π": "pi",
        "e": "e",
        "Ans": "ans",
        "1/x": "inv(",
        "fact": "fact(",
        "×": "×",
        "÷": "÷",
        "−": "−",
        "%": "/100",
    }
    token = tokens.get(label, label)
    previous_is_value = bool(
        re.search(r"(?:\d|\)|\b(?:pi|e|ans))$", expression)
    )
    next_is_function_or_constant = (
        token.endswith("(") or token in {"pi", "e", "ans"}
    )
    next_is_number = token.isdigit() or token == "."
    if expression and previous_is_value and (
        next_is_function_or_constant or next_is_number or token == "("
    ):
        expression += "×"
    st.session_state.expression = expression + token


st.session_state.setdefault("expression", "")
st.session_state.setdefault("angle_mode", "DEG")
st.session_state.setdefault("answer", None)
st.session_state.setdefault("result", "0")
st.session_state.setdefault("history", [])
st.session_state.setdefault("error", "")

st.title("Nova", icon=":material/functions:")
st.caption("A little more power for every calculation.")

st.segmented_control(
    "Angle unit",
    ["DEG", "RAD"],
    key="angle_mode",
    help="Choose degrees or radians for trigonometric functions.",
)
st.text_input(
    "Expression",
    key="expression",
    placeholder="Type an expression or tap a key",
    on_change=clear_error,
)
st.metric("Result", st.session_state.result, border=True)

if st.session_state.error:
    st.error(st.session_state.error, title="Unable to calculate")

keys = [
    "AC", "DEL", "(", ")", "÷",
    "sin", "cos", "tan", "ln", "log",
    "√", "x²", "xʸ", "π", "e",
    "7", "8", "9", "×", "%",
    "4", "5", "6", "−", "1/x",
    "1", "2", "3", "+", "fact",
    "0", ".", "Ans", "±", "=",
]
with st.grid(5, min_column_width=52, gap="xsmall"):
    for index, label in enumerate(keys):
        st.button(
            label,
            key=f"key_{index}_{label}",
            on_click=handle_key,
            args=(label,),
            type="primary" if label == "=" else "secondary",
            width="stretch",
        )

with st.expander("Recent calculations", icon=":material/history:"):
    if st.session_state.history:
        for expression, result in st.session_state.history:
            st.code(f"{expression} = {result}", language=None)
        if st.button("Clear history", icon=":material/delete:"):
            st.session_state.history = []
            st.rerun()
    else:
        st.caption("Your recent calculations will appear here.")
