"""
VAMOS CRIAR UM SISTEMA DE TROCAS COMO UM TINDER
Vamos ter
- Registro de usuários
- Registro de produtos
- Listagem de produtos correpondentes

CONCLUIDO - sistema de cadastro de usuários
CONCLUIDO - menu interativo para controlar o sistema arquivo menu.py
CONCLUIDO - Passar a salvar as informações em banco de dados para termos permanência após encerrar o script
            A princípio usaremos sqlite que é mais simples, depois migraremos ou para postgre ou mongo
CONCLUIDO - Vamos tentar agora criar um sistema de sessão onde o usuário permanece logado mesmo após encerrar o script.
            Pra isso vamos usar o sistema de tokens. Ao fazer login, nós geramos um token aleatório que é salvo no banco e no dispositivo do usuário.
            Ao iniciar o script nós checamos se o token que ele tem armazenado no dispositivo é o mesmo do banco. Se for ele pode entrar direto sem fazer login
"""

from datetime import datetime
import bcrypt
import sqlite3
import secrets
import os

usuarios = []


class Usuarios:
    def __init__(self):
        self.conexao = sqlite3.connect("db.db")
        self.cria_tabelas_banco()
        if self.checa_token():
            self.usuario_logado = self.checa_token()
        else:
            self.usuario_logado = None

    def cria_tabelas_banco(self):
        """
        Criamos a tabela de usuários caso não exista
        usamos janela de contexto na conexão da própria classe para não precisarmos nos preocupar com encerramento de conexão
        """
        with self.conexao:
            cursor = self.conexao.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT,
                    usuario TEXT UNIQUE,
                    email TEXT UNIQUE,
                    senha TEXT,
                    createdAt DATE  
                    )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    token TEXT,
                    nome_usuario TEXT,
                    createdAt DATE,
                    FOREIGN KEY (nome_usuario) REFERENCES usuarios(usuario)
                    )
            """)
            self.conexao.commit()

    def busca_usuario(self, usuario):
        """
        Update: Selecionamos o usuário pelo usuario no sqlite3
        """
        try:
            with self.conexao:
                cursor = self.conexao.cursor()
                return cursor.execute(
                    "SELECT * FROM usuarios WHERE usuario = (?)", (usuario,)).fetchone()
        except Exception as e:
            return f"Falha ao buscar usuário: {e}"

    def hash_senha(self, senha: str):
        """
        Criptografa a senha usando bcrypt
        Lembrando que a senha (string) precisa ser convertida em bytes antes de criptografar, por isso o encode.
        """
        senha_hashed = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt())
        return senha_hashed

    def valida_usuario(self, login, senha: str):
        """
        Busca o usuário pelo login e depois utiliza o bcrypt para validar a senha
        """
        usuario = self.busca_usuario(login)
        if usuario:
            senha_criptografada = usuario[4]
            if bcrypt.checkpw(senha.encode('utf-8'), senha_criptografada):
                self.usuario_logado = usuario
                self.cria_token(login)
                return f"Login efetuado com sucesso!: {usuario}"
            else:
                return None
        else:
            return None

    def cria_token(self, usuario):
        """
        Criar, inserir na tabela 'sessoes' e salvar no dispositivo o token do usuario
        """
        token = secrets.token_hex(16)
        cursor = self.conexao.cursor()
        parametros = (token, usuario, datetime.now())
        cursor.execute(
            "INSERT INTO sessoes (token, nome_usuario, createdAt) VALUES (?, ?, ?)", parametros)
        self.conexao.commit()
        with open("sessoes.txt", "w", encoding="utf-8") as file:
            file.write(token)

    def checa_token(self):
        """
        Checa tanto no banco como no dispositivo se o token existe e faz a comparação entre eles
        Se os tokens forem iguais ele busca o usuário e retorna para a classe
        """
        try:
            with open("sessoes.txt", "r") as file:
                token_dispositivo = file.read()
        except Exception as e:
            return False

        cursor = self.conexao.cursor()
        try:
            token_banco = cursor.execute(
                "SELECT token, nome_usuario FROM sessoes WHERE token = (?)", (token_dispositivo,)).fetchone()

            if token_dispositivo == token_banco[0]:
                usuario = self.busca_usuario(token_banco[1])
                return usuario
            else:
                return False
        except Exception as e:
            return False

    def checa_usuario_login(self):
        return self.usuario_logado

    def desloga_usuario(self):
        """
        Salvamos a variável usuario logado como None para indicar que o usuário foi desconectado
        """
        os.remove("sessoes.txt")
        self.usuario_logado = None

    def insere_usuario(self, nome, usuario, email, senha):
        """
        Por enquanto estamos salvando os usuários em uma lista. Mais para frente vamos salvar em um banco de dados.
        Primeiro vamos criar a lógica de salvar os dados com uma senha cryptografada.
        Os campos login e senha são únicos e não podem ser inseridos caso já existam no banco.
        """

        senha_criptografada = self.hash_senha(senha)

        with self.conexao:
            cursor = self.conexao.cursor()
            parametros = (nome, usuario, email,
                          senha_criptografada, datetime.now())
            try:
                cursor.execute(
                    """INSERT INTO usuarios (nome, usuario, email, senha, createdAt) VALUES (?, ?, ?, ?, ?)""", parametros)
                return f"Usuário {nome} inserido com sucesso!"
            except Exception as e:
                return f"Erro ao inserir usuário: {e}"

    def lista_usuarios(self):
        """
        Update: Com sqlite3 agora usamos SELECT para listar os usuários do banco
        excluimos o campo senha
        """
        with self.conexao:
            cursor = self.conexao.cursor()
            usuarios = cursor.execute(
                "SELECT id, nome, usuario, email, createdAt FROM usuarios").fetchall()
            return usuarios

    def deleta_usuario(self, id):
        """
        Update: Com sqlite3 agora usamos o id do usuário para deletarmos ele do banco
        """
        with self.conexao:
            cursor = self.conexao.cursor()
            try:
                cursor.execute("DELETE FROM usuarios WHERE id = (?)", (id,))
                return "Usuário deletado com sucesso!"
            except Exception as e:
                return f"Falha ao deletar usuário: {e}"
