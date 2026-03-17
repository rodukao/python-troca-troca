"""
Menu interativo para controlar o programa
Concluido - criar um menu que permite inserir um usuário, fazer login e sair do programa
Concluido - criar um menu para quando o usuário estiver logado possibilitando deslogar e sair do programa
"""

from gestao_usuarios import Usuarios
import os
import sys


class Menu:
    def __init__(self):
        self.gestao_usuarios = Usuarios()

    def inicializa(self):
        """
        Como ainda não temos rotas para controlar o app, ele roda em um while true o que permite a gente manter o programa rodando
        até o usuário decidir encerrar pelo menu interativo
        """
        while True:
            """
            Primeiramente checamos se existe algum usuário logado
            Se não existir, mostramos o menu de cadastro e login. Caso contrário o conteúdo completo.
            """
            if not self.gestao_usuarios.checa_usuario_login():
                self.menu_deslogado()
            else:
                self.menu_logado()

    def menu_deslogado(self):
        print("## MENU ## \n1 - Cadastrar \n2 - Login \n3 - Sair")
        opcao = input("Digite sua opção: ")

        # 1 - Opção de cadastro
        if opcao == "1":
            os.system("cls")
            print("## CADASTRO ##")
            login = input("login: ")
            email = input("email: ")
            senha = input("senha: ")
            resposta = self.gestao_usuarios.insere_usuario(
                login, email, senha)
            print(resposta)

        # 2 - Opção de login
        elif opcao == "2":
            os.system("cls")
            print("## LOGIN ##")
            login = input("login: ")
            senha = input("senha: ")
            if self.gestao_usuarios.valida_usuario(login, senha):
                os.system("cls")
                print("Login efetuado com sucesso!")

        # 3 - Opção de saída
        elif opcao == "3":
            os.system("cls")
            print("Saindo...")
            sys.exit(0)

        # Qualquer outra coisa - Fallback
        else:
            os.system("cls")
            print("Opção inválida. Por favor tente novamente.")

    def menu_logado(self):
        print(
            f"## Bem vindo, {self.gestao_usuarios.usuario_logado['login']}! ##")
        print("1 - Gritar AAAAAAAAAAA \n2 - Deletar conta \n3 - Desligar \n4 - Sair")
        opcao = input("Digite sua opção: ")

        # Gritando
        if opcao == "1":
            os.system("cls")
            print("AAAAAAAAAAA")

        # Deslogando
        elif opcao == "2":
            os.system("cls")
            print("Essa opção deletará sua conta. Essa ação é irreversível. Continuar?")
            print("1 - Sim\n2 - Não")
            opcao = input("Digite sua opção: ")

            if opcao == "1":
                self.gestao_usuarios.deleta_usuario(
                    self.gestao_usuarios.usuario_logado['login'])
                self.gestao_usuarios.desloga_usuario()

            elif opcao == "2":
                os.system("cls")
                return

        # Deslogando
        elif opcao == "3":
            os.system("cls")
            print("Deslogando...")
            self.gestao_usuarios.desloga_usuario()

        # Saindo
        elif opcao == "4":
            os.system("cls")
            print("Saindo...")
            sys.exit(0)


menu = Menu()
menu.inicializa()
