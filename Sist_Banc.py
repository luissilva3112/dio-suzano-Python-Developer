import functools
from datetime import datetime

# --- DECORADOR DE LOG ---
def log_transacao(func):
    @functools.wraps(func)
    def envelope(*args, **kwargs):
        resultado = func(*args, **kwargs)
        data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n[LOG] {data_hora} - Operação: {func.__name__.upper()}")
        return resultado
    return envelope

# --- ITERADOR PERSONALIZADO ---
class ContaIterador:
    def __init__(self, contas):
        self.contas = contas
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        try:
            conta = self.contas[self._index]
            self._index += 1
            return f"Agência: {conta['agencia']} | C/C: {conta['numero_conta']} | Titular: {conta['usuario']['nome']}"
        except IndexError:
            raise StopIteration

# --- GERADOR DE RELATÓRIO ---
def gerar_extrato(saldo, /, *, extrato):
    print("\n================ EXTRATO ================")
    print("Não foram realizadas movimentações." if not extrato else extrato)
    print(f"\nSaldo:\t\tR$ {saldo:.2f}")
    print("==========================================")

# --- FUNÇÕES DE OPERAÇÃO ---

@log_transacao
def depositar(saldo, valor, extrato, /): 
    if valor > 0:
        saldo += valor
        extrato += f"Depósito:\tR$ {valor:.2f}\n"
        print("\n=== Depósito realizado com sucesso! ===")
    else:
        print("\n@@@ Operação falhou! Valor inválido. @@@")
    return saldo, extrato

@log_transacao
def sacar(*, saldo, valor, extrato, limite, numero_saques, limite_saques): # Keyword only
    excedeu_saldo = valor > saldo
    excedeu_limite = valor > limite
    excedeu_saques = numero_saques >= limite_saques

    if excedeu_saldo:
        print("\n@@@ Falhou! Saldo insuficiente. @@@")
    elif excedeu_limite:
        print("\n@@@ Falhou! O valor excede o limite de R$ 500. @@@")
    elif excedeu_saques:
        print("\n@@@ Falhou! Limite de saques atingido. @@@")
    elif valor > 0:
        saldo -= valor
        extrato += f"Saque:\t\tR$ {valor:.2f}\n"
        numero_saques += 1
        print("\n=== Saque realizado com sucesso! ===")
    else:
        print("\n@@@ Falhou! Valor inválido. @@@")
    
    return saldo, extrato, numero_saques

# --- FUNÇÕES DE CADASTRO ---

def criar_usuario(usuarios):
    cpf = input("Informe o CPF (somente número): ")
    usuario_existente = next((u for u in usuarios if u["cpf"] == cpf), None)

    if usuario_existente:
        print("\n@@@ Já existe usuário com esse CPF! @@@")
        return

    nome = input("Nome completo: ")
    data_nascimento = input("Data de nascimento (dd-mm-aaaa): ")
    endereco = input("Endereço (logradouro, nro - bairro - cidade/sigla estado): ")

    usuarios.append({"nome": nome, "data_nascimento": data_nascimento, "cpf": cpf, "endereco": endereco})
    print("=== Usuário criado com sucesso! ===")

def criar_conta(agencia, numero_conta, usuarios):
    cpf = input("Informe o CPF do usuário: ")
    usuario = next((u for u in usuarios if u["cpf"] == cpf), None)

    if usuario:
        print("\n=== Conta criada com sucesso! ===")
        return {"agencia": agencia, "numero_conta": numero_conta, "usuario": usuario, "saldo": 0.0}
    
    print("\n@@@ Usuário não encontrado! @@@")

# --- FLUXO PRINCIPAL ---

def menu():
    return input("""
================ MENU ================
[d]\tDepositar
[s]\tSacar
[e]\tExtrato
[nu]\tNovo Usuário
[nc]\tNova Conta
[lc]\tListar Contas
[q]\tSair
=> """).lower()

def principal():
    LIMITE_SAQUES = 3
    AGENCIA = "0001"

    saldo = 0
    limite = 500
    extrato = ""
    numero_saques = 0
    usuarios = []
    contas = []

    while True:
        opcao = menu()

        if opcao == "d":
            valor = float(input("Valor do depósito: "))
            saldo, extrato = depositar(saldo, valor, extrato)

        elif opcao == "s":
            valor = float(input("Valor do saque: "))
            saldo, extrato, numero_saques = sacar(
                saldo=saldo, valor=valor, extrato=extrato,
                limite=limite, numero_saques=numero_saques, limite_saques=LIMITE_SAQUES
            )

        elif opcao == "e":
            gerar_extrato(saldo, extrato=extrato)

        elif opcao == "nu":
            criar_usuario(usuarios)

        elif opcao == "nc":
            numero_conta = len(contas) + 1
            conta = criar_conta(AGENCIA, numero_conta, usuarios)
            if conta: contas.append(conta)

        elif opcao == "lc":
            print("\n=== LISTAGEM DE CONTAS ===")
            for c in ContaIterador(contas):
                print(c)

        elif opcao == "q":
            break

principal()