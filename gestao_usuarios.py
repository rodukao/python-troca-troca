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
CONCLUÍDO - Agora usamos o cookie_manager de uma extensão do streamlit para manipular os cookies. Não precisamos mais salvar no dispositivo do usuário.
CONCLUÍDO - Estamos atualizando o app para usar postgres no supabase. Vamos começar substituindo a criação de tabelas
CONCLUÍDO - Registrar usuários
"""

from datetime import datetime
import bcrypt
import secrets
import os
import psycopg2
from dotenv import load_dotenv

# Carregamos a string de conexão do arquivo .env
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

usuarios = []


class Usuarios:
    def __init__(self):
        self.conexao = psycopg2.connect(DATABASE_URL)
        self.cria_tabelas_banco()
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
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    nome TEXT NOT NULL,
                    usuario TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    senha TEXT NOT NULL,
                    createdAt DATE  
                    )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessoes (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    token TEXT NOT NULL,
                    email_usuario TEXT NOT NULL REFERENCES usuarios(email),
                    createdAt DATE NOT NULL
                    )
            """)
            self.conexao.commit()

    def busca_usuario(self, usuario):
        """
        Update: Selecionamos o usuário pelo usuario no sqlite3
        Update: Mudamos o banco para postgresql
        """
        try:
            with self.conexao:
                cursor = self.conexao.cursor()
                cursor.execute(
                    "SELECT * FROM usuarios WHERE usuario = %s", (usuario,))
                return cursor.fetchone()
        except Exception:
            return None

    def hash_senha(self, senha: str):
        """
        Criptografa a senha usando bcrypt
        Lembrando que a senha (string) precisa ser convertida em bytes antes de criptografar, por isso o encode.
        """
        senha_hashed = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt())
        return senha_hashed.decode("utf-8")

    def valida_usuario(self, login, senha: str):
        """
        Busca o usuário pelo login e depois utiliza o bcrypt para validar a senha
        """
        usuario = self.busca_usuario(login)
        if usuario:
            senha_criptografada: str = usuario[4]
            if bcrypt.checkpw(senha.encode('utf-8'), senha_criptografada.encode('utf-8')):
                self.usuario_logado = usuario
                self.cria_token(usuario[3])
                return f"{usuario}"
            else:
                return None
        else:
            return None

    def cria_token(self, email_usuario):
        """
        Criar, inserir na tabela 'sessoes' e salvar no dispositivo o token do usuario
        """
        token = secrets.token_hex(16)
        cursor = self.conexao.cursor()
        parametros = (token, email_usuario, datetime.now())
        cursor.execute(
            "INSERT INTO sessoes (token, email_usuario, createdAt) VALUES (%s, %s, %s)", parametros)
        self.conexao.commit()
        return token

    def checa_token(self, token_dispositivo):
        """
        Checa tanto no banco como no dispositivo se o token existe e faz a comparação entre eles
        Se os tokens forem iguais ele busca o usuário e retorna para a classe
        """
        if not token_dispositivo:
            return False

        cursor = self.conexao.cursor()
        try:
            token_banco = cursor.execute(
                "SELECT token, nome_usuario FROM sessoes WHERE token = (%s)", (token_dispositivo,))

            token_retornado = token_banco.fetchone()

            if token_dispositivo == token_retornado[0]:
                usuario = self.busca_usuario(token_retornado[1])
                return usuario
            else:
                return False
        except:
            return False

    def checa_usuario_login(self):
        return self.usuario_logado

    def desloga_usuario(self):
        """
        Salvamos a variável usuario logado como None para indicar que o usuário foi desconectado
        """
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
                    "INSERT INTO usuarios (nome, usuario, email, senha, createdAt) VALUES (%s, %s, %s, %s, %s)", parametros)
                return f"Usuário {nome} inserido com sucesso!"
            except psycopg2.IntegrityError:
                return f"Erro: Usuário ou email já utilizado."
            except Exception as e:
                return f"Erro ao inserir usuário: {e}"

    def lista_usuarios(self):
        """
        Update: Com sqlite3 agora usamos SELECT para listar os usuários do banco
        excluimos o campo senha
        Update: Mudamos para postgre mas a query se manteve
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
                cursor.execute("DELETE FROM usuarios WHERE id = (%s)", (id,))
                return "Usuário deletado com sucesso!"
            except Exception as e:
                return f"Falha ao deletar usuário: {e}"
