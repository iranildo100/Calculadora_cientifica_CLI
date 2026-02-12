import math
import re
import os
import msvcrt
import ast
import operator

# ====================
#   PORCENTAGEM
# ====================

def porcentagem(expr):

    padrao = r'(\d+(?:\.\d+)?)([\+\-\*/])(\d+(?:\.\d+)?)%'

    def repl(m):
        a = float(m.group(1))
        op = m.group(2)
        b = float(m.group(3)) / 100

        if op in ['+', '-']:
            return f"{a}{op}{a*b}"
        else:
            return f"{a}{op}{b}"

    return re.sub(padrao, repl, expr)


# ==========================
#   FATORIAL (MANUAL)
# ==========================

def fatorial(n):
    if n < 0:
        raise ValueError
    r = 1
    for i in range(1, n + 1):
        r *= i
    return r


# ==========================
#   RAÍZES (MANUAL)
# ==========================

def sqrt(a, it=10):
    if a < 0:
        raise ValueError
    if a == 0:
        return 0
    x = a if a > 1 else 1
    for _ in range(it):
        x = (x + a / x) / 2
    return x


def cbrt(a, it=10):
    if a == 0:
        return 0
    x = a
    for _ in range(it):
        x = (2 * x + a / (x * x)) / 3
    return x


# ==========================
#   CONVERSÕES
# ==========================

def decimal_para_bin(n):
    if n == 0:
        return "0b0"
    r = ""
    while n > 0:
        r = str(n % 2) + r
        n //= 2
    return "0b" + r


def decimal_para_oct(n):
    if n == 0:
        return "0o0"
    r = ""
    while n > 0:
        r = str(n % 8) + r
        n //= 8
    return "0o" + r


def decimal_para_hex(n):
    mapa = "0123456789abcdef"
    if n == 0:
        return "0x0"
    r = ""
    while n > 0:
        r = mapa[n % 16] + r
        n //= 16
    return "0x" + r


def base_para_decimal(v, b):
    total = 0
    for d in v:
        total = total * b + (int(d) if d.isdigit() else ord(d.lower()) - 87)
    return total


def converter(expr):
    if expr.startswith("bin("):
        v = expr[4:-1]
        return base_para_decimal(v[2:], 2) if v.startswith("0b") else decimal_para_bin(int(v))
    if expr.startswith("oct("):
        v = expr[4:-1]
        return base_para_decimal(v[2:], 8) if v.startswith("0o") else decimal_para_oct(int(v))
    if expr.startswith("hex("):
        v = expr[4:-1]
        return base_para_decimal(v[2:], 16) if v.startswith("0x") else decimal_para_hex(int(v))
    return None


# ==========================
#   AVALIADOR BÁSICO (AST)
# ==========================

_ops = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg
}

def avaliar_basico(expr):
    expr = expr.replace("^", "**")
    tree = ast.parse(expr, mode="eval")

    funcoes_permitidas = {
        "sqrt": sqrt,
        "cbrt": cbrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log10,
        "ln": math.log,
        "exp": math.exp
    }

    def _eval(node):
        if isinstance(node, ast.Constant):
            return node.value

        if isinstance(node, ast.BinOp):
            return _ops[type(node.op)](_eval(node.left), _eval(node.right))

        if isinstance(node, ast.UnaryOp):
            return _ops[type(node.op)](_eval(node.operand))

        if isinstance(node, ast.Call):
            nome = node.func.id
            if nome not in funcoes_permitidas:
                raise ValueError("Função não permitida")
            args = [_eval(a) for a in node.args]
            return funcoes_permitidas[nome](*args)

        raise ValueError("Expressão inválida")

    return _eval(tree.body)



# ==========================
#   FUNÇÃO PRINCIPAL
# ==========================

def calcular(expr):
    expr = expr.replace(" ", "")
    expr = porcentagem(expr)

    r = converter(expr)
    if r is not None:
        return r

    expr = expr.replace("sqrt", "sqrt")
    expr = expr.replace("cbrt", "cbrt")
    expr = re.sub(r'inv\(([^)]+)\)', r'(1/(\1))', expr)
    expr = expr.replace("pi", str(math.pi))
    expr = re.sub(r'(?<![A-Za-z])e(?![A-Za-z])', str(math.e), expr)


    expr = re.sub(r"(\d+)!", lambda m: str(fatorial(int(m.group(1)))), expr)

    try:
        return avaliar_basico(expr)
    except:
        return "Erro na expressão"


# ==========================
#           MENU 
# ==========================

def menu():
    historico = []

    verde = "\033[92m"
    amarelo = "\033[93m"
    vermelho = "\033[91m"
    ciano = "\033[96m"
    reset = "\033[0m"

    opcoes = [
        "Calcular expressão",
        "Ver histórico",
        "Ajuda",
        "Limpar histórico",
        "Sair"
    ]

    selecionado = 0

    largura_menu = max(len(op) for op in opcoes) + 6
    titulo = "CALCULADORA CIENTÍFICA"
    largura_total = max(largura_menu, len(titulo)) + 4

    def desenhar_menu():
        os.system("cls")
        print("+" + "-" * largura_total + "+")
        esp = (largura_total - len(titulo)) // 2
        print("|" + " " * esp + titulo + " " * (largura_total - len(titulo) - esp) + "|")
        print("+" + "-" * largura_total + "+")
        for i, opc in enumerate(opcoes):
            linha = "> " + opc if i == selecionado else "  " + opc
            print("| " + linha.ljust(largura_total - 1) + "|")
        print("+" + "-" * largura_total + "+")
        print(amarelo + "Use ↑ ↓ e ENTER" + reset)

    while True:
        desenhar_menu()
        tecla = msvcrt.getch()

        if tecla == b'\xe0':
            t = msvcrt.getch()
            if t == b'H':
                selecionado = (selecionado - 1) % len(opcoes)
            elif t == b'P':
                selecionado = (selecionado + 1) % len(opcoes)

        elif tecla == b'\r':
            if selecionado == 0:
                os.system("cls")
                e = input("Digite a expressão: ")
                r = calcular(e)
                print(verde + "Resultado: " + reset, r)
                historico.append(f"{e} = {r}")
                input("\nENTER para continuar...")

            elif selecionado == 1:
                os.system("cls")
                print(ciano + "=== HISTÓRICO ===" + reset)
                if not historico:
                    print(vermelho + "Nenhuma operação ainda." + reset)
                else:
                    for h in historico:
                        print(verde + h + reset)
                input("\nENTER para continuar...")

            elif selecionado == 2:
                os.system("cls")
                print(ciano + "=== AJUDA ===" + reset)
                print("• Operações: + - * / ^")
                print("• Científicas: sin cos tan log ln exp sqrt cbrt")
                print("• Fatorial: n!")
                print("• Conversões: bin() oct() hex()")
                input("\nENTER para continuar...")

            elif selecionado == 3:
                historico.clear()
                print(verde + "\nHistórico limpo!" + reset)
                input("\nENTER para continuar...")

            elif selecionado == 4:
                break


menu()
