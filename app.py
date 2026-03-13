"""
VAMOS CRIAR UM SISTEMA DE TROCAS COMO UM TINDER
Vamos ter
- Registro de usuários
- Registro de produtos
- Listagem de produtos correpondentes

Estamos fazendo o sistema de cadastro de usuários
"""

from datetime import datetime
import bcrypt

usuarios = []


class Usuarios:
    def __init__(self):
        pass

    def busca_usuario(self, login):
        """
        Usamos o next para iterar pela lista e retornar o primeiro resultado que atende nossa condição:
        if usuarios['login'] == login
        """
        return next(
            usuario for usuario in usuarios if usuario['login'] == login)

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
        if bcrypt.checkpw(senha.encode('utf-8'), usuario['senha']):
            return f"Login efetuado com sucesso!: {usuario}"
        else:
            return f"Falha ao executar login. Login ou senha errado."

    def insere_usuario(self, login, email, senha):
        """
        Por enquanto estamos salvando os usuários em uma lista. Mais para frente vamos salvar em um banco de dados.
        Primeiro vamos criar a lógica de salvar os dados com uma senha cryptografada.
        Os campos login e senha são únicos e não podem ser inseridos caso já existam no banco.
        """
        usuario = {}
        usuario['login'] = login
        usuario['email'] = email
        usuario['senha'] = self.hash_senha(senha)
        usuario['createdAt'] = datetime.now()
        if (any(login in usuario.values() for usuario in usuarios) or any(email in usuario.values() for usuario in usuarios)):
            return f"Nome de usuário ou email já existe. Tente novamente."
        usuarios.append(usuario)
        return f"Usuário {usuario['login']} inserido com sucesso!"

    def lista_usuarios(self):
        return usuarios

    def deleta_usuario(self, login: str):
        """
        Usamos o login (por enquanto não temos id) para encontrar o índice do usuário na lista
        Depois usamos o pop para deletar
        """
        usuario = self.busca_usuario(login)
        if usuario:
            index_usuario = usuarios.index(usuario)
            usuarios.pop(index_usuario)
            return f"Usuário {login} deletado com sucesso!"
        else:
            return "Usuário não encontrado"


gestao = Usuarios()
print(gestao.insere_usuario("rodukao", "rodukao@gmail.com", "123456"))
# print(gestao.insere_usuario("rodukao", "rodukao@gmail.com", "123456"))
# print(gestao.lista_usuarios())
# print(gestao.deleta_usuario("rodukao"))
# print(gestao.lista_usuarios())
print(gestao.valida_usuario("rodukao", "123456"))
